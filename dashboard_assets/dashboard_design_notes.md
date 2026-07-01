# Dashboard Design Notes

## Recommended Power BI Layout

Use a five-page report with consistent slicers across pages: date range, region, store, product category, and customer segment. Keep KPI cards at the top of each page and place detailed tables near the bottom for drill-down analysis.

## Page 1: Executive Overview

- KPI cards: Total Revenue, Total Profit, Profit Margin %, Average Order Value, Return Rate %, Cancellation Rate %
- Line chart: Monthly Revenue Trend
- Line chart: Monthly Profit Trend
- Bar chart: Revenue by Region
- Bar chart: Top 10 Stores by Revenue
- Table: Month-over-month revenue and profit

## Page 2: Product Performance

- Bar chart: Revenue by Product Category
- Bar chart: Top 10 Products by Revenue
- Bar chart: Top 10 Products by Profit
- Matrix: Category and Subcategory by Revenue, Profit, Quantity Sold, Margin
- Scatter plot: Discount % vs Profit Margin %

## Page 3: Store & Region Performance

- Map or filled region visual: Revenue by Region
- Bar chart: Revenue by Store
- Matrix: Store Type by Revenue, Profit, AOV, Order Count
- Line chart: Monthly Revenue by Region
- Table: Underperforming stores with low margin or low order volume

## Page 4: Customer Analysis

- Bar chart: Revenue by Customer Segment
- Bar chart: AOV by Customer Segment
- KPI cards: Total Customers, Revenue per Customer
- Matrix: Customer Segment by Orders, Revenue, Profit, AOV
- Table: Top customers by completed-order revenue

## Page 5: Inventory & Operations

- Table: Low-stock products by store
- Bar chart: Low-stock count by category
- Bar chart: Average delivery days by region
- Bar chart: Return rate by category
- Scatter plot: Delivery days vs return rate by region

## Suggested Slicers

- Date range
- Region
- Store
- Product category
- Product subcategory
- Customer segment
- Order status
- Store type

## Suggested DAX Measures

```DAX
Total Revenue =
SUM(order_items[net_sales])

Total Profit =
SUM(order_items[profit])

Profit Margin % =
DIVIDE([Total Profit], [Total Revenue])

Average Order Value =
DIVIDE(
    [Total Revenue],
    DISTINCTCOUNT(orders[order_id])
)

Return Rate % =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(orders[order_id]), orders[order_status] = "Returned"),
    DISTINCTCOUNT(orders[order_id])
)

Cancellation Rate % =
DIVIDE(
    CALCULATE(DISTINCTCOUNT(orders[order_id]), orders[order_status] = "Cancelled"),
    DISTINCTCOUNT(orders[order_id])
)

Revenue per Customer =
DIVIDE(
    [Total Revenue],
    DISTINCTCOUNT(customers[customer_id])
)

Total Quantity Sold =
SUM(order_items[quantity])
```

## Modeling Notes

- Use `orders` as the transaction header table and `order_items` as the line-item fact table.
- Create one-to-many relationships from customers, stores, and products into the fact tables.
- Treat `inventory` as an operational snapshot by store and product.
- Use completed orders for revenue and profit KPIs; use all orders for operational status KPIs such as return and cancellation rate.
