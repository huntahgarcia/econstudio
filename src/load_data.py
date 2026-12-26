from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[2]

PROCESSED_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated_sku_week.csv"
)


def load_integrated_data():

    df = pd.read_csv(PROCESSED_FILE)

    print("Integrated dataset loaded.")
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    return df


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


if __name__ == "__main__":

    df = load_integrated_data()

    products = prepare_products(df)

    print("\n===== PRODUCT DATA =====")
    print("Unique products:", len(products))
    print(products.head(10).to_string(index=False))
