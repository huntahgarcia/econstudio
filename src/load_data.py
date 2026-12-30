
from pathlib import Path

import pandas as pd

from src.database.connection import SessionLocal
from src.database.models import Product, WeeklySales, WeeklyInventory

# --------------------------------------------------
# FILE PATH
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated_sku_week.csv"
)


# --------------------------------------------------
# LOAD INTEGRATED DATA
# --------------------------------------------------

def load_integrated_data():

    df = pd.read_csv(PROCESSED_FILE)

    print("Integrated dataset loaded.")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    return df


# --------------------------------------------------
# PREPARE PRODUCT DATA
# --------------------------------------------------

def prepare_products(df):

    products = df[
        [
            "Product variant SKU",
            "Product title (sales)",
            "Product title (inventory)"
        ]
    ].copy()

    products["title"] = (
        products["Product title (sales)"]
        .fillna(products["Product title (inventory)"])
    )

    products = products[
        ["Product variant SKU", "title"]
    ]

    products = products.dropna(
        subset=["Product variant SKU"]
    )

    products = products.drop_duplicates(
        subset=["Product variant SKU"]
    )

    products = products.rename(
        columns={"Product variant SKU": "sku"}
    )

    return products

# --------------------------------------------------
# PREPARE WEEKLY SALES DATA
# --------------------------------------------------

def prepare_weekly_sales(df):

    sales = df[
        [
            "Product variant SKU",
            "Week",
            "Net items sold",
            "_merge"
        ]
    ].copy()

    # Keep records where sales data exists.
    sales = sales[
        sales["_merge"].isin(["both", "left_only"])
    ]

    # Remove records without a SKU.
    sales = sales.dropna(
        subset=["Product variant SKU"]
    )

    # Convert week to a date.
    sales["Week"] = pd.to_datetime(
        sales["Week"]
    ).dt.date

    # Rename columns to match the database model.
    sales = sales.rename(
        columns={
            "Product variant SKU": "sku",
            "Week": "week",
            "Net items sold": "net_items_sold"
        }
    )

    sales = sales[
        ["sku", "week", "net_items_sold"]
    ]

    return sales


# --------------------------------------------------
# PREPARE WEEKLY INVENTORY DATA
# --------------------------------------------------

def prepare_weekly_inventory(df):

    inventory = df[
        [
            "Product variant SKU",
            "Week",
            "Ending inventory units",
            "Inventory units sold",
            "Days out of stock",
            "_merge"
        ]
    ].copy()

    # Keep records where inventory data exists.
    inventory = inventory[
        inventory["_merge"].isin(["both", "right_only"])
    ]

    # Remove records without a SKU.
    inventory = inventory.dropna(
        subset=["Product variant SKU"]
    )

    # Convert week to a date.
    inventory["Week"] = pd.to_datetime(
        inventory["Week"]
    ).dt.date

    # Rename columns to match the database model.
    inventory = inventory.rename(
        columns={
            "Product variant SKU": "sku",
            "Week": "week",
            "Ending inventory units": "ending_inventory_units",
            "Inventory units sold": "inventory_units_sold",
            "Days out of stock": "days_out_of_stock"
        }
    )

    inventory = inventory[
        [
            "sku",
            "week",
            "ending_inventory_units",
            "inventory_units_sold",
            "days_out_of_stock"
        ]
    ]

    return inventory


# --------------------------------------------------
# INSERT DATA INTO DATABASE
# --------------------------------------------------

def insert_data(products, sales, inventory):

    db = SessionLocal()

    try:

        # ------------------------------------------
        # INSERT PRODUCTS
        # ------------------------------------------

        product_records = [
            Product(
                sku=row["sku"],
                title=row["title"]
            )
            for _, row in products.iterrows()
        ]

        db.add_all(product_records)
        db.flush()

        # Create SKU-to-ID lookup.
        product_lookup = {
            product.sku: product.id
            for product in product_records
        }

        print("Products inserted:", len(product_records))

        # ------------------------------------------
        # INSERT WEEKLY SALES
        # ------------------------------------------

        sales_records = [
            WeeklySales(
                product_id=product_lookup[row["sku"]],
                week=row["week"],
                net_items_sold=(
                    None
                    if pd.isna(row["net_items_sold"])
                    else row["net_items_sold"]
                )
            )
            for _, row in sales.iterrows()
        ]

        db.add_all(sales_records)

        print("Weekly sales inserted:", len(sales_records))

        # ------------------------------------------
        # INSERT WEEKLY INVENTORY
        # ------------------------------------------

        inventory_records = [
            WeeklyInventory(
                product_id=product_lookup[row["sku"]],
                week=row["week"],
                ending_inventory_units=(
                    None
                    if pd.isna(row["ending_inventory_units"])
                    else row["ending_inventory_units"]
                ),
                inventory_units_sold=(
                    None
                    if pd.isna(row["inventory_units_sold"])
                    else row["inventory_units_sold"]
                ),
                days_out_of_stock=(
                    None
                    if pd.isna(row["days_out_of_stock"])
                    else row["days_out_of_stock"]
                )
            )
            for _, row in inventory.iterrows()
        ]

        db.add_all(inventory_records)

        print("Weekly inventory inserted:", len(inventory_records))

        # ------------------------------------------
        # COMMIT TRANSACTION
        # ------------------------------------------

        db.commit()

        print("\nDatabase transaction committed successfully.")

    except Exception as e:

        db.rollback()

        print("\nDatabase insertion failed.")
        print("Transaction rolled back.")
        print("Error:", e)

        raise

    finally:

        db.close()

# --------------------------------------------------
# MAIN TEST
# --------------------------------------------------


if __name__ == "__main__":

    # Load integrated dataset.
    df = load_integrated_data()

    # Prepare all three datasets.
    products = prepare_products(df)
    sales = prepare_weekly_sales(df)
    inventory = prepare_weekly_inventory(df)

    # Display preparation summary.
    print("\n===== PREPARATION SUMMARY =====")
    print("Unique products:", len(products))
    print("Weekly sales records:", len(sales))
    print("Weekly inventory records:", len(inventory))

    # Insert records into SQLite.
    print("\n===== DATABASE INSERTION =====")

    insert_data(
        products,
        sales,
        inventory
    )
