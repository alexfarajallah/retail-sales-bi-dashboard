from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def title_clean(series: pd.Series, default: str = "Unknown") -> pd.Series:
    return (
        series.fillna(default)
        .astype(str)
        .str.strip()
        .replace({"": default, "nan": default, "None": default})
        .str.replace(r"\s+", " ", regex=True)
        .str.title()
    )


def upper_clean(series: pd.Series) -> pd.Series:
    return series.astype(str).str.strip().str.upper()


def read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW_DIR / name)


def clean_customers() -> pd.DataFrame:
    df = read_csv("customers.csv").drop_duplicates("customer_id").copy()
    df["customer_id"] = upper_clean(df["customer_id"])
    for col in ["first_name", "last_name", "city", "country"]:
        df[col] = title_clean(df[col])
    df["gender"] = title_clean(df["gender"])
    df.loc[~df["gender"].isin(["Female", "Male", "Non-Binary"]), "gender"] = "Unknown"
    df["customer_segment"] = title_clean(df["customer_segment"], "New")
    df.loc[~df["customer_segment"].isin(["New", "Regular", "Loyal", "Vip"]), "customer_segment"] = "New"
    df["customer_segment"] = df["customer_segment"].replace({"Vip": "VIP"})
    df["age"] = pd.to_numeric(df["age"], errors="coerce")
    df["age"] = df["age"].fillna(df["age"].median()).clip(18, 90).round().astype(int)
    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce").fillna(pd.Timestamp("2024-01-01"))
    return df.sort_values("customer_id")


def clean_products() -> pd.DataFrame:
    df = read_csv("products.csv").drop_duplicates("product_id").copy()
    df["product_id"] = upper_clean(df["product_id"])
    for col in ["product_name", "category", "subcategory", "brand"]:
        df[col] = title_clean(df[col], "Unbranded" if col == "brand" else "Unknown")
    df["unit_cost"] = pd.to_numeric(df["unit_cost"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["unit_cost"] = df["unit_cost"].fillna(df["unit_cost"].median()).clip(lower=0.5)
    markup_price = (df["unit_cost"] * 1.75).round(2)
    df["unit_price"] = df["unit_price"].fillna(markup_price).clip(lower=df["unit_cost"] * 1.05)
    return df.sort_values("product_id")


def clean_stores() -> pd.DataFrame:
    df = read_csv("stores.csv").drop_duplicates("store_id").copy()
    df["store_id"] = upper_clean(df["store_id"])
    for col in ["store_name", "city", "country", "region", "store_type"]:
        df[col] = title_clean(df[col])
    df["store_type"] = df["store_type"].replace({"High Street": "High Street"})
    df["opening_date"] = pd.to_datetime(df["opening_date"], errors="coerce").fillna(pd.Timestamp("2020-01-01"))
    return df.sort_values("store_id")


def clean_orders(customers: pd.DataFrame, stores: pd.DataFrame) -> pd.DataFrame:
    df = read_csv("orders.csv").drop_duplicates("order_id").copy()
    df["order_id"] = upper_clean(df["order_id"])
    df["customer_id"] = upper_clean(df["customer_id"])
    df["store_id"] = upper_clean(df["store_id"])
    df = df[df["customer_id"].isin(customers["customer_id"]) & df["store_id"].isin(stores["store_id"])].copy()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df["order_date"] = df["order_date"].fillna(df["order_date"].median())
    df["order_status"] = title_clean(df["order_status"], "Completed")
    df.loc[~df["order_status"].isin(["Completed", "Returned", "Cancelled"]), "order_status"] = "Completed"
    df["payment_method"] = title_clean(df["payment_method"], "Unknown")
    df["payment_method"] = df["payment_method"].replace({"Bank Transfer": "Bank Transfer", "Digital Wallet": "Digital Wallet"})
    df["delivery_days"] = pd.to_numeric(df["delivery_days"], errors="coerce")
    df["delivery_days"] = df["delivery_days"].fillna(df.groupby("order_status")["delivery_days"].transform("median"))
    df["delivery_days"] = df["delivery_days"].fillna(df["delivery_days"].median()).clip(0, 30).round(1)
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["order_year"] = df["order_date"].dt.year
    df["order_quarter"] = "Q" + df["order_date"].dt.quarter.astype(str)
    return df.sort_values("order_id")


def clean_order_items(
    orders: pd.DataFrame,
    products: pd.DataFrame,
    customers: pd.DataFrame,
    stores: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = read_csv("order_items.csv").drop_duplicates("order_item_id").copy()
    df["order_item_id"] = upper_clean(df["order_item_id"])
    df["order_id"] = upper_clean(df["order_id"])
    df["product_id"] = upper_clean(df["product_id"])
    df = df[df["order_id"].isin(orders["order_id"]) & df["product_id"].isin(products["product_id"])].copy()
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1)
    df["discount_percent"] = pd.to_numeric(df["discount_percent"], errors="coerce").fillna(0)
    df["unit_price_at_sale"] = pd.to_numeric(df["unit_price_at_sale"], errors="coerce")
    df["quantity_outlier_flag"] = (df["quantity"] <= 0) | (df["quantity"] > 20)
    df["discount_outlier_flag"] = (df["discount_percent"] < 0) | (df["discount_percent"] > 60)
    df["quantity_clean"] = df["quantity"].clip(1, 20).round().astype(int)
    df["discount_percent_clean"] = df["discount_percent"].clip(0, 60)

    product_lookup = products[["product_id", "unit_cost", "unit_price", "category", "subcategory", "product_name", "brand"]]
    enriched = df.merge(product_lookup, on="product_id", how="left")
    enriched["unit_price_at_sale"] = enriched["unit_price_at_sale"].fillna(enriched["unit_price"])
    enriched = enriched.merge(
        orders[["order_id", "customer_id", "store_id", "order_date", "order_status", "payment_method", "delivery_days", "order_month", "order_year", "order_quarter"]],
        on="order_id",
        how="left",
    )
    enriched = enriched.merge(
        customers[["customer_id", "customer_segment", "city", "country"]].rename(
            columns={"city": "customer_city", "country": "customer_country"}
        ),
        on="customer_id",
        how="left",
    )
    enriched = enriched.merge(
        stores[["store_id", "store_name", "city", "country", "region", "store_type"]].rename(
            columns={"city": "store_city", "country": "store_country"}
        ),
        on="store_id",
        how="left",
    )
    completed = enriched["order_status"].eq("Completed")
    enriched["gross_sales"] = (enriched["quantity_clean"] * enriched["unit_price_at_sale"]).round(2)
    enriched["discount_amount"] = (enriched["gross_sales"] * enriched["discount_percent_clean"] / 100).round(2)
    enriched["net_sales"] = np.where(completed, enriched["gross_sales"] - enriched["discount_amount"], 0).round(2)
    enriched["cost"] = np.where(completed, enriched["quantity_clean"] * enriched["unit_cost"], 0).round(2)
    enriched["profit"] = (enriched["net_sales"] - enriched["cost"]).round(2)
    enriched["profit_margin"] = np.where(enriched["net_sales"] > 0, enriched["profit"] / enriched["net_sales"], np.nan)

    order_items = enriched[
        [
            "order_item_id", "order_id", "product_id", "quantity_clean", "discount_percent_clean",
            "unit_price_at_sale", "gross_sales", "discount_amount", "net_sales", "cost", "profit",
            "profit_margin", "quantity_outlier_flag", "discount_outlier_flag", "order_month",
            "order_year", "order_quarter",
        ]
    ].rename(columns={"quantity_clean": "quantity", "discount_percent_clean": "discount_percent"})
    sales_detail = enriched.copy()
    return order_items.sort_values("order_item_id"), sales_detail.sort_values("order_item_id")


def clean_inventory(stores: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    df = read_csv("inventory.csv").drop_duplicates("inventory_id").copy()
    df["inventory_id"] = upper_clean(df["inventory_id"])
    df["store_id"] = upper_clean(df["store_id"])
    df["product_id"] = upper_clean(df["product_id"])
    df = df[df["store_id"].isin(stores["store_id"]) & df["product_id"].isin(products["product_id"])].copy()
    df["stock_quantity"] = pd.to_numeric(df["stock_quantity"], errors="coerce")
    df["reorder_level"] = pd.to_numeric(df["reorder_level"], errors="coerce")
    df["reorder_level"] = df["reorder_level"].fillna(df["reorder_level"].median()).clip(1, 500).round().astype(int)
    df["stock_quantity"] = df["stock_quantity"].fillna(df["reorder_level"]).clip(0, 1000).round().astype(int)
    df["last_restock_date"] = pd.to_datetime(df["last_restock_date"], errors="coerce").fillna(pd.Timestamp("2025-01-01"))
    df["low_stock_flag"] = df["stock_quantity"] <= df["reorder_level"]
    return df.sort_values("inventory_id")


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    customers = clean_customers()
    products = clean_products()
    stores = clean_stores()
    orders = clean_orders(customers, stores)
    order_items, sales_detail = clean_order_items(orders, products, customers, stores)
    inventory = clean_inventory(stores, products)

    outputs = {
        "customers_clean.csv": customers,
        "products_clean.csv": products,
        "stores_clean.csv": stores,
        "orders_clean.csv": orders,
        "order_items_clean.csv": order_items,
        "inventory_clean.csv": inventory,
        "sales_detail.csv": sales_detail,
    }
    for filename, df in outputs.items():
        df.to_csv(PROCESSED_DIR / filename, index=False)
        print(f"Saved {filename}: {len(df):,} rows")


if __name__ == "__main__":
    main()
