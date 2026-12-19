
import numpy as np
import pandas as pd


# --------------------------------------------------
# REQUIRED DATA STRUCTURES
# --------------------------------------------------

SALES_REQUIRED_COLUMNS = [
    "Product variant SKU",
    "Product variant title",
    "Week",
    "Net items sold",
]

INVENTORY_REQUIRED_COLUMNS = [
    "Product variant SKU",
    "Product variant title",
    "Week",
    "Ending inventory units",
    "Inventory units sold",
    "Days out of stock",
]

COUNT_COLUMNS = [
    "Net items sold",
    "Ending inventory units",
    "Inventory units sold",
]


# --------------------------------------------------
# VALIDATION HELPERS
# --------------------------------------------------

def add_issue(report, severity, message):
    """Add a validation issue to the report."""

    report[severity].append(message)


def validate_required_columns(df, required_columns, report):
    """Check that all required columns exist."""

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        add_issue(
            report,
            "errors",
            f"Missing required columns: {missing}"
        )

    return not missing


def validate_dates(df, report):
    """Check that Week contains valid dates."""

    dates = pd.to_datetime(df["Week"], errors="coerce")

    invalid_count = int(dates.isna().sum())

    if invalid_count:
        add_issue(
            report,
            "errors",
            f"{invalid_count} rows contain missing or invalid dates."
        )

    else:
        report["date_range"] = {
            "earliest": str(dates.min().date()),
            "latest": str(dates.max().date()),
        }


def validate_numeric_column(
    df,
    column,
    report,
    allow_missing=False,
    require_integer=False,
):
    """Check numeric values without changing the source DataFrame."""

    original = df[column]
    numeric = pd.to_numeric(original, errors="coerce")

    invalid = original.notna() & numeric.isna()

    if invalid.any():
        add_issue(
            report,
            "errors",
            f"{column}: {int(invalid.sum())} non-numeric values."
        )

    missing_count = int(numeric.isna().sum())

    if missing_count:
        severity = "warnings" if allow_missing else "errors"

        add_issue(
            report,
            severity,
            f"{column}: {missing_count} missing values."
        )

    valid_numeric = numeric.dropna()

    if not valid_numeric.empty:
        finite = np.isfinite(valid_numeric)

        if not finite.all():
            add_issue(
                report,
                "errors",
                f"{column}: contains infinite values."
            )

        if require_integer:
            fractional = valid_numeric % 1 != 0

            if fractional.any():
                add_issue(
                    report,
                    "errors",
                    f"{column}: contains non-integer values."
                )


def validate_sku_week_duplicates(df, report):
    """Check duplicate SKU/week pairs among identified variants."""

    valid_sku = (
        df["Product variant SKU"].notna()
        & df["Product variant SKU"].str.strip().ne("")
    )

    identified = df.loc[valid_sku]

    duplicates = identified.duplicated(
        subset=["Product variant SKU", "Week"],
        keep=False,
    )

    duplicate_rows = int(duplicates.sum())

    if duplicate_rows:
        duplicate_pairs = identified.loc[
            duplicates,
            ["Product variant SKU", "Week"]
        ].drop_duplicates()

        add_issue(
            report,
            "errors",
            (
                f"{len(duplicate_pairs)} duplicate SKU/week pairs "
                f"involving {duplicate_rows} rows."
            )
        )


# --------------------------------------------------
# MAIN VALIDATION FUNCTION
# --------------------------------------------------

def validate_dataset(df, dataset_name):
    """Validate one sales or inventory DataFrame."""

    report = {
        "dataset": dataset_name,
        "rows": len(df),
        "columns": len(df.columns),
        "errors": [],
        "warnings": [],
        "date_range": None,
    }

    if dataset_name == "sales":
        required_columns = SALES_REQUIRED_COLUMNS

    elif dataset_name == "inventory":
        required_columns = INVENTORY_REQUIRED_COLUMNS

    else:
        raise ValueError(
            "dataset_name must be 'sales' or 'inventory'."
        )

    has_required_columns = validate_required_columns(
        df,
        required_columns,
        report,
    )

    if not has_required_columns:
        return report

    # Missing SKU values are warnings for now.
    sku_missing = (
        df["Product variant SKU"].isna()
        | df["Product variant SKU"].str.strip().eq("").fillna(False)
    )

    if sku_missing.any():
        add_issue(
            report,
            "warnings",
            f"{int(sku_missing.sum())} rows have missing SKUs."
        )

    # Missing product titles are warnings.
    title_missing = (
        df["Product variant title"].isna()
        | df["Product variant title"].str.strip().eq("").fillna(False)
    )

    if title_missing.any():
        add_issue(
            report,
            "warnings",
            f"{int(title_missing.sum())} rows have missing product titles."
        )

    validate_dates(df, report)

    # Check duplicate SKU/week combinations.
    validate_sku_week_duplicates(df, report)

    # Validate numeric fields.
    if dataset_name == "sales":
        validate_numeric_column(
            df,
            "Net items sold",
            report,
            require_integer=True,
        )

        negative_sales = (
            pd.to_numeric(df["Net items sold"], errors="coerce") < 0
        )

        if negative_sales.any():
            add_issue(
                report,
                "warnings",
                f"{int(negative_sales.sum())} rows have negative net sales."
            )

    if dataset_name == "inventory":
        for column in COUNT_COLUMNS[1:]:
            validate_numeric_column(
                df,
                column,
                report,
                require_integer=True,
            )

        validate_numeric_column(
            df,
            "Days out of stock",
            report,
            allow_missing=True,
        )

        negative_inventory = (
            pd.to_numeric(
                df["Ending inventory units"],
                errors="coerce"
            ) < 0
        )

        if negative_inventory.any():
            add_issue(
                report,
                "warnings",
                (
                    f"{int(negative_inventory.sum())} rows "
                    "have negative ending inventory."
                )
            )

    report["valid"] = len(report["errors"]) == 0

    return report


# --------------------------------------------------
# VALIDATE BOTH DATASETS
# --------------------------------------------------

def validate_datasets(sales_df, inventory_df):
    """Validate both source datasets."""

    return {
        "sales": validate_dataset(sales_df, "sales"),
        "inventory": validate_dataset(inventory_df, "inventory"),
    }
