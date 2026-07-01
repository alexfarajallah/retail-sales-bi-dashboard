from __future__ import annotations

from pathlib import Path
import random

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
SEED = 42


def messy_text(value: str, rng: np.random.Generator) -> str:
    """Introduce realistic casing and whitespace issues."""
    value = str(value)
    style = rng.choice(["title", "upper", "lower", "spaces"], p=[0.62, 0.12, 0.16, 0.10])
    if style == "upper":
        return value.upper()
    if style == "lower":
        return value.lower()
    if style == "spaces":
        return f"  {value} "
    return value


def weighted_dates(start: str, end: str, n: int, rng: np.random.Generator) -> pd.DatetimeIndex:
    dates = pd.date_range(start=start, end=end, freq="D")
    weights = np.ones(len(dates))
    weights += np.where(dates.month.isin([11, 12]), 2.6, 0)
    weights += np.where(dates.month.isin([6, 7]), 0.5, 0)
    weights += np.where(dates.dayofweek.isin([4, 5, 6]), 0.35, 0)
    weights = weights / weights.sum()
    return pd.DatetimeIndex(rng.choice(dates, size=n, replace=True, p=weights)).sort_values()


def build_customers(rng: np.random.Generator) -> pd.DataFrame:
    first_names = [
        "Avery", "Jordan", "Taylor", "Morgan", "Riley", "Casey", "Jamie", "Alex",
        "Cameron", "Quinn", "Parker", "Drew", "Reese", "Hayden", "Rowan", "Skyler",
        "Maya", "Noah", "Olivia", "Liam", "Emma", "Ethan", "Sophia", "Mason",
    ]
    last_names = [
        "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
        "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson", "Thomas",
        "Moore", "Martin", "Lee", "Clark", "Lewis", "Walker", "Hall",
    ]
    cities = [
        ("New York", "USA"), ("Los Angeles", "USA"), ("Chicago", "USA"),
        ("Houston", "USA"), ("Phoenix", "USA"), ("Philadelphia", "USA"),
        ("San Diego", "USA"), ("Dallas", "USA"), ("Austin", "USA"),
        ("Seattle", "USA"), ("Toronto", "Canada"), ("Vancouver", "Canada"),
        ("London", "United Kingdom"), ("Manchester", "United Kingdom"),
    ]
    segments = ["New", "Regular", "Loyal", "VIP"]
    segment_probs = [0.30, 0.40, 0.22, 0.08]
    rows = []
    for i in range(1, 801):
        city, country = cities[int(rng.integers(0, len(cities)))]
        segment = rng.choice(segments, p=segment_probs)
        rows.append(
            {
                "customer_id": f"C{i:05d}",
                "first_name": messy_text(rng.choice(first_names), rng),
                "last_name": messy_text(rng.choice(last_names), rng),
                "gender": messy_text(rng.choice(["Female", "Male", "Non-binary"], p=[0.48, 0.48, 0.04]), rng),
                "age": int(np.clip(rng.normal(38, 13), 18, 78)),
                "city": messy_text(city, rng),
                "country": messy_text(country, rng),
                "signup_date": pd.Timestamp("2022-01-01") + pd.to_timedelta(int(rng.integers(0, 1200)), unit="D"),
                "customer_segment": messy_text(segment, rng),
            }
        )
    customers = pd.DataFrame(rows)
    for col, frac in {"gender": 0.018, "age": 0.012, "city": 0.01, "customer_segment": 0.015}.items():
        customers.loc[customers.sample(frac=frac, random_state=SEED).index, col] = np.nan
    customers = pd.concat([customers, customers.sample(15, random_state=SEED + 1)], ignore_index=True)
    return customers


def build_products(rng: np.random.Generator) -> pd.DataFrame:
    catalog = {
        "Electronics": {
            "Audio": ["Wireless Earbuds", "Bluetooth Speaker", "Noise Cancelling Headphones"],
            "Computing": ["Laptop Sleeve", "USB-C Hub", "Wireless Mouse", "Mechanical Keyboard"],
            "Mobile": ["Phone Case", "Fast Charger", "Screen Protector"],
        },
        "Clothing": {
            "Men": ["Oxford Shirt", "Slim Jeans", "Performance Jacket"],
            "Women": ["Wrap Dress", "Denim Jacket", "Yoga Leggings"],
            "Kids": ["Graphic Tee", "Hoodie", "Sneakers"],
        },
        "Home & Kitchen": {
            "Cookware": ["Ceramic Pan", "Knife Set", "Mixing Bowls"],
            "Decor": ["Table Lamp", "Cotton Throw", "Wall Clock"],
            "Storage": ["Drawer Organizer", "Pantry Bins", "Laundry Basket"],
        },
        "Beauty": {
            "Skincare": ["Vitamin C Serum", "Moisturizer", "Face Cleanser"],
            "Haircare": ["Repair Shampoo", "Curl Cream", "Hair Dryer"],
            "Cosmetics": ["Matte Lipstick", "Foundation", "Brow Pencil"],
        },
        "Sports": {
            "Fitness": ["Resistance Bands", "Kettlebell", "Training Mat"],
            "Outdoor": ["Hiking Backpack", "Water Bottle", "Running Cap"],
            "Team Sports": ["Basketball", "Soccer Ball", "Training Cones"],
        },
        "Books": {
            "Fiction": ["Mystery Novel", "Historical Fiction", "Sci-Fi Paperback"],
            "Business": ["Leadership Handbook", "Analytics Primer", "Finance Basics"],
            "Children": ["Picture Book", "Young Reader Set", "Activity Workbook"],
        },
    }
    brands = ["Northline", "UrbanPeak", "BrightCo", "CasaNova", "EverFit", "NovaWorks", "Purely", "Readwell"]
    rows = []
    product_id = 1
    while product_id <= 150:
        category = rng.choice(list(catalog.keys()))
        subcategory = rng.choice(list(catalog[category].keys()))
        base_name = rng.choice(catalog[category][subcategory])
        brand = rng.choice(brands)
        base_price = {
            "Electronics": rng.uniform(18, 260),
            "Clothing": rng.uniform(12, 120),
            "Home & Kitchen": rng.uniform(8, 180),
            "Beauty": rng.uniform(6, 90),
            "Sports": rng.uniform(9, 150),
            "Books": rng.uniform(5, 45),
        }[category]
        unit_cost = round(base_price * rng.uniform(0.42, 0.68), 2)
        unit_price = round(base_price, 2)
        rows.append(
            {
                "product_id": f"P{product_id:04d}",
                "product_name": messy_text(f"{brand} {base_name}", rng),
                "category": messy_text(category, rng),
                "subcategory": messy_text(subcategory, rng),
                "brand": messy_text(brand, rng),
                "unit_cost": unit_cost,
                "unit_price": unit_price,
            }
        )
        product_id += 1
    products = pd.DataFrame(rows)
    products.loc[products.sample(frac=0.025, random_state=SEED + 2).index, "brand"] = np.nan
    products.loc[products.sample(frac=0.01, random_state=SEED + 3).index, "unit_price"] = np.nan
    products = pd.concat([products, products.sample(5, random_state=SEED + 4)], ignore_index=True)
    return products


def build_stores(rng: np.random.Generator) -> pd.DataFrame:
    store_seed = [
        ("New York", "USA", "Northeast"),
        ("Boston", "USA", "Northeast"),
        ("Chicago", "USA", "Midwest"),
        ("Detroit", "USA", "Midwest"),
        ("Dallas", "USA", "South"),
        ("Atlanta", "USA", "South"),
        ("Los Angeles", "USA", "West"),
        ("Seattle", "USA", "West"),
        ("Toronto", "Canada", "Canada"),
        ("Vancouver", "Canada", "Canada"),
        ("London", "United Kingdom", "UK"),
        ("Manchester", "United Kingdom", "UK"),
        ("Phoenix", "USA", "Southwest"),
        ("Denver", "USA", "West"),
        ("Online", "Multi-country", "Online"),
    ]
    types = ["Mall", "High Street", "Online", "Outlet"]
    rows = []
    for i, (city, country, region) in enumerate(store_seed, start=1):
        store_type = "Online" if city == "Online" else rng.choice(types, p=[0.34, 0.32, 0.04, 0.30])
        store_name = "Online Store" if city == "Online" else f"{city} {store_type}"
        rows.append(
            {
                "store_id": f"S{i:03d}",
                "store_name": messy_text(store_name, rng),
                "city": messy_text(city, rng),
                "country": messy_text(country, rng),
                "region": messy_text(region, rng),
                "opening_date": pd.Timestamp("2017-01-01") + pd.to_timedelta(int(rng.integers(0, 2400)), unit="D"),
                "store_type": messy_text(store_type, rng),
            }
        )
    stores = pd.DataFrame(rows)
    stores.loc[stores.sample(1, random_state=SEED + 5).index, "region"] = np.nan
    stores = pd.concat([stores, stores.sample(2, random_state=SEED + 6)], ignore_index=True)
    return stores


def build_orders(customers: pd.DataFrame, stores: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    unique_customers = customers.drop_duplicates("customer_id")
    unique_stores = stores.drop_duplicates("store_id")
    order_dates = weighted_dates("2024-01-01", "2025-12-31", 7000, rng)
    rows = []
    for i, order_date in enumerate(order_dates, start=1):
        status = rng.choice(["Completed", "Returned", "Cancelled"], p=[0.885, 0.075, 0.040])
        delivery_days = int(np.clip(rng.normal(4.2, 1.7), 0, 14))
        if status == "Returned":
            delivery_days += int(rng.choice([0, 1, 2, 3], p=[0.35, 0.30, 0.22, 0.13]))
        rows.append(
            {
                "order_id": f"O{i:06d}",
                "customer_id": rng.choice(unique_customers["customer_id"].to_numpy()),
                "store_id": rng.choice(unique_stores["store_id"].to_numpy(), p=store_probabilities(unique_stores)),
                "order_date": order_date,
                "order_status": messy_text(status, rng),
                "payment_method": messy_text(rng.choice(["Card", "Cash", "Bank Transfer", "Digital Wallet"], p=[0.49, 0.12, 0.16, 0.23]), rng),
                "delivery_days": delivery_days,
            }
        )
    orders = pd.DataFrame(rows)
    orders.loc[orders.sample(frac=0.008, random_state=SEED + 7).index, "delivery_days"] = np.nan
    orders.loc[orders.sample(frac=0.006, random_state=SEED + 8).index, "payment_method"] = np.nan
    orders = pd.concat([orders, orders.sample(35, random_state=SEED + 9)], ignore_index=True)
    return orders


def store_probabilities(stores: pd.DataFrame) -> np.ndarray:
    weights = []
    for _, row in stores.iterrows():
        region = str(row["region"]).strip().title()
        store_type = str(row["store_type"]).strip().title()
        weight = {
            "Online": 2.6,
            "West": 1.25,
            "Northeast": 1.15,
            "South": 1.05,
            "Midwest": 0.92,
            "Canada": 0.86,
            "UK": 0.80,
            "Southwest": 0.74,
        }.get(region, 0.90)
        if store_type == "Outlet":
            weight *= 0.82
        weights.append(weight)
    probs = np.array(weights, dtype=float)
    return probs / probs.sum()


def build_order_items(orders: pd.DataFrame, products: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    unique_orders = orders.drop_duplicates("order_id")
    unique_products = products.drop_duplicates("product_id").copy()
    unique_products["category_clean"] = unique_products["category"].astype(str).str.strip().str.title()
    category_boost = {
        "Electronics": 1.4,
        "Clothing": 1.25,
        "Home & Kitchen": 1.0,
        "Beauty": 1.05,
        "Sports": 0.9,
        "Books": 0.72,
    }
    weights = unique_products["category_clean"].map(category_boost).fillna(1.0).to_numpy()
    weights = weights / weights.sum()
    rows = []
    order_item_id = 1
    for _, order in unique_orders.iterrows():
        item_count = int(rng.choice([1, 2, 3, 4, 5, 6], p=[0.16, 0.24, 0.25, 0.19, 0.11, 0.05]))
        selected = rng.choice(unique_products["product_id"].to_numpy(), size=item_count, replace=False, p=weights)
        month = pd.Timestamp(order["order_date"]).month
        for product_id in selected:
            product = unique_products.loc[unique_products["product_id"] == product_id].iloc[0]
            quantity = int(rng.choice([1, 2, 3, 4, 5], p=[0.44, 0.31, 0.15, 0.07, 0.03]))
            if rng.random() < 0.006:
                quantity = int(rng.choice([25, 40, 60, 90]))
            discount = float(rng.choice([0, 5, 10, 15, 20, 25, 30], p=[0.34, 0.16, 0.18, 0.13, 0.10, 0.06, 0.03]))
            if month in [11, 12]:
                discount += float(rng.choice([0, 5, 10, 15], p=[0.38, 0.30, 0.22, 0.10]))
            if rng.random() < 0.007:
                discount = float(rng.choice([70, 85, 95]))
            sale_price = product["unit_price"]
            if pd.isna(sale_price):
                sale_price = round(float(product["unit_cost"]) * rng.uniform(1.45, 1.9), 2)
            rows.append(
                {
                    "order_item_id": f"OI{order_item_id:07d}",
                    "order_id": order["order_id"],
                    "product_id": product_id,
                    "quantity": quantity,
                    "discount_percent": discount,
                    "unit_price_at_sale": round(float(sale_price) * rng.uniform(0.96, 1.04), 2),
                }
            )
            order_item_id += 1
    items = pd.DataFrame(rows)
    items.loc[items.sample(frac=0.006, random_state=SEED + 10).index, "discount_percent"] = np.nan
    items.loc[items.sample(frac=0.004, random_state=SEED + 11).index, "unit_price_at_sale"] = np.nan
    items = pd.concat([items, items.sample(80, random_state=SEED + 12)], ignore_index=True)
    return items


def build_inventory(stores: pd.DataFrame, products: pd.DataFrame, rng: np.random.Generator) -> pd.DataFrame:
    unique_stores = stores.drop_duplicates("store_id")
    unique_products = products.drop_duplicates("product_id")
    rows = []
    inventory_id = 1
    for store_id in unique_stores["store_id"]:
        for product_id in unique_products["product_id"]:
            reorder_level = int(rng.integers(8, 45))
            stock_quantity = int(rng.poisson(38))
            if rng.random() < 0.12:
                stock_quantity = int(rng.integers(0, max(1, reorder_level)))
            rows.append(
                {
                    "inventory_id": f"I{inventory_id:07d}",
                    "store_id": store_id,
                    "product_id": product_id,
                    "stock_quantity": stock_quantity,
                    "reorder_level": reorder_level,
                    "last_restock_date": pd.Timestamp("2025-01-01") + pd.to_timedelta(int(rng.integers(0, 365)), unit="D"),
                }
            )
            inventory_id += 1
    inventory = pd.DataFrame(rows)
    inventory.loc[inventory.sample(frac=0.004, random_state=SEED + 13).index, "stock_quantity"] = np.nan
    inventory = pd.concat([inventory, inventory.sample(25, random_state=SEED + 14)], ignore_index=True)
    return inventory


def main() -> None:
    random.seed(SEED)
    rng = np.random.default_rng(SEED)
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    customers = build_customers(rng)
    products = build_products(rng)
    stores = build_stores(rng)
    orders = build_orders(customers, stores, rng)
    order_items = build_order_items(orders, products, rng)
    inventory = build_inventory(stores, products, rng)

    datasets = {
        "customers.csv": customers,
        "products.csv": products,
        "stores.csv": stores,
        "orders.csv": orders,
        "order_items.csv": order_items,
        "inventory.csv": inventory,
    }
    for filename, df in datasets.items():
        df.to_csv(RAW_DIR / filename, index=False)
        print(f"Generated {filename}: {len(df):,} rows")


if __name__ == "__main__":
    main()
