"""Data cleaning and feature engineering module for procurement datasets."""

from pathlib import Path
import sys
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "Data" / "Raw"
PROCESSED_DIR = BASE_DIR / "Data" / "Processed"


def _clean_text_columns(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Strip leading and trailing whitespace from string columns."""
    df = df.copy()
    for col in columns:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()
    return df


def clean_suppliers(suppliers: pd.DataFrame) -> pd.DataFrame:
    """Standardize and deduplicate supplier master records."""
    df = suppliers.copy()
    df.columns = df.columns.str.strip().str.lower()
    df = _clean_text_columns(
        df,
        [
            "supplier_id",
            "supplier_name",
            "region",
            "category_specialty",
            "contract_tier",
        ],
    )
    df = df.drop_duplicates(subset="supplier_id").sort_values("supplier_id")
    return df.reset_index(drop=True)


def clean_purchase_orders(orders: pd.DataFrame) -> pd.DataFrame:
    """Standardize types, deduplicate POs, and compute delivery/shortfall metrics."""
    df = orders.copy()
    df.columns = df.columns.str.strip().str.lower()
    df = _clean_text_columns(
        df,
        ["po_id", "supplier_id", "order_status", "item_category"],
    )
    df = df.drop_duplicates(subset="po_id").sort_values("po_id")

    for col in ["order_date", "expected_delivery_date", "actual_delivery_date"]:
        df[col] = pd.to_datetime(df[col], errors="coerce")

    for col in ["quantity_ordered", "quantity_received", "unit_cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Positive delay_days = late delivery; negative = early delivery; NaN = undelivered/missing date
    df["delay_days"] = (
        df["actual_delivery_date"] - df["expected_delivery_date"]
    ).dt.days

    df["quantity_shortfall"] = (
        df["quantity_ordered"] - df["quantity_received"]
    ).clip(lower=0)

    df["order_value"] = (df["quantity_ordered"] * df["unit_cost"]).round(2)
    df["is_delivered"] = df["actual_delivery_date"].notna()

    return df.reset_index(drop=True)


def run_cleaning(
    raw_dir: Path = RAW_DIR,
    processed_dir: Path = PROCESSED_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw CSVs, clean both tables, and write processed CSV outputs."""
    processed_dir.mkdir(parents=True, exist_ok=True)

    suppliers_raw = pd.read_csv(raw_dir / "suppliers.csv")
    orders_raw = pd.read_csv(raw_dir / "purchase_orders.csv")

    suppliers_clean = clean_suppliers(suppliers_raw)
    orders_clean = clean_purchase_orders(orders_raw)

    suppliers_out = processed_dir / "suppliers_cleaned.csv"
    orders_out = processed_dir / "purchase_orders_cleaned.csv"

    suppliers_clean.to_csv(suppliers_out, index=False)
    orders_clean.to_csv(orders_out, index=False, date_format="%Y-%m-%d")

    print("========== DATA CLEANING ==========")
    print(f"Clean suppliers: {len(suppliers_clean)}")
    print(f"Clean purchase orders: {len(orders_clean)}")
    print(
        "Missing actual delivery dates: "
        f"{int(orders_clean['actual_delivery_date'].isna().sum())}"
    )
    print(f"Saved: {suppliers_out}")
    print(f"Saved: {orders_out}")
    return suppliers_clean, orders_clean


if __name__ == "__main__":
    try:
        run_cleaning()
    except Exception as exc:
        print(f"Cleaning error: {exc}", file=sys.stderr)
        sys.exit(1)
