"""Supplier delivery performance and OTIF analysis module."""

from pathlib import Path
import sys
import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "Data" / "Processed"
REPORT_DIR = BASE_DIR / "Reports"


def _safe_pct(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """Compute percentage safely, returning NaN where denominator is zero."""
    return np.where(denominator > 0, (numerator / denominator) * 100.0, np.nan)


def compute_supplier_performance(
    suppliers: pd.DataFrame,
    orders: pd.DataFrame,
) -> pd.DataFrame:
    """Compute standardized supplier performance metrics.

    Methodology note:
    - total_orders counts every purchase order assigned to a supplier.
    - Delivery performance rates (On-Time, In-Full, OTIF, Average Delay)
      exclude orders with missing actual_delivery_date from the delivered-order
      denominator so Python and Oracle SQL stay 100% consistent.
    """
    orders = orders.copy()
    orders["expected_delivery_date"] = pd.to_datetime(orders["expected_delivery_date"])
    orders["actual_delivery_date"] = pd.to_datetime(orders["actual_delivery_date"])

    orders["delay_days"] = (
        orders["actual_delivery_date"] - orders["expected_delivery_date"]
    ).dt.days
    orders["quantity_shortfall"] = (
        orders["quantity_ordered"] - orders["quantity_received"]
    ).clip(lower=0)
    orders["order_value"] = orders["quantity_ordered"] * orders["unit_cost"]

    # Order-level totals across all POs (delivered + missing delivery dates)
    all_agg = orders.groupby("supplier_id", as_index=False).agg(
        total_orders=("po_id", "count"),
        total_ordered_qty=("quantity_ordered", "sum"),
        total_received_qty=("quantity_received", "sum"),
        total_shortfall_qty=("quantity_shortfall", "sum"),
        total_order_value=("order_value", "sum"),
    )

    # Delivered-order metrics exclude records with missing actual_delivery_date
    delivered = orders[orders["actual_delivery_date"].notna()].copy()
    delivered["is_on_time"] = (
        delivered["actual_delivery_date"] <= delivered["expected_delivery_date"]
    )
    delivered["has_qty"] = delivered["quantity_received"].notna()
    delivered["is_in_full"] = (
        delivered["has_qty"]
        & (delivered["quantity_received"] >= delivered["quantity_ordered"])
    )
    delivered["is_otif"] = delivered["is_on_time"] & delivered["is_in_full"]

    del_agg = delivered.groupby("supplier_id", as_index=False).agg(
        delivered_orders=("po_id", "count"),
        qty_eval_orders=("has_qty", "sum"),
        on_time_orders=("is_on_time", "sum"),
        in_full_orders=("is_in_full", "sum"),
        otif_orders=("is_otif", "sum"),
        average_delay_days=("delay_days", "mean"),
    )

    # Left join from supplier master to preserve suppliers even if they have 0 orders
    perf = (
        suppliers[
            [
                "supplier_id",
                "supplier_name",
                "region",
                "category_specialty",
                "contract_tier",
            ]
        ]
        .merge(all_agg, on="supplier_id", how="left")
        .merge(del_agg, on="supplier_id", how="left")
    )

    int_cols = [
        "total_orders",
        "delivered_orders",
        "on_time_orders",
        "in_full_orders",
        "otif_orders",
        "total_ordered_qty",
        "total_received_qty",
        "total_shortfall_qty",
        "qty_eval_orders",
    ]
    for col in int_cols:
        perf[col] = perf[col].fillna(0).astype(int)

    perf["missing_delivery_orders"] = perf["total_orders"] - perf["delivered_orders"]
    perf["total_order_value"] = perf["total_order_value"].fillna(0.0).round(2)

    perf["on_time_rate_pct"] = _safe_pct(
        perf["on_time_orders"], perf["delivered_orders"]
    )
    perf["in_full_rate_pct"] = _safe_pct(
        perf["in_full_orders"], perf["qty_eval_orders"]
    )
    perf["otif_rate_pct"] = _safe_pct(
        perf["otif_orders"], perf["qty_eval_orders"]
    )

    round_cols = [
        "on_time_rate_pct",
        "in_full_rate_pct",
        "otif_rate_pct",
        "average_delay_days",
    ]
    perf[round_cols] = perf[round_cols].round(2)

    ordered_columns = [
        "supplier_id",
        "supplier_name",
        "region",
        "category_specialty",
        "contract_tier",
        "total_orders",
        "delivered_orders",
        "missing_delivery_orders",
        "on_time_orders",
        "in_full_orders",
        "otif_orders",
        "on_time_rate_pct",
        "in_full_rate_pct",
        "otif_rate_pct",
        "average_delay_days",
        "total_ordered_qty",
        "total_received_qty",
        "total_shortfall_qty",
        "total_order_value",
    ]
    return perf[ordered_columns].sort_values("supplier_id").reset_index(drop=True)


def run_supplier_analysis(
    processed_dir: Path = PROCESSED_DIR,
    report_dir: Path = REPORT_DIR,
) -> pd.DataFrame:
    """Load cleaned data, calculate supplier metrics, and save performance CSV."""
    report_dir.mkdir(parents=True, exist_ok=True)

    suppliers = pd.read_csv(processed_dir / "suppliers_cleaned.csv")
    orders = pd.read_csv(processed_dir / "purchase_orders_cleaned.csv")

    performance = compute_supplier_performance(suppliers, orders)
    output_file = report_dir / "supplier_performance.csv"
    performance.to_csv(output_file, index=False)

    print("========== SUPPLIER PERFORMANCE ANALYSIS ==========")
    print(
        performance[
            [
                "supplier_id",
                "region",
                "total_orders",
                "delivered_orders",
                "on_time_rate_pct",
                "in_full_rate_pct",
                "otif_rate_pct",
                "average_delay_days",
            ]
        ].to_string(index=False)
    )
    print(f"\nReport saved at: {output_file}")
    return performance


if __name__ == "__main__":
    try:
        run_supplier_analysis()
    except Exception as exc:
        print(f"Supplier analysis error: {exc}", file=sys.stderr)
        sys.exit(1)
