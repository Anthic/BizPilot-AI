import logging
from datetime import date
from services.supabase import get_client



logger = logging.getLogger(__name__)
#currency checking 

def _get_currency(business_id: str = "") -> str:
    """Fetch the exact currency code (USD, EUR, GBP, BDT, etc.) for this business."""
    if not business_id:
        return "USD"
    try:
        client = get_client()
        result = (
            client.table("businesses")
            .select("currency")
            .eq("id", business_id)
            .execute()
        )
        if result.data and len(result.data) > 0:
            user_currency = result.data[0].get("currency")
            if user_currency:
                return user_currency.upper()
    except Exception as err:
        logger.warning(f"Failed to fetch currency for {business_id}: {err}")
    return "USD"


#get order tools
def get_orders_today(business_id : str) -> dict :
    
    """Todays order count and total revenue"""
    client = get_client()
    currency = _get_currency(business_id)
    today = date.today().isoformat()
    rows = (
        client.table("orders")
        .select("id, total")
        .eq("business_id", business_id)
        .neq("status", "cancelled")
        .gte("created_at", today)
        .execute()
        .data or []
    )
    return {
        "date" : today,
        "order_count" :len(rows),
        "total_revenue" : round(sum(r["total"] or 0 for r in rows),2),
        "currency" : currency
    }
    
def get_orders_by_range(business_id : str, start_date : str, end_date : str) -> dict:
    """Sales summary for a date range(YYYY-MM-DD)"""
    client = get_client()
    currency = _get_currency(business_id)
    rows = (
        client.table("orders")
        .select("id, total")
        .eq("business_id", business_id)
        .neq("status", "cancelled")
        .gte("created_at", start_date)
        .lte("created_at", f"{end_date}T23:59:59")
        .execute()
        .data or []
    )
    return {
        "start_date" : start_date,
        "end_date" : end_date,
        "order_count" : len(rows),
        "total_revenue": round(sum(r["total"] or 0 for r in rows), 2),
        "currency" : currency
        
    }    
    
    
    
def get_top_products(business_id : str, limit : int = 5)-> dict:    
    """Top N products by name."""
    client = get_client()
    currency = _get_currency(business_id)
    rows = (
        client.table("products")
        .select("name, stock_qty, unit_cost")
        .eq("business_id", business_id)
        .limit(limit)
        .execute()
        .data or []
    )
    return {"products": rows , "currency" : currency}


def get_repeat_customers(business_id: str) -> dict:
    """Count customers with more than 1 order."""
    client = get_client()
    
    rows = (
        client.table("orders")
        .select("customer_id")
        .eq("business_id", business_id)
        .execute()
        .data or []
    )
    counts: dict = {}
    for r in rows:
        cid = r.get("customer_id")
        if cid:
            counts[cid] = counts.get(cid, 0) + 1
    return {
        "repeat_customer_count": len([k for k, v in counts.items() if v > 1]),
        
        }


def get_profit_summary(business_id: str, start_date: str, end_date: str) -> dict:
    """Revenue, COGS, profit, margin % for a date range. All math in Python."""
    client = get_client()
    currency = _get_currency(business_id)
    orders = (
        client.table("orders")
        .select("id, total")
        .eq("business_id", business_id)
        .neq("status", "cancelled")
        .gte("created_at", start_date)
        .lte("created_at", f"{end_date}T23:59:59")
        .execute()
        .data or []
    )
    order_ids = [o["id"] for o in orders]
    revenue = round(sum(o["total"] or 0 for o in orders), 2)
    if not order_ids:
        return {
            "start_date": start_date, "end_date": end_date,
            "revenue": 0, "cost_of_goods": 0, "profit": 0,
            "margin_pct": 0, "order_count": 0,
            "currency": currency,
        }
    items = (
        client.table("order_items")
        .select("qty, products(unit_cost)")
        .in_("order_id", order_ids)
        .execute()
        .data or []
    )
    cogs = round(
        sum((i.get("qty") or 0) * ((i.get("products") or {}).get("unit_cost") or 0) for i in items),
        2,
    )
    profit = round(revenue - cogs, 2)
    return {
        "start_date": start_date, "end_date": end_date,
        "revenue": revenue, "cost_of_goods": cogs,
        "profit": profit,
        "margin_pct": round(profit / revenue * 100, 1) if revenue > 0 else 0,
        "order_count": len(order_ids),
        "currency" : currency
    }
    
def get_payment_method_breakdown(business_id: str, start_date: str, end_date: str) -> dict:
    """Payment totals grouped by method (whatever methods this business actually uses)."""
    client = get_client()
    currency = _get_currency(business_id)

    order_ids = [
        o["id"] for o in (
            client.table("orders")
            .select("id")
            .eq("business_id", business_id)
            .gte("created_at", start_date)
            .lte("created_at", f"{end_date}T23:59:59")
            .execute()
            .data or []
        )
    ]

    if not order_ids:
        return {
            "start_date": start_date, "end_date": end_date,
            "total_collected": 0, "breakdown": [],
            "currency": currency,
        }

    payments = (
        client.table("payments")
        .select("method, amount")
        .eq("business_id", business_id)
        .eq("status", "completed")
        .in_("order_id", order_ids)
        .execute()
        .data or []
    )

    totals: dict = {}
    for p in payments:
        m = p.get("method") or "unknown"
        totals[m] = totals.get(m, 0) + (p.get("amount") or 0)

    grand = round(sum(totals.values()), 2)

    return {
        "start_date": start_date, "end_date": end_date,
        "total_collected": grand,
        "currency": currency,
        "breakdown": [
            {"method": m, "amount": round(a, 2), "share_pct": round(a / grand * 100, 1) if grand > 0 else 0}
            for m, a in sorted(totals.items(), key=lambda x: -x[1])
        ],
    }
    
SALES_TOOL_DISPATCH = {
    "get_orders_today": get_orders_today,
    "get_orders_by_range": get_orders_by_range,
    "get_top_products": get_top_products,
    "get_repeat_customers": get_repeat_customers,
    "get_profit_summary": get_profit_summary,
    "get_payment_method_breakdown": get_payment_method_breakdown,
}