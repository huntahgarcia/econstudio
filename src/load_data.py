from pathlib import Path

import pandas as pd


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
# MAIN TEST
# --------------------------------------------------

if __name__ == "__main__":

    df = load_integrated_data()

    products = prepare_products(df)
    print("\n===== PRODUCT DATA =====")
    print("Unique products:", len(products))
    print(products.head(10).to_string(index=False))

    sales = prepare_weekly_sales(df)
    print("\n===== WEEKLY SALES =====")
    print("Weekly sales records:", len(sales))
    print(sales.head(10).to_string(index=False))

    inventory = prepare_weekly_inventory(df)
    print("\n===== WEEKLY INVENTORY =====")
    print("Weekly inventory records:", len(inventory))
    print(inventory.head(10).to_string(index=False))
