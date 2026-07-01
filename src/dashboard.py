from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


st.set_page_config(page_title="Retail Sales & Operations BI Dashboard", layout="wide")


@st.cache_data
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    sales = pd.read_csv(PROCESSED_DIR / "sales_detail.csv", parse_dates=["order_date"])
    inventory = pd.read_csv(PROCESSED_DIR / "inventory_clean.csv")
    return sales, inventory


def money(value: float) -> str:
    return f"${value:,.0f}"


def money_compact(value: float) -> str:
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:.2f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:.1f}K"
    return money(value)


sales, inventory = load_data()

st.title("Retail Sales & Operations BI Dashboard")

with st.sidebar:
    st.header("Filters")
    min_date = sales["order_date"].min().date()
    max_date = sales["order_date"].max().date()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    regions = st.multiselect("Region", sorted(sales["region"].dropna().unique()), default=sorted(sales["region"].dropna().unique()))
    stores = st.multiselect("Store", sorted(sales["store_name"].dropna().unique()), default=sorted(sales["store_name"].dropna().unique()))
    categories = st.multiselect("Product category", sorted(sales["category"].dropna().unique()), default=sorted(sales["category"].dropna().unique()))
    segments = st.multiselect("Customer segment", sorted(sales["customer_segment"].dropna().unique()), default=sorted(sales["customer_segment"].dropna().unique()))

if len(date_range) == 2:
    start_date, end_date = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
else:
    start_date, end_date = sales["order_date"].min(), sales["order_date"].max()

filtered = sales[
    (sales["order_date"].between(start_date, end_date))
    & (sales["region"].isin(regions))
    & (sales["store_name"].isin(stores))
    & (sales["category"].isin(categories))
    & (sales["customer_segment"].isin(segments))
].copy()

completed = filtered[filtered["order_status"] == "Completed"].copy()

total_revenue = completed["net_sales"].sum()
total_profit = completed["profit"].sum()
profit_margin = total_profit / total_revenue if total_revenue else 0
total_orders = filtered["order_id"].nunique()
completed_orders = completed["order_id"].nunique()
aov = total_revenue / completed_orders if completed_orders else 0
return_rate = filtered.drop_duplicates("order_id")["order_status"].eq("Returned").mean() if total_orders else 0

cols = st.columns(6)
cols[0].metric("Total Revenue", money_compact(total_revenue))
cols[1].metric("Total Profit", money_compact(total_profit))
cols[2].metric("Profit Margin", f"{profit_margin:.1%}")
cols[3].metric("Total Orders", f"{total_orders:,}")
cols[4].metric("Average Order Value", money_compact(aov))
cols[5].metric("Return Rate", f"{return_rate:.1%}")

monthly = completed.groupby("order_month", as_index=False).agg(revenue=("net_sales", "sum"), profit=("profit", "sum"))
category = completed.groupby("category", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
products = completed.groupby("product_name", as_index=False)["net_sales"].sum().nlargest(10, "net_sales")
store_revenue = completed.groupby("store_name", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
region_revenue = completed.groupby("region", as_index=False)["net_sales"].sum().sort_values("net_sales", ascending=False)
segment_revenue = completed.groupby("customer_segment", as_index=False)["net_sales"].sum()
discount_margin = completed.groupby("discount_percent_clean", as_index=False)["profit_margin"].mean()
category_order_count = filtered.groupby("category")["order_id"].nunique()
category_return_count = filtered[filtered["order_status"] == "Returned"].groupby("category")["order_id"].nunique()
return_category = pd.concat(
    [category_order_count.rename("total_orders"), category_return_count.rename("returned_orders")],
    axis=1,
).fillna(0).reset_index()
return_category["return_rate"] = return_category["returned_orders"] / return_category["total_orders"]
delivery_region = filtered.drop_duplicates("order_id").groupby("region", as_index=False)["delivery_days"].mean()

row1 = st.columns(2)
row1[0].plotly_chart(px.line(monthly, x="order_month", y="revenue", markers=True, title="Monthly Revenue Trend"))
row1[1].plotly_chart(px.line(monthly, x="order_month", y="profit", markers=True, title="Monthly Profit Trend"))

row2 = st.columns(2)
row2[0].plotly_chart(px.bar(category, x="category", y="net_sales", title="Revenue by Product Category"))
row2[1].plotly_chart(px.bar(products, x="net_sales", y="product_name", orientation="h", title="Top 10 Products by Revenue"))

row3 = st.columns(2)
row3[0].plotly_chart(px.bar(store_revenue, x="store_name", y="net_sales", title="Revenue by Store"))
row3[1].plotly_chart(px.bar(region_revenue, x="region", y="net_sales", title="Revenue by Region"))

row4 = st.columns(2)
row4[0].plotly_chart(px.pie(segment_revenue, names="customer_segment", values="net_sales", title="Customer Segment Revenue"))
row4[1].plotly_chart(px.scatter(discount_margin, x="discount_percent_clean", y="profit_margin", title="Discount vs Profit Margin Analysis"))

row5 = st.columns(2)
row5[0].plotly_chart(px.bar(return_category, x="category", y="return_rate", title="Return Rate by Category"))
row5[1].plotly_chart(px.bar(delivery_region, x="region", y="delivery_days", title="Delivery Days by Region"))

low_stock = inventory[inventory["low_stock_flag"].astype(bool)].copy()
low_stock = low_stock.merge(
    sales[["store_id", "store_name", "region", "product_id", "product_name", "category"]].drop_duplicates(),
    on=["store_id", "product_id"],
    how="left",
)
st.subheader("Low-Stock Products")
st.dataframe(
    low_stock[["region", "store_name", "product_name", "category", "stock_quantity", "reorder_level", "last_restock_date"]]
    .sort_values(["stock_quantity", "region"])
    .head(50),
)
