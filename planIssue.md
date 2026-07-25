"""
Day 7 — Sales Agent — New Tools
================================
Adds 2 tools to the hardcoded Sales Agent allowlist:
  1. get_profit_summary
  2. get_payment_method_breakdown

Design rules followed (per BizPilot AI roadmap + token-efficiency policy):
  - Agents NEVER touch external APIs or raw tables directly outside the
    Connector Layer's normalized schema (Section 5/6 of the spec).
  - All math (deltas, percentages, aggregation) happens in Python, not
    in the LLM. The model only narrates pre-computed, rounded numbers.
  - Tool output is small, flat JSON — cheap to pass back into the prompt.
  - business_id is always required and passed straight into the Supabase
    query, relying on RLS as the second line of defense (never trust the
    app layer alone — see Security section 7 of the spec).

Schema tables used (all exist in Day 0 core schema — no migration needed):
    orders(id, business_id, customer_id, source, status, total, created_at)
    order_items(id, order_id, product_id, qty, price)
    products(id, business_id, name, sku, stock_qty, reorder_level, unit_cost)
    payments(id, business_id, order_id, method, amount, status)
"""

from datetime import date, datetime
from typing import Optional
from supabase import Client


# ---------------------------------------------------------------------------
# 1. Mistral function-calling JSON schemas
#    (Same format Mistral's API expects under `tools=[...]`)
# ---------------------------------------------------------------------------

PROFIT_SUMMARY_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_profit_summary",
        "description": (
            "Get revenue, cost of goods sold, and profit margin for a "
            "business over a date range. Use this when the owner asks "
            "about profit, margin, or 'am I actually making money' — "
            "NOT for simple sales totals (use get_orders_by_range for that)."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "business_id": {
                    "type": "string",
                    "description": "UUID of the business (from auth context, never guessed).",
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["business_id", "start_date", "end_date"],
        },
    },
}

PAYMENT_METHOD_BREAKDOWN_TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "get_payment_method_breakdown",
        "description": (
            "Get a breakdown of how much revenue came through each payment "
            "method (bKash, Nagad, cash, card) over a date range. Use this "
            "when the owner asks about bKash/Nagad/cash totals, payment "
            "reconciliation, or 'how much cash did I collect today'."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "business_id": {
                    "type": "string",
                    "description": "UUID of the business (from auth context, never guessed).",
                },
                "start_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format.",
                },
                "end_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format.",
                },
            },
            "required": ["business_id", "start_date", "end_date"],
        },
    },
}

# Bundle for easy import into the Sales Agent's tool list
SALES_AGENT_NEW_TOOLS_SCHEMAS = [
    PROFIT_SUMMARY_TOOL_SCHEMA,
    PAYMENT_METHOD_BREAKDOWN_TOOL_SCHEMA,
]


# ---------------------------------------------------------------------------
# 2. Python implementations
# ---------------------------------------------------------------------------

def get_profit_summary(
    supabase: Client,
    business_id: str,
    start_date: str,
    end_date: str,
) -> dict:
    """
    Revenue vs cost vs profit for a date range.

    Revenue  = sum(orders.total) for orders in range, status != 'cancelled'
    COGS     = sum(order_items.qty * products.unit_cost) for those orders
    Profit   = Revenue - COGS
    Margin % = Profit / Revenue * 100

    Returns a small, pre-computed dict — the LLM does zero arithmetic.
    """
    # 1. Pull orders in range (only fields we need, exclude cancelled)
    orders_resp = (
        supabase.table("orders")
        .select("id, total")
        .eq("business_id", business_id)
        .neq("status", "cancelled")
        .gte("created_at", start_date)
        .lte("created_at", f"{end_date}T23:59:59")
        .execute()
    )
    orders = orders_resp.data or []
    order_ids = [o["id"] for o in orders]
    revenue = round(sum(o["total"] or 0 for o in orders), 2)

    if not order_ids:
        return {
            "start_date": start_date,
            "end_date": end_date,
            "revenue": 0,
            "cost_of_goods": 0,
            "profit": 0,
            "margin_pct": 0,
            "order_count": 0,
            "note": "No orders found in this date range.",
        }

    # 2. Pull order_items for those orders, joined with product unit_cost
    #    NOTE: Supabase PostgREST embedded-resource syntax pulls the
    #    related product row in the same query — no N+1 loop needed.
    items_resp = (
        supabase.table("order_items")
        .select("qty, price, order_id, products(unit_cost)")
        .in_("order_id", order_ids)
        .execute()
    )
    items = items_resp.data or []

    cogs = 0.0
    for item in items:
        qty = item.get("qty") or 0
        product = item.get("products") or {}
        unit_cost = product.get("unit_cost") or 0
        cogs += qty * unit_cost
    cogs = round(cogs, 2)

    profit = round(revenue - cogs, 2)
    margin_pct = round((profit / revenue * 100), 1) if revenue > 0 else 0

    return {
        "start_date": start_date,
        "end_date": end_date,
        "revenue": revenue,
        "cost_of_goods": cogs,
        "profit": profit,
        "margin_pct": margin_pct,
        "order_count": len(order_ids),
    }


def get_payment_method_breakdown(
    supabase: Client,
    business_id: str,
    start_date: str,
    end_date: str,
) -> dict:
    """
    Sum of collected payment amounts grouped by method (bkash/nagad/cash/card)
    for successful payments in the date range.

    Returns pre-aggregated totals + percentage share per method — the LLM
    only narrates, never sums or divides.
    """
    payments_resp = (
        supabase.table("payments")
        .select("method, amount, status, created_at")
        .eq("business_id", business_id)
        .eq("status", "completed")
        .gte("created_at", start_date)
        .lte("created_at", f"{end_date}T23:59:59")
        .execute()
    )
    payments = payments_resp.data or []

    totals: dict[str, float] = {}
    for p in payments:
        method = p.get("method") or "unknown"
        amount = p.get("amount") or 0
        totals[method] = totals.get(method, 0) + amount

    grand_total = round(sum(totals.values()), 2)

    breakdown = []
    for method, amount in sorted(totals.items(), key=lambda x: -x[1]):
        amount = round(amount, 2)
        share_pct = round((amount / grand_total * 100), 1) if grand_total > 0 else 0
        breakdown.append({
            "method": method,
            "amount": amount,
            "share_pct": share_pct,
        })

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_collected": grand_total,
        "breakdown": breakdown,
        "note": "No payments found in this date range." if not payments else None,
    }


# ---------------------------------------------------------------------------
# 3. Tool dispatch map — plug straight into the Sales Agent's LangGraph node
# ---------------------------------------------------------------------------

def dispatch_sales_agent_tool(
    tool_name: str,
    tool_args: dict,
    supabase: Client,
) -> dict:
    """
    Central dispatcher for the Sales Agent's hardcoded tool allowlist.
    Extend this map, NOT a dynamic tool registry — per the roadmap's
    hard rule that agent toolsets are hardcoded, not dynamic.

    IMPORTANT: business_id in tool_args must be validated by the caller
    (FastAPI middleware / JWT) BEFORE this function is called — this
    function trusts its input, RLS is the real enforcement boundary.
    """
    handlers = {
        "get_profit_summary": get_profit_summary,
        "get_payment_method_breakdown": get_payment_method_breakdown,
        # ... existing 4 handlers (get_orders_today, get_orders_by_range,
        #     get_top_products, get_repeat_customers) go here too.
    }

    handler = handlers.get(tool_name)
    if handler is None:
        raise ValueError(
            f"Tool '{tool_name}' is not in the Sales Agent's allowlist. "
            f"Refusing to call — agents must never call unregistered tools."
        )

    return handler(supabase=supabase, **tool_args)


# ---------------------------------------------------------------------------
# 4. Example: how the Sales Agent formats the final answer
#    (chat mode vs structured mode — per the spec's response_mode flag)
# ---------------------------------------------------------------------------

def format_response(tool_name: str, result: dict, response_mode: str) -> dict | str:
    """
    response_mode == "structured" -> return raw dict, NO LLM call needed.
    response_mode == "chat"       -> small model (ministral-8b) narrates
                                      the dict in 1-2 sentences.
    This function only shows the branching logic; the actual chat-mode
    LLM call happens in the LangGraph node, not here.
    """
    if response_mode == "structured":
        return result  # zero extra tokens spent — dashboard renders this directly

    # response_mode == "chat" -> caller sends `result` (small JSON) to
    # ministral-8b with a short system prompt, e.g.:
    #
    #   "Turn this JSON into one short, friendly sentence in the user's
    #    language. Do not invent numbers not present in the JSON."
    #
    # max_tokens should be capped low (~120) since the answer is always
    # a 1-2 sentence summary, not an essay.
    return result  # placeholder — real implementation calls the LLM here