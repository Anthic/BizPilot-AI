import json
import sys
import os

# Ensure `backend/` is on sys.path so sibling packages (connectors, schemas, etc.)
# resolve correctly regardless of import order during uvicorn --reload.
_backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _backend_dir not in sys.path:
    sys.path.insert(0, _backend_dir)

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from schemas.data_models import UploadResult
from services.supabase import get_client
from services.auth import get_business_id
from connectors.csv_connector import CSVConnector

router = APIRouter()


@router.post("/upload", response_model=UploadResult)
async def upload_file(
    file: UploadFile = File(...),
    column_map: str = Form(default="{}"),
    business_id: str = Depends(get_business_id),
):
    """
    Accept CSV or XLSX file → parse with CSVConnector → write to Supabase.
    column_map: optional JSON string e.g. '{"Sale Date": "created_at"}'

    SECURITY: `business_id` is NOT read from the form body. It is injected by
    the `get_business_id` dependency, which extracts it from the Supabase JWT
    in the `Authorization` header. This prevents a user from uploading data
    into another business's tables.
    """
    # ── 1. Extension check (case-insensitive) — fixes PDF/PNG hang ───────
    if not file.filename.lower().endswith((".csv", ".xlsx")):
        raise HTTPException(
            status_code=400,
            detail=f"Only CSV or XLSX accepted. You uploaded: '{file.filename}'"
        )

    # ── 2. Read bytes + empty file guard ─────────────────────────────────
    file_bytes = await file.read()
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # ── 3. Parse column_map ───────────────────────────────────────────────
    try:
        col_map = json.loads(column_map)
    except Exception:
        col_map = {}

    # ── 4. Run connector — wrapped so parse errors return clean 422 ───────
    connector = CSVConnector(
        business_id=business_id,
        file_bytes=file_bytes,
        filename=file.filename,
        column_map=col_map,
    )
    try:
        records = connector.pull_data()
    except Exception as e:
        raise HTTPException(
            status_code=422,
            detail=f"Could not parse file: {str(e)}"
        )

    if not records:
        return UploadResult(rows_processed=0, rows_failed=0, errors=["No valid rows found in file."])

    # ── 5. Batch insert (1 call per table, not 1 call per row) ───────────
    client = get_client()
    rows_processed = 0
    rows_failed = 0
    errors = []

    table_groups: dict = {}
    for record in records:
        table_groups.setdefault(record.table, []).append(record.data)

    for table_name, rows in table_groups.items():
        try:
            client.table(table_name).insert(rows).execute()
            rows_processed += len(rows)
        except Exception as e:
            rows_failed += len(rows)
            errors.append(f"{table_name}: {str(e)}")

    return UploadResult(
        rows_processed=rows_processed,
        rows_failed=rows_failed,
        errors=errors[:10],
    )


@router.get("/status")
def connector_status():
    return {
        "connectors": ["csv"],
        "active": 1,
    }