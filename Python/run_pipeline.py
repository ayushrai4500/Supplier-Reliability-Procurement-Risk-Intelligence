"""Master pipeline runner for Supplier Reliability & Procurement Risk Intelligence."""

import sys
from pathlib import Path

from validate_data import run_validation
from clean_data import run_cleaning
from supplier_analysis import run_supplier_analysis
from risk_scoring import run_risk_scoring
from build_interactive_dashboard import build_interactive_dashboard


BASE_DIR = Path(__file__).resolve().parent.parent


def run_pipeline() -> None:
    """Execute validation, cleaning, performance analysis, risk scoring, and dashboard build.

    Note: Raw data generation is intentionally excluded so existing raw
    datasets in Data/Raw/ are preserved across report refreshes.
    """
    print("Starting Supplier Reliability & Procurement Risk Intelligence Pipeline...\n")

    validation_summary = run_validation(BASE_DIR / "Data" / "Raw")
    print()
    run_cleaning(BASE_DIR / "Data" / "Raw", BASE_DIR / "Data" / "Processed")
    print()
    run_supplier_analysis(BASE_DIR / "Data" / "Processed", BASE_DIR / "Reports")
    print()
    risk_df = run_risk_scoring(BASE_DIR / "Reports")
    print()
    dashboard_path = build_interactive_dashboard(
        BASE_DIR / "Data" / "Processed",
        BASE_DIR / "Reports",
        BASE_DIR / "PowerBI",
    )

    high_risk_count = int((risk_df["risk_category"] == "High Risk").sum())
    medium_risk_count = int((risk_df["risk_category"] == "Medium Risk").sum())
    low_risk_count = int((risk_df["risk_category"] == "Low Risk").sum())

    print("\n========== PIPELINE SUMMARY ==========")
    print(f"Suppliers validated & analyzed: {validation_summary['total_suppliers']}")
    print(f"Purchase orders processed:      {validation_summary['total_orders']}")
    print(
        f"Risk distribution:              High={high_risk_count}, "
        f"Medium={medium_risk_count}, Low={low_risk_count}"
    )
    print(f"Interactive dashboard:          {dashboard_path}")
    print("Pipeline completed successfully!")


if __name__ == "__main__":
    try:
        run_pipeline()
    except Exception as exc:
        print(f"Pipeline execution failed: {exc}", file=sys.stderr)
        sys.exit(1)
