-- 1. Total revenue by month: shows seasonality and revenue trend.
SELECT
    order_month,
    ROUND(SUM(net_sales), 2) AS total_revenue
FROM sales_detail
WHERE order_status = 'Completed'
GROUP BY order_month
ORDER BY order_month;

-- 2. Total profit by month: evaluates whether revenue growth is profitable.
SELECT
    order_month,
    ROUND(SUM(profit), 2) AS total_profit
FROM sales_detail
WHERE order_status = 'Completed'
GROUP BY order_month
ORDER BY order_month;

-- 3. Top 10 products by revenue: identifies the strongest sales drivers.
SELECT
    product_id,
    product_name,
    category,
    ROUND(SUM(net_sales), 2) AS revenue
FROM sales_detail
WHERE order_status = 'Completed'
GROUP BY product_id, product_name, category
ORDER BY revenue DESC
LIMIT 10;

-- 4. Top 10 products by profit: highlights products that create the most value.
SELECT
    product_id,
    product_name,
    category,
    ROUND(SUM(profit), 2) AS profit
FROM sales_detail
WHERE order_status = 'Completed'
GROUP BY product_id, product_name, category
ORDER BY profit DESC
LIMIT 10;

-- 5. Best-performing product categories: compares category revenue, profit, and margin.
SELECT
    category,
    ROUND(SUM(net_sales), 2) AS revenue,
    ROUND(SUM(profit), 2) AS profit,
    ROUND(SUM(profit) / NULLIF(SUM(net_sales), 0), 4) AS profit_margin
FROM sales_detail
WHERE order_status = 'Completed'
GROUP BY category
ORDER BY revenue DESC;

-- 6. Revenue by store: ranks store contribution to sales.
SELECT
    s.store_name,
    s.region,
    ROUND(SUM(oi.net_sales), 2) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN stores s ON o.store_id = s.store_id
WHERE o.order_status = 'Completed'
GROUP BY s.store_name, s.region
ORDER BY revenue DESC;

-- 7. Revenue by region: compares regional performance.
SELECT
    s.region,
    ROUND(SUM(oi.net_sales), 2) AS revenue
FROM order_items oi
JOIN orders o ON oi.order_id = o.order_id
JOIN stores s ON o.store_id = s.store_id
WHERE o.order_status = 'Completed'
GROUP BY s.region
ORDER BY revenue DESC;

-- 8. Average order value: measures typical completed-order size.
SELECT
    ROUND(SUM(order_revenue) / COUNT(order_id), 2) AS average_order_value
FROM (
    SELECT
        o.order_id,
        SUM(oi.net_sales) AS order_revenue
    FROM orders o
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.order_status = 'Completed'
    GROUP BY o.order_id
);

-- 9. Return rate by category: checks which product areas create more returns.
SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS category_orders,
    COUNT(DISTINCT CASE WHEN o.order_status = 'Returned' THEN o.order_id END) AS returned_orders,
    ROUND(
        1.0 * COUNT(DISTINCT CASE WHEN o.order_status = 'Returned' THEN o.order_id END)
        / NULLIF(COUNT(DISTINCT o.order_id), 0),
        4
    ) AS return_rate
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
GROUP BY p.category
ORDER BY return_rate DESC;

-- 10. Customer segment performance: compares revenue and AOV by segment.
SELECT
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    COUNT(DISTINCT o.order_id) AS completed_orders,
    ROUND(SUM(oi.net_sales), 2) AS revenue,
    ROUND(SUM(oi.net_sales) / NULLIF(COUNT(DISTINCT o.order_id), 0), 2) AS average_order_value
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.order_status = 'Completed'
GROUP BY c.customer_segment
ORDER BY revenue DESC;

-- 11. Discount impact on profit margin: shows margin by discount band.
SELECT
    CASE
        WHEN discount_percent < 10 THEN '0-9%'
        WHEN discount_percent < 20 THEN '10-19%'
        WHEN discount_percent < 30 THEN '20-29%'
        ELSE '30%+'
    END AS discount_band,
    ROUND(SUM(net_sales), 2) AS revenue,
    ROUND(AVG(profit_margin), 4) AS average_profit_margin
FROM order_items
WHERE net_sales > 0
GROUP BY discount_band
ORDER BY discount_band;

-- 12. Low-stock products: identifies store-product combinations requiring restock.
SELECT
    s.region,
    s.store_name,
    p.product_name,
    p.category,
    i.stock_quantity,
    i.reorder_level
FROM inventory i
JOIN stores s ON i.store_id = s.store_id
JOIN products p ON i.product_id = p.product_id
WHERE i.low_stock_flag = 1
ORDER BY s.region, s.store_name, i.stock_quantity;

-- 13. Monthly order volume: monitors demand and operational workload.
SELECT
    order_month,
    COUNT(DISTINCT order_id) AS total_orders
FROM orders
GROUP BY order_month
ORDER BY order_month;

-- 14. Payment method distribution: tracks how customers prefer to pay.
SELECT
    payment_method,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(1.0 * COUNT(DISTINCT order_id) / (SELECT COUNT(*) FROM orders), 4) AS order_share
FROM orders
GROUP BY payment_method
ORDER BY orders DESC;

-- 15. Delivery performance by region: compares delivery speed and return rate.
SELECT
    s.region,
    ROUND(AVG(o.delivery_days), 2) AS average_delivery_days,
    COUNT(DISTINCT o.order_id) AS orders,
    ROUND(AVG(CASE WHEN o.order_status = 'Returned' THEN 1.0 ELSE 0.0 END), 4) AS return_rate
FROM orders o
JOIN stores s ON o.store_id = s.store_id
GROUP BY s.region
ORDER BY average_delivery_days DESC;
