import json
import pandas as pd
from io import BytesIO
from typing import List

from connectors.base import BaseConnector, NormalizedRecord


# ── Column name auto-mapping ───────────────────────────────────────────
# Real shop CSV এ column names DB schema এর সাথে match করবে না।
# এই dict টা common alternatives কে auto-detect করে।

COLUMN_ALIASES = {
    # date
    "date": "created_at",
    "sale date": "created_at",
    "order date": "created_at",
    "তারিখ": "created_at",
    # total / amount
    "total": "total",
    "amount": "total",
    "sale amount": "total",
    "price": "total",
    "মোট": "total",
    # status
    "status": "status",
    "order status": "status",
    # customer
    "customer": "customer_name",
    "customer name": "customer_name",
    "name": "customer_name",
    "নাম": "customer_name",
    # phone
    "phone": "customer_phone",
    "mobile": "customer_phone",
    "ফোন": "customer_phone",
    # product
    "item": "product_name",
    "product": "product_name",
    "product name": "product_name",
    "পণ্য": "product_name",
    # stock
    "qty": "stock_qty",
    "quantity": "stock_qty",
    "stock": "stock_qty",
    # cost
    "cost": "unit_cost",
    "unit price": "unit_cost",
    "unit cost": "unit_cost",
    # sku
    "sku": "sku",
    "code": "sku",
}


class CSVConnector(BaseConnector):
    """
    Reads a CSV or XLSX file and converts each row into NormalizedRecords
    for the 'orders' and 'products' tables.
    """

    def __init__(
        self,
        business_id: str,
        file_bytes: bytes,
        filename: str,
        column_map: dict = None, 
    ):
        super().__init__(business_id)
        self.file_bytes = file_bytes
        self.filename = filename.lower()
        self.column_map = column_map or {}

    def _load_dataframe(self) -> pd.DataFrame:
        """Read file bytes into a pandas DataFrame."""
        if self.filename.endswith(".xlsx"):
            return pd.read_excel(BytesIO(self.file_bytes))
        else:
            return pd.read_csv(BytesIO(self.file_bytes))

    def _normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Rename columns:
        1. Apply user-provided column_map first (highest priority)
        2. Then auto-detect using COLUMN_ALIASES
        """
        # lowercase + strip whitespace from all column names
        df.columns = [c.strip().lower() for c in df.columns]

        rename_map = {}
        for col in df.columns:
            if col in self.column_map:
                rename_map[col] = self.column_map[col]
            elif col in COLUMN_ALIASES:
                rename_map[col] = COLUMN_ALIASES[col]

        return df.rename(columns=rename_map)

    def pull_data(self) -> List[NormalizedRecord]:
        """
        Main method. Reads file → normalizes columns → builds NormalizedRecords.
        Returns a list — each item is one row going into either 'orders' or 'products'.
        """
        df = self._load_dataframe()
        df = self._normalize_columns(df)

        records = []
        self._errors = []      
        self._row_count = 0

        for idx, row in df.iterrows():
            row_dict = row.dropna().to_dict()

            try:
                # ── Build order record ─────────────────────────────────
                order_data = {
                    "business_id": self.business_id,
                    "status": str(row_dict.get("status", "completed")),
                    "total": float(row_dict.get("total", 0)),
                    "source": "csv_import",
                }
                if "created_at" in row_dict:
                    order_data["created_at"] = str(row_dict["created_at"])

                records.append(NormalizedRecord(
                    table="orders",
                    business_id=self.business_id,
                    data=order_data,
                ))

                # Build product record (only if product_name exists) 
                if "product_name" in row_dict:
                    product_data = {
                        "business_id": self.business_id,
                        "name": str(row_dict["product_name"]),
                        "sku": str(row_dict.get("sku", "")),
                        "stock_qty": int(row_dict.get("stock_qty", 0)),
                        "unit_cost": float(row_dict.get("unit_cost", 0)),
                    }
                    records.append(NormalizedRecord(
                        table="products",
                        business_id=self.business_id,
                        data=product_data,
                    ))

                self._row_count += 1

            except Exception as e:
                self._errors.append(f"Row {idx + 2}: {str(e)}") 

        return records

    def get_status(self) -> dict:
        return {
            "connector": "csv",
            "filename": self.filename,
            "rows_read": getattr(self, "_row_count", 0),
            "errors": getattr(self, "_errors", []),
        }

    def validate_config(self) -> bool:
        return bool(self.file_bytes) and bool(self.filename)
