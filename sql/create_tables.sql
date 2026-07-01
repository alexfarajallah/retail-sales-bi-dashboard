PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS sales_detail;
DROP TABLE IF EXISTS inventory;
DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS stores;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id TEXT PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    gender TEXT NOT NULL,
    age INTEGER NOT NULL,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    signup_date TEXT NOT NULL,
    customer_segment TEXT NOT NULL
);

CREATE TABLE products (
    product_id TEXT PRIMARY KEY,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT NOT NULL,
    brand TEXT NOT NULL,
    unit_cost REAL NOT NULL,
    unit_price REAL NOT NULL
);

CREATE TABLE stores (
    store_id TEXT PRIMARY KEY,
    store_name TEXT NOT NULL,
    city TEXT NOT NULL,
    country TEXT NOT NULL,
    region TEXT NOT NULL,
    opening_date TEXT NOT NULL,
    store_type TEXT NOT NULL
);

CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    store_id TEXT NOT NULL,
    order_date TEXT NOT NULL,
    order_status TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    delivery_days REAL NOT NULL,
    order_month TEXT NOT NULL,
    order_year INTEGER NOT NULL,
    order_quarter TEXT NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

CREATE TABLE order_items (
    order_item_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    discount_percent REAL NOT NULL,
    unit_price_at_sale REAL NOT NULL,
    gross_sales REAL NOT NULL,
    discount_amount REAL NOT NULL,
    net_sales REAL NOT NULL,
    cost REAL NOT NULL,
    profit REAL NOT NULL,
    profit_margin REAL,
    quantity_outlier_flag INTEGER NOT NULL,
    discount_outlier_flag INTEGER NOT NULL,
    order_month TEXT NOT NULL,
    order_year INTEGER NOT NULL,
    order_quarter TEXT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE inventory (
    inventory_id TEXT PRIMARY KEY,
    store_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    stock_quantity INTEGER NOT NULL,
    reorder_level INTEGER NOT NULL,
    last_restock_date TEXT NOT NULL,
    low_stock_flag INTEGER NOT NULL,
    FOREIGN KEY (store_id) REFERENCES stores(store_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

CREATE TABLE sales_detail (
    order_item_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    product_id TEXT NOT NULL,
    quantity REAL NOT NULL,
    discount_percent REAL,
    unit_price_at_sale REAL,
    quantity_outlier_flag INTEGER NOT NULL,
    discount_outlier_flag INTEGER NOT NULL,
    quantity_clean INTEGER NOT NULL,
    discount_percent_clean REAL NOT NULL,
    unit_cost REAL NOT NULL,
    unit_price REAL NOT NULL,
    category TEXT NOT NULL,
    subcategory TEXT NOT NULL,
    product_name TEXT NOT NULL,
    brand TEXT NOT NULL,
    customer_id TEXT NOT NULL,
    store_id TEXT NOT NULL,
    customer_segment TEXT NOT NULL,
    customer_city TEXT NOT NULL,
    customer_country TEXT NOT NULL,
    store_name TEXT NOT NULL,
    store_city TEXT NOT NULL,
    store_country TEXT NOT NULL,
    region TEXT NOT NULL,
    store_type TEXT NOT NULL,
    order_date TEXT NOT NULL,
    order_status TEXT NOT NULL,
    payment_method TEXT NOT NULL,
    delivery_days REAL NOT NULL,
    order_month TEXT NOT NULL,
    order_year INTEGER NOT NULL,
    order_quarter TEXT NOT NULL,
    gross_sales REAL NOT NULL,
    discount_amount REAL NOT NULL,
    net_sales REAL NOT NULL,
    cost REAL NOT NULL,
    profit REAL NOT NULL,
    profit_margin REAL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id),
    FOREIGN KEY (store_id) REFERENCES stores(store_id)
);

CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(order_status);
CREATE INDEX idx_sales_month ON sales_detail(order_month);
CREATE INDEX idx_sales_category ON sales_detail(category);
CREATE INDEX idx_inventory_low_stock ON inventory(low_stock_flag);
