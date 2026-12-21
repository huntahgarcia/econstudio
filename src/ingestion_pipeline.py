import json
from pathlib import Path

from src.data_loader import (
    load_sales_data,
    load_inventory_data,
)

from src.data_validation import validate_datasets

from src.data_integration import integrate_datasets




PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"
PROCESSED_DIR = DATA_DIR / "processed"




def initialize_directories():
    """Create required output directories."""

    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True
    )




def save_dataframe(df, filename):
    """Save a DataFrame to the processed directory."""

    output_path = PROCESSED_DIR / filename

    df.to_csv(
        output_path,
        index=False
    )

    return output_path




def run_ingestion():
    """Load, validate, integrate, and save the source datasets."""

    initialize_directories()

    # 1. Load source datasets
    print("\nLoading source datasets...")

    sales_df = load_sales_data()
    inventory_df = load_inventory_data()

    print(f"Sales rows loaded: {len(sales_df):,}")
    print(f"Inventory rows loaded: {len(inventory_df):,}")

    # 2. Validate source datasets
    print("\nValidating source datasets...")

    validation_reports = validate_datasets(
        sales_df,
        inventory_df
    )

    # Display validation results
    for dataset_name, report in validation_reports.items():
        print(f"\n{dataset_name.upper()} VALIDATION")

        print("Valid:", report.get("valid", False))
        print("Errors:", len(report["errors"]))
        print("Warnings:", len(report["warnings"]))

        for error in report["errors"]:
            print("ERROR:", error)

        for warning in report["warnings"]:
            print("WARNING:", warning)

    # Stop if either dataset has validation errors
    invalid_datasets = [
        name
        for name, report in validation_reports.items()
        if report.get("valid") is not True
    ]

    if invalid_datasets:
        raise ValueError(
            "Ingestion stopped. Validation failed for: "
            + ", ".join(invalid_datasets)
        )

    # 3. Integrate datasets
    print("\nIntegrating sales and inventory...")

    results = integrate_datasets(
        sales_df,
        inventory_df
    )

    # 4. Save processed datasets
    print("\nSaving processed datasets...")

    save_dataframe(
        results["integrated"],
        "integrated_sku_week.csv"
    )

    save_dataframe(
        results["sales_only"],
        "sales_only.csv"
    )

    save_dataframe(
        results["inventory_only"],
        "inventory_only.csv"
    )

    save_dataframe(
        results["sales_unmatched_sku"],
        "sales_missing_sku.csv"
    )

    save_dataframe(
        results["inventory_unmatched_sku"],
        "inventory_missing_sku.csv"
    )

    # 5. Save ingestion report
    report = {
        "validation": validation_reports,
        "integration": results["report"]
    }

    report_path = PROCESSED_DIR / "ingestion_report.json"

    with open(report_path, "w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            default=str
        )

    # 6. Print final summary
    print("\n===== INGESTION COMPLETE =====")

    for key, value in results["report"].items():
        print(f"{key}: {value}")

    print(f"\nProcessed files saved to: {PROCESSED_DIR}")

    return report




if __name__ == "__main__":
    run_ingestion()
