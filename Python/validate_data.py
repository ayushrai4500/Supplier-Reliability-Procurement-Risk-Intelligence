"""Data validation module for raw supplier and purchase order datasets."""

from pathlib import Path
import sys
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "Data" / "Raw"


def load_raw_data(raw_dir: Path = RAW_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load raw suppliers and purchase orders CSV files."""
    suppliers_path = raw_dir / "suppliers.csv"
    orders_path = raw_dir / "purchase_orders.csv"

    if not suppliers_path.exists():
        raise FileNotFoundError(f"Missing raw suppliers file: {suppliers_path}")
    if not orders_path.exists():
        raise FileNotFoundError(f"Missing raw purchase orders file: {orders_path}")

    suppliers = pd.read_csv(suppliers_path)
    orders = pd.read_csv(orders_path)
    return suppliers, orders


def validate_datasets(suppliers: pd.DataFrame, orders: pd.DataFrame) -> dict:
    """Run data quality, integrity, and consistency checks on raw datasets."""
    suppliers = suppliers.copy()
    orders = orders.copy()

    suppliers.columns = suppliers.columns.str.strip().str.lower()
    orders.columns = orders.columns.str.strip().str.lower()

    order_dates = pd.to_datetime(orders["order_date"], errors="coerce")
    expected_dates = pd.to_datetime(orders["expected_delivery_date"], errors="coerce")
    actual_dates = pd.to_datetime(orders["actual_delivery_date"], errors="coerce")

    dup_suppliers = int(suppliers["supplier_id"].duplicated().sum())
    dup_pos = int(orders["po_id"].duplicated().sum())
    invalid_supplier_refs = int(
        (~orders["supplier_id"].isin(suppliers["supplier_id"])).sum()
    )
    invalid_quantities = int(
        (
            (orders["quantity_ordered"] <= 0)
            | (orders["quantity_received"] < 0)
            | (orders["unit_cost"] < 0)
        ).sum()
    )
    invalid_expected_dates = int((expected_dates < order_dates).sum())
    invalid_actual_dates = int(
        ((actual_dates.notna()) & (actual_dates < order_dates)).sum()
    )

    supplier_missing = suppliers.isnull().sum().to_dict()
    order_missing = orders.isnull().sum().to_dict()

    has_critical_errors = any(
        [
            len(suppliers) == 0,
            len(orders) == 0,
            dup_suppliers > 0,
            dup_pos > 0,
            invalid_supplier_refs > 0,
            invalid_quantities > 0,
            invalid_expected_dates > 0,
            invalid_actual_dates > 0,
        ]
    )

    return {
        "total_suppliers": len(suppliers),
        "total_orders": len(orders),
        "supplier_missing": supplier_missing,
        "order_missing": order_missing,
        "duplicate_supplier_ids": dup_suppliers,
        "duplicate_po_ids": dup_pos,
        "invalid_supplier_references": invalid_supplier_refs,
        "invalid_quantity_or_cost_records": invalid_quantities,
        "invalid_expected_dates": invalid_expected_dates,
        "invalid_actual_dates": invalid_actual_dates,
        "passed": not has_critical_errors,
    }


def print_validation_report(summary: dict) -> None:
    """Print a readable validation summary to the terminal."""
    print("========== DATA VALIDATION ==========")
    print("\n1. Dataset Size")
    print(f"Total suppliers: {summary['total_suppliers']}")
    print(f"Total purchase orders: {summary['total_orders']}")

    print("\n2. Missing Values (Suppliers)")
    for col, count in summary["supplier_missing"].items():
        print(f"  {col}: {count}")

    print("\n3. Missing Values (Purchase Orders)")
    for col, count in summary["order_missing"].items():
        print(f"  {col}: {count}")

    print("\n4. Integrity & Sanity Checks")
    print(f"Duplicate Supplier IDs: {summary['duplicate_supplier_ids']}")
    print(f"Duplicate PO IDs: {summary['duplicate_po_ids']}")
    print(f"Invalid supplier references: {summary['invalid_supplier_references']}")
    print(f"Invalid quantity/cost records: {summary['invalid_quantity_or_cost_records']}")
    print(f"Expected delivery < Order date: {summary['invalid_expected_dates']}")
    print(f"Actual delivery < Order date: {summary['invalid_actual_dates']}")

    status = "PASSED" if summary["passed"] else "FAILED"
    print(f"\nValidation Status: {status}")
    print("========== VALIDATION COMPLETED ==========")


def run_validation(raw_dir: Path = RAW_DIR) -> dict:
    """Execute full validation workflow and return the summary dictionary."""
    suppliers, orders = load_raw_data(raw_dir)
    summary = validate_datasets(suppliers, orders)
    print_validation_report(summary)
    if not summary["passed"]:
        raise ValueError("Critical data validation checks failed.")
    return summary


if __name__ == "__main__":
    try:
        run_validation()
    except Exception as exc:
        print(f"Validation error: {exc}", file=sys.stderr)
        sys.exit(1)
