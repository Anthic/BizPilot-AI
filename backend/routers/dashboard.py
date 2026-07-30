"""
Dashboard router for BizPilot AI.

WHY THIS FILE EXISTS:
─────────────────────
The frontend calls `GET /dashboard/stats` to populate the three widgets on the
dashboard page (Today's Sales, Pending Payments, Low Stock). Before this file
was created, that endpoint did not exist → the frontend got a 404 Not Found.

This router:
  1. Uses the shared `get_business_id` dependency to securely identify the
     tenant from the JWT (never from the request body).
  2. Queries the `orders`, `payments`, and `products` tables for THIS business.
  3. Returns a `DashboardStats` object that matches the frontend interface.

SECURITY NOTE:
──────────────
We use the service-role client here (get_client() with no JWT) because the
dashboard queries are aggregate reads filtered by `business_id` in the WHERE
clause. The `business_id` itself comes from the verified JWT — a user cannot
request another business's data because they cannot forge another user's JWT.
"""

from datetime import date
from fastapi import APIRouter, Depends
from schemas.data_models import DashboardStats
from services.supabase import get_client
from services.auth import get_business_id

router = APIRouter()


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(business_id: str = Depends(get_business_id)):
    """
    Returns aggregate stats for the authenticated user's business.

    The `business_id` parameter is NOT read from the request body or query
    string. It is injected by the `get_business_id` dependency, which extracts
    it from the Supabase JWT in the `Authorization` header. This means a user
    can ONLY ever receive their own business's stats.

    Response shape (matches frontend `DashboardStats` interface):
    {
        "today_revenue": 12500.00,
        "currency": "BDT",
        "pending_payments": 3,
        "low_stock_count": 5
    }
    """
    client = get_client()
    today = date.today().isoformat()  # "YYYY-MM-DD"

    # ── 1. Fetch the business's currency ───────────────────────────────
    # Every business stores an ISO 4217 code (BDT, USD, EUR, …).
    # We default to "BDT" if the row is somehow missing the column.
    currency = "BDT"
    try:
        biz_row = (
            client.table("businesses")
            .select("currency")
            .eq("id", business_id)
            .single()
            .execute()
        )
        if biz_row.data and biz_row.data.get("currency"):
            currency = str(biz_row.data["currency"]).upper()
    except Exception:
        # If this fails we still return stats — just with the default currency.
        pass

    # ── 2. Today's revenue ──────────────────────────────────────────────
    # Sum of `total` for orders created today, excluding cancelled orders.
    today_revenue = 0.0
    try:
        orders_rows = (
            client.table("orders")
            .select("total")
            .eq("business_id", business_id)
            .neq("status", "cancelled")
            .gte("created_at", today)
            .execute()
            .data or []
        )
        today_revenue = round(sum(r["total"] or 0 for r in orders_rows), 2)
    except Exception:
        pass

    # ── 3. Pending payments count ───────────────────────────────────────
    # Number of payment rows whose status is NOT 'completed'/'paid'.
    # We count rows (not sum amounts) because the widget shows a count.
    pending_payments = 0
    try:
        pending_rows = (
            client.table("payments")
            .select("id")
            .eq("business_id", business_id)
            .neq("status", "completed")
            .neq("status", "paid")
            .execute()
            .data or []
        )
        pending_payments = len(pending_rows)
    except Exception:
        pass

    # ── 4. Low-stock product count ──────────────────────────────────────
    # A product is "low stock" when its stock_qty <= reorder_level.
    # We fetch both columns and compare in Python so the logic is explicit
    # and easy to adjust later (e.g. add a safety margin).
    low_stock_count = 0
    try:
        product_rows = (
            client.table("products")
            .select("stock_qty, reorder_level")
            .eq("business_id", business_id)
            .execute()
            .data or []
        )
        for p in product_rows:
            stock = p.get("stock_qty") or 0
            reorder = p.get("reorder_level") or 0
            if stock <= reorder:
                low_stock_count += 1
    except Exception:
        pass

    # ── 5. Return the assembled stats ───────────────────────────────────
    return DashboardStats(
        today_revenue=today_revenue,
        currency=currency,
        pending_payments=pending_payments,
        low_stock_count=low_stock_count,
    )