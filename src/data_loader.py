
from pathlib import Path

import pandas as pd



PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

SALES_FILE = DATA_DIR / "sku-sold.csv"
INVENTORY_FILE = DATA_DIR / "sku-inventory.csv"




def read_csv_file(file_path: str | Path) -> pd.DataFrame:
    """
    Read a CSV file and return its contents as a DataFrame.

    Preserves SKU, product title, and week as strings.
    Does not clean or modify the source records.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        encoding="utf-8-sig",
        dtype={
            "Product variant SKU": "string",
            "Product variant title": "string",
            "Week": "string",
        },
    )

    return df




def load_sales_data(
    file_path: str | Path = SALES_FILE,
) -> pd.DataFrame:
    """Load weekly product sales data."""

    return read_csv_file(file_path)




def load_inventory_data(
    file_path: str | Path = INVENTORY_FILE,
) -> pd.DataFrame:
    """Load weekly product inventory data."""

    return read_csv_file(file_path)
