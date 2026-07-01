# Retail Sales & Operations BI Dashboard

## Business Problem

A fictional retail company sells products across multiple stores, regions, and customer segments. Management needs a clearer view of revenue trends, profitability, product performance, store performance, customer value, inventory risk, discounts, and delivery operations.

This project turns messy raw retail data into cleaned datasets, a relational SQLite database, KPI reports, SQL analysis, and an interactive Streamlit dashboard.

## Project Objective

The goal is to demonstrate an end-to-end Junior Data Analyst / BI Trainee workflow:

- Generate realistic business data with common data quality issues
- Clean and transform CSV files using Python and pandas
- Create calculated sales and profitability fields
- Load processed data into SQLite with relational tables
- Answer business questions using SQL
- Export KPI-ready reporting tables
- Build a dashboard-ready dataset for Streamlit, Power BI, or Excel
- Communicate business insights for non-technical stakeholders

## Tools Used

- Python
- pandas
- NumPy
- SQLite
- SQL
- CSV
- Streamlit
- Plotly
- Jupyter Notebook

## Dataset Description

The project includes six raw CSV datasets:

- `customers.csv`: customer demographics, signup dates, and customer segment
- `products.csv`: product catalog, categories, brands, costs, and prices
- `stores.csv`: store locations, regions, opening dates, and store type
- `orders.csv`: order header data, status, payment method, and delivery days
- `order_items.csv`: line-item product quantities, discounts, and sale prices
- `inventory.csv`: store-product stock levels, reorder thresholds, and restock dates

The generated raw data includes 7,000 cleanable orders, more than 21,000 order items, 800 customers, 150 products, 15 stores, and 24 months of order history. The raw files intentionally include duplicate rows, missing values, inconsistent text formatting, discount outliers, quantity outliers, returns, cancellations, seasonal sales patterns, and low-stock cases.

## Data Cleaning Steps

The cleaning pipeline in `src/clean_data.py` performs these steps:

- Removes duplicate rows by primary business keys
- Standardizes text casing and whitespace
- Handles missing values using logical defaults or medians
- Converts date columns to datetime-compatible formats
- Validates customer, product, store, and order relationships
- Flags quantity and discount outliers
- Caps unrealistic quantity and discount values for analysis
- Creates calculated fields for gross sales, discounts, net sales, cost, profit, margin, month, year, and quarter
- Saves cleaned datasets to `data/processed/`

## KPIs Calculated

The KPI pipeline exports `reports/kpi_summary.csv` and supporting report tables. Key KPIs from the generated dataset:

- Total Revenue: `$2,678,829`
- Total Profit: `$1,010,892`
- Profit Margin: `37.7%`
- Total Orders: `7,000`
- Average Order Value: `$431.17`
- Return Rate: `7.2%`
- Cancellation Rate: `4.0%`
- Total Customers: `800`
- Revenue per Customer: `$3,348.54`
- Top Product Category: `Electronics`
- Best Store: `Online Store`
- Best Region: `West`
- Low Stock Product Count: `668`
- Average Delivery Days: `3.8`

## SQL Analysis Included

The file `sql/business_queries.sql` includes 15 business-focused SQL queries:

1. Total revenue by month
2. Total profit by month
3. Top 10 products by revenue
4. Top 10 products by profit
5. Best-performing product categories
6. Revenue by store
7. Revenue by region
8. Average order value
9. Return rate by category
10. Customer segment performance
11. Discount impact on profit margin
12. Low-stock products
13. Monthly order volume
14. Payment method distribution
15. Delivery performance by region

## Dashboard Features

The Streamlit dashboard in `src/dashboard.py` includes:

- Date range, region, store, product category, and customer segment filters
- KPI cards for revenue, profit, margin, orders, AOV, and return rate
- Monthly revenue and profit trends
- Revenue by product category
- Top 10 products by revenue
- Revenue by store
- Revenue by region
- Customer segment revenue
- Discount vs profit margin analysis
- Low-stock products table
- Return rate by category
- Delivery days by region

## Main Business Insights

These insights are generated from the actual project data and exported to `reports/business_insights.md`:

- Highest revenue month: `2025-12` with `$249,418` in completed net sales.
- Most profitable category: `Electronics`, contributing `$416,644` in profit.
- Underperforming region: `Southwest` generated the lowest completed-order revenue.
- High discounts reduced profitability: orders with discounts of 30% or more averaged `10.8%` profit margin versus `43.3%` for discounts of 5% or less.
- Highest AOV segment: `Loyal` customers averaged `$441` per completed order.
- Inventory watchlist: `668` store-product combinations are at or below reorder level.
- Delivery delays appear connected to returns: high-delivery-time orders returned at `16.7%` versus `5.4%` for faster orders.

## How to Run the Project

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate raw datasets:

```bash
python src/generate_data.py
```

Clean and transform the data:

```bash
python src/clean_data.py
```

Build the SQLite database:

```bash
python src/build_database.py
```

Export KPI reports:

```bash
python src/kpi_analysis.py
```

Run the Streamlit dashboard:

```bash
streamlit run src/dashboard.py
```

On Windows, this helper also starts the dashboard with the same settings:

```powershell
.\start_dashboard.ps1
```

## Project Structure

```text
retail-sales-bi-dashboard/
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- database/
|-- notebooks/
|   `-- exploratory_analysis.ipynb
|-- src/
|   |-- generate_data.py
|   |-- clean_data.py
|   |-- build_database.py
|   |-- kpi_analysis.py
|   `-- dashboard.py
|-- sql/
|   |-- create_tables.sql
|   |-- insert_data.sql
|   `-- business_queries.sql
|-- reports/
|   |-- kpi_summary.csv
|   |-- monthly_sales.csv
|   |-- product_performance.csv
|   |-- store_performance.csv
|   |-- customer_segments.csv
|   |-- low_stock_products.csv
|   |-- return_rate_by_category.csv
|   |-- delivery_performance_by_region.csv
|   `-- business_insights.md
|-- dashboard_assets/
|   `-- dashboard_design_notes.md
|-- README.md
|-- requirements.txt
|-- start_dashboard.ps1
`-- .gitignore
```

## Screenshots

### KPI Cards and Monthly Trends

![KPI cards and monthly revenue/profit trends](dashboard_assets/screenshots/01_kpi_monthly_trends.png)

### Product and Category Performance

![Product and category performance charts](dashboard_assets/screenshots/02_product_category_performance.png)

### Store and Region Performance

![Store and region performance charts](dashboard_assets/screenshots/03_store_region_performance.png)

### Low-Stock Products

![Low-stock products table](dashboard_assets/screenshots/04_low_stock_products.png)

## Future Improvements

- Add automated data quality checks
- Add unit tests for transformation logic
- Create a star-schema version of the data model
- Add a formal date dimension table
- Add forecasting for monthly revenue
- Add customer lifetime value analysis
- Add Power BI screenshots after importing processed CSV files
- Add deployment instructions for Streamlit Community Cloud
