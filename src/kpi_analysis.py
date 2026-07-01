from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"


def currency(value: float) -> str:
    return f"${value:,.0f}"


def percent(value: float) -> str:
    return f"{value:.1%}"


def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    sales = pd.read_csv(PROCESSED_DIR / "sales_detail.csv", parse_dates=["order_date"])
    orders = pd.read_csv(PROCESSED_DIR / "orders_clean.csv", parse_dates=["order_date"])
    stores = pd.read_csv(PROCESSED_DIR / "stores_clean.csv")
    customers = pd.read_csv(PROCESSED_DIR / "customers_clean.csv")
    inventory = pd.read_csv(PROCESSED_DIR / "inventory_clean.csv")
    products = pd.read_csv(PROCESSED_DIR / "products_clean.csv")

    completed_sales = sales[sales["order_status"] == "Completed"].copy()
    completed_orders = orders[orders["order_status"] == "Completed"].copy()
    total_revenue = completed_sales["net_sales"].sum()
    total_profit = completed_sales["profit"].sum()
    total_orders = orders["order_id"].nunique()
    completed_order_count = completed_orders["order_id"].nunique()
    profit_margin = total_profit / total_revenue if total_revenue else np.nan
    average_order_value = total_revenue / completed_order_count if completed_order_count else np.nan
    return_rate = orders["order_status"].eq("Returned").mean()
    cancellation_rate = orders["order_status"].eq("Cancelled").mean()
    revenue_per_customer = total_revenue / customers["customer_id"].nunique()
    low_stock_count = inventory["low_stock_flag"].astype(bool).sum()
    avg_delivery_days = orders["delivery_days"].mean()

    category_perf = completed_sales.groupby("category", as_index=False).agg(
        revenue=("net_sales", "sum"),
        profit=("profit", "sum"),
        quantity_sold=("quantity_clean", "sum"),
    )
    top_category = category_perf.sort_values("profit", ascending=False).iloc[0]["category"]

    store_perf = completed_sales.groupby(["store_id", "store_name", "region"], as_index=False).agg(
        revenue=("net_sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
    )
    best_store_row = store_perf.sort_values("revenue", ascending=False).iloc[0]
    best_region = completed_sales.groupby("region")["net_sales"].sum().idxmax()

    kpi_summary = pd.DataFrame(
        [
            ("Total Revenue", round(total_revenue, 2)),
            ("Total Profit", round(total_profit, 2)),
            ("Profit Margin", round(profit_margin, 4)),
            ("Total Orders", int(total_orders)),
            ("Average Order Value", round(average_order_value, 2)),
            ("Return Rate", round(return_rate, 4)),
            ("Cancellation Rate", round(cancellation_rate, 4)),
            ("Total Customers", int(customers["customer_id"].nunique())),
            ("Revenue per Customer", round(revenue_per_customer, 2)),
            ("Top Product Category", top_category),
            ("Best Store", best_store_row["store_name"]),
            ("Best Region", best_region),
            ("Low Stock Product Count", int(low_stock_count)),
            ("Average Delivery Days", round(avg_delivery_days, 2)),
        ],
        columns=["kpi", "value"],
    )

    monthly_sales = completed_sales.groupby("order_month", as_index=False).agg(
        revenue=("net_sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
        quantity_sold=("quantity_clean", "sum"),
    )
    monthly_sales["average_order_value"] = monthly_sales["revenue"] / monthly_sales["orders"]

    product_performance = completed_sales.groupby(
        ["product_id", "product_name", "category", "subcategory", "brand"], as_index=False
    ).agg(
        revenue=("net_sales", "sum"),
        profit=("profit", "sum"),
        quantity_sold=("quantity_clean", "sum"),
        avg_discount=("discount_percent_clean", "mean"),
    )
    product_performance["profit_margin"] = np.where(
        product_performance["revenue"] > 0,
        product_performance["profit"] / product_performance["revenue"],
        np.nan,
    )

    customer_segments = completed_sales.groupby("customer_segment", as_index=False).agg(
        revenue=("net_sales", "sum"),
        profit=("profit", "sum"),
        orders=("order_id", "nunique"),
        customers=("customer_id", "nunique"),
    )
    customer_segments["average_order_value"] = customer_segments["revenue"] / customer_segments["orders"]
    customer_segments["revenue_per_customer"] = customer_segments["revenue"] / customer_segments["customers"]

    low_stock_products = (
        inventory[inventory["low_stock_flag"].astype(bool)]
        .merge(products[["product_id", "product_name", "category"]], on="product_id", how="left")
        .merge(stores[["store_id", "store_name", "region"]], on="store_id", how="left")
        .sort_values(["region", "store_name", "stock_quantity"])
    )

    category_order_count = sales.groupby("category")["order_id"].nunique()
    category_return_count = sales[sales["order_status"] == "Returned"].groupby("category")["order_id"].nunique()
    return_by_category = pd.concat(
        [category_order_count.rename("total_orders"), category_return_count.rename("returned_orders")],
        axis=1,
    ).fillna(0).reset_index()
    return_by_category["return_rate"] = return_by_category["returned_orders"] / return_by_category["total_orders"]

    delivery_by_region = orders.merge(stores[["store_id", "region"]], on="store_id", how="left").groupby("region", as_index=False).agg(
        avg_delivery_days=("delivery_days", "mean"),
        return_rate=("order_status", lambda s: s.eq("Returned").mean()),
        orders=("order_id", "nunique"),
    )

    kpi_summary.to_csv(REPORTS_DIR / "kpi_summary.csv", index=False)
    monthly_sales.to_csv(REPORTS_DIR / "monthly_sales.csv", index=False)
    product_performance.sort_values("revenue", ascending=False).to_csv(REPORTS_DIR / "product_performance.csv", index=False)
    store_perf.sort_values("revenue", ascending=False).to_csv(REPORTS_DIR / "store_performance.csv", index=False)
    customer_segments.sort_values("revenue", ascending=False).to_csv(REPORTS_DIR / "customer_segments.csv", index=False)
    low_stock_products.to_csv(REPORTS_DIR / "low_stock_products.csv", index=False)
    return_by_category.sort_values("return_rate", ascending=False).to_csv(REPORTS_DIR / "return_rate_by_category.csv", index=False)
    delivery_by_region.sort_values("avg_delivery_days", ascending=False).to_csv(REPORTS_DIR / "delivery_performance_by_region.csv", index=False)

    peak_month = monthly_sales.sort_values("revenue", ascending=False).iloc[0]
    lowest_region = completed_sales.groupby("region")["net_sales"].sum().sort_values().index[0]
    highest_aov_segment = customer_segments.sort_values("average_order_value", ascending=False).iloc[0]
    high_discount = completed_sales[completed_sales["discount_percent_clean"] >= 30]["profit_margin"].mean()
    low_discount = completed_sales[completed_sales["discount_percent_clean"] <= 5]["profit_margin"].mean()
    delayed = orders[orders["delivery_days"] > orders["delivery_days"].quantile(0.75)]["order_status"].eq("Returned").mean()
    normal = orders[orders["delivery_days"] <= orders["delivery_days"].quantile(0.75)]["order_status"].eq("Returned").mean()

    insights = [
        f"- Highest revenue month: {peak_month['order_month']} with {currency(peak_month['revenue'])} in completed net sales.",
        f"- Most profitable category: {top_category}, contributing {currency(category_perf.sort_values('profit', ascending=False).iloc[0]['profit'])} in profit.",
        f"- Underperforming region: {lowest_region} generated the lowest completed-order revenue.",
        f"- Discount impact: orders with discounts of 30% or more averaged {percent(high_discount)} profit margin versus {percent(low_discount)} for discounts of 5% or less.",
        f"- Highest AOV segment: {highest_aov_segment['customer_segment']} customers averaged {currency(highest_aov_segment['average_order_value'])} per completed order.",
        f"- Inventory watchlist: {int(low_stock_count)} store-product combinations are at or below reorder level.",
        f"- Delivery relationship: high-delivery-time orders returned at {percent(delayed)} versus {percent(normal)} for faster orders.",
    ]
    (REPORTS_DIR / "business_insights.md").write_text("# Generated Business Insights\n\n" + "\n".join(insights) + "\n", encoding="utf-8")

    print("KPI reports exported to reports/")
    print("\n".join(insights))


if __name__ == "__main__":
    main()
