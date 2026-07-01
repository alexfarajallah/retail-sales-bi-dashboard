from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATABASE_DIR = PROJECT_ROOT / "data" / "database"
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = DATABASE_DIR / "retail_sales.db"


TABLE_FILES = {
    "customers": "customers_clean.csv",
    "products": "products_clean.csv",
    "stores": "stores_clean.csv",
    "orders": "orders_clean.csv",
    "order_items": "order_items_clean.csv",
    "inventory": "inventory_clean.csv",
    "sales_detail": "sales_detail.csv",
}


def load_dataframe(filename: str) -> pd.DataFrame:
    df = pd.read_csv(PROCESSED_DIR / filename)
    for col in df.columns:
        if col.endswith("_date") or col == "order_date":
            df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d")
    bool_cols = df.select_dtypes(include=["bool"]).columns
    for col in bool_cols:
        df[col] = df[col].astype(int)
    return df


def main() -> None:
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        schema = (SQL_DIR / "create_tables.sql").read_text(encoding="utf-8")
        conn.executescript(schema)

        for table, filename in TABLE_FILES.items():
            df = load_dataframe(filename)
            df.to_sql(table, conn, if_exists="append", index=False)
            print(f"Loaded {table}: {len(df):,} rows")

        conn.execute("ANALYZE;")

    print(f"SQLite database created at {DB_PATH}")


if __name__ == "__main__":
    main()
