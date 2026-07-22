"""
CSV Upload Test
Run: python test/test_csv_upload.py
Make sure uvicorn is running: uvicorn main:app --reload (from /backend)
"""
import io
import requests

# ── Sample CSV data ────────────────────────────────────────────────────
# Real shop এর মতো column names — auto-mapping test করবে
CSV_SAMPLE = """date,item,amount,status
2026-07-20,Rice 5kg,500,completed
2026-07-21,Sugar 1kg,80,completed
2026-07-21,Oil 1L,150,completed
2026-07-22,Rice 5kg,500,completed
2026-07-22,Flour 2kg,120,completed
"""

# ── Config ─────────────────────────────────────────────────────────────
# Supabase Dashboard থেকে একটা real business_id নাও
# অথবা /auth/register দিয়ে একটা বানাও এবং সেই business_id দাও
BUSINESS_ID = "f44f5f5e-0930-4859-bb5c-0cc656988505"
API_BASE = "http://localhost:8000"


def test_csv_upload():
    print("🚀 Testing CSV upload...")

    files = {
        "file": ("test_sales.csv", io.BytesIO(CSV_SAMPLE.encode()), "text/csv")
    }
    data = {
        "business_id": BUSINESS_ID,
        # "date" → "created_at", "item" → "product_name", "amount" → "total"
        "column_map": '{"date": "created_at", "item": "product_name", "amount": "total"}',
    }

    resp = requests.post(f"{API_BASE}/connectors/upload", files=files, data=data)

    print(f"Status code: {resp.status_code}")
    result = resp.json()
    print(f"Result: {result}")

    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    assert result["rows_processed"] >= 5, f"Expected 5+ rows, got {result['rows_processed']}"
    assert result["rows_failed"] == 0, f"Unexpected failures: {result['errors']}"

    print("\n✅ PASS: CSV upload working correctly!")
    print(f"   rows_processed: {result['rows_processed']}")
    print("   এখন Supabase Dashboard → orders table এ গিয়ে দেখো data আছে কিনা")


if __name__ == "__main__":
    test_csv_upload()
