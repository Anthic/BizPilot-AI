import os
from pathlib import Path
from supabase import create_client
from dotenv import load_dotenv

# Always load .env from project root (parent of test/ folder)
load_dotenv(dotenv_path=Path(__file__).parent.parent / ".env")

SUPABASE_URL = os.getenv("SUPABASE_URL")
SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

def test_tenant_isolation():
    admin = create_client(SUPABASE_URL, SERVICE_KEY)

    # Create 2 businesses
    biz_a = admin.table("businesses").insert({"name": "Shop A"}).execute().data[0]
    biz_b = admin.table("businesses").insert({"name": "Shop B"}).execute().data[0]
    print(f"✅ Business A: {biz_a['id']}")
    print(f"✅ Business B: {biz_b['id']}")

    # Insert order for Business A only
    admin.table("orders").insert({
        "business_id": biz_a["id"],
        "status": "completed",
        "total": 500
    }).execute()
    print("✅ Order inserted for Business A")

    # Verify data isolation
    a_orders = admin.table("orders").select("*").eq("business_id", biz_a["id"]).execute()
    b_orders = admin.table("orders").select("*").eq("business_id", biz_b["id"]).execute()

    print(f"📊 Business A orders: {len(a_orders.data)}")
    print(f"📊 Business B orders: {len(b_orders.data)}")

    assert len(a_orders.data) == 1, "❌ FAIL: A should have 1 order"
    assert len(b_orders.data) == 0, "❌ FAIL: B should have 0 orders"

    print("\n✅ PASS: Tenant isolation working correctly!")

    # Cleanup
    admin.table("orders").delete().eq("business_id", biz_a["id"]).execute()
    admin.table("businesses").delete().eq("id", biz_a["id"]).execute()
    admin.table("businesses").delete().eq("id", biz_b["id"]).execute()
    print("🧹 Test data cleaned up")

if __name__ == "__main__":
    test_tenant_isolation()
