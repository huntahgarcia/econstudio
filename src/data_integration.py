import pandas as pd


JOIN_KEYS = ["Product variant SKU", "Week"]


def integrate_datasets(sales_df, inventory_df):
    """
    Integrate sales and inventory using SKU + Week.

    Identified records are outer-joined.
    Records without SKUs are preserved separately.
    Original input DataFrames are not modified.
    """

    sales = sales_df.copy()
    inventory = inventory_df.copy()


    for df in [sales, inventory]:
        df["Product variant SKU"] = (
            df["Product variant SKU"].str.strip()
        )

        df["Week"] = pd.to_datetime(
            df["Week"],
            errors="raise"
        )


    sales_has_sku = (
        sales["Product variant SKU"].notna()
        & sales["Product variant SKU"].ne("")
    )

    inventory_has_sku = (
        inventory["Product variant SKU"].notna()
        & inventory["Product variant SKU"].ne("")
    )

    sales_valid = sales.loc[sales_has_sku].copy()
    inventory_valid = inventory.loc[inventory_has_sku].copy()

    sales_unmatched_sku = sales.loc[~sales_has_sku].copy()
    inventory_unmatched_sku = inventory.loc[
        ~inventory_has_sku
    ].copy()

  

    sales_duplicates = sales_valid.duplicated(
        subset=JOIN_KEYS,
        keep=False
    )

    inventory_duplicates = inventory_valid.duplicated(
        subset=JOIN_KEYS,
        keep=False
    )

    if sales_duplicates.any():
        raise ValueError(
            "Sales contains duplicate SKU/week combinations. "
            "Resolve these before integration."
        )

    if inventory_duplicates.any():
        raise ValueError(
            "Inventory contains duplicate SKU/week combinations. "
            "Resolve these before integration."
        )

  

    sales_valid = sales_valid.rename(
        columns={
            "Product variant title": "Product title (sales)"
        }
    )

    inventory_valid = inventory_valid.rename(
        columns={
            "Product variant title": "Product title (inventory)"
        }
    )

   

    integrated = sales_valid.merge(
        inventory_valid,
        on=JOIN_KEYS,
        how="outer",
        indicator=True,
        validate="one_to_one",
    )

   

    sales_only = integrated.loc[
        integrated["_merge"] == "left_only"
    ].copy()

    inventory_only = integrated.loc[
        integrated["_merge"] == "right_only"
    ].copy()

   

    match_counts = integrated["_merge"].value_counts()

    matched_count = int(match_counts.get("both", 0))
    sales_only_count = int(match_counts.get("left_only", 0))
    inventory_only_count = int(match_counts.get("right_only", 0))

    total_combinations = len(integrated)

    match_rate = (
        matched_count / total_combinations * 100
        if total_combinations
        else 0
    )

    report = {
        "sales_source_rows": len(sales),
        "inventory_source_rows": len(inventory),

        "sales_identified_rows": len(sales_valid),
        "inventory_identified_rows": len(inventory_valid),

        "matched_records": matched_count,
        "sales_only_records": sales_only_count,
        "inventory_only_records": inventory_only_count,

        "total_identified_combinations": total_combinations,
        "match_rate_percentage": round(match_rate, 2),

        "sales_missing_sku_rows": len(sales_unmatched_sku),
        "inventory_missing_sku_rows": len(inventory_unmatched_sku),
    }

    return {
        "integrated": integrated,
        "sales_only": sales_only,
        "inventory_only": inventory_only,
        "sales_unmatched_sku": sales_unmatched_sku,
        "inventory_unmatched_sku": inventory_unmatched_sku,
        "report": report,
    }
