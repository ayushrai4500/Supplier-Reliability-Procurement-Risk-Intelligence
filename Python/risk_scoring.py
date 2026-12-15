"""Weighted supplier risk scoring and summary report generation module."""

from pathlib import Path
import sys
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "Data" / "Processed"
REPORT_DIR = BASE_DIR / "Reports"


def classify_risk(score: float) -> str:
    """Assign rule-based procurement risk category from weighted risk score."""
    if pd.isna(score):
        return "No Completed Deliveries"
    if score >= 70:
        return "High Risk"
    if score >= 45:
        return "Medium Risk"
    return "Low Risk"


def assign_action_priority(category: str) -> str:
    """Map risk category to recommended procurement action."""
    mapping = {
        "High Risk": "Immediate Corrective Action",
        "Medium Risk": "Close Monitoring",
        "Low Risk": "Maintain Partnership",
        "No Completed Deliveries": "Verify Delivery Records",
    }
    return mapping.get(category, "Review Required")


def calculate_supplier_risk(performance: pd.DataFrame) -> pd.DataFrame:
    """Compute weighted supplier risk score and component scores.

    Formula:
      Risk Score = 0.40 * (100 - OTIF%)
                 + 0.25 * (100 - On-Time%)
                 + 0.25 * (100 - In-Full%)
                 + 0.10 * (MIN(MAX(Avg Delay, 0), 15) / 15 * 100)
    """
    df = performance.copy()

    df["otif_failure_risk"] = (100.0 - df["otif_rate_pct"]).round(2)
    df["late_delivery_risk"] = (100.0 - df["on_time_rate_pct"]).round(2)
    df["incomplete_delivery_risk"] = (100.0 - df["in_full_rate_pct"]).round(2)

    delay_risk_unrounded = (
        df["average_delay_days"].clip(lower=0, upper=15) / 15.0 * 100.0
    )

    df["risk_score"] = (
        df["otif_failure_risk"] * 0.40
        + df["late_delivery_risk"] * 0.25
        + df["incomplete_delivery_risk"] * 0.25
        + delay_risk_unrounded * 0.10
    ).round(2)

    df["delay_risk"] = delay_risk_unrounded.round(2)
    df["risk_category"] = df["risk_score"].apply(classify_risk)
    df["action_priority"] = df["risk_category"].apply(assign_action_priority)

    df = df.sort_values(
        by=["risk_score", "otif_rate_pct", "supplier_id"],
        ascending=[False, True, True],
        na_position="last",
    ).reset_index(drop=True)
    df["risk_rank"] = range(1, len(df) + 1)

    return df


def build_group_summary(
    risk_df: pd.DataFrame,
    group_col: str,
) -> pd.DataFrame:
    """Aggregate supplier performance and risk score by a grouping attribute."""
    summary = (
        risk_df.groupby(group_col, as_index=False)
        .agg(
            supplier_count=("supplier_id", "count"),
            high_risk_suppliers=("risk_category", lambda s: int((s == "High Risk").sum())),
            medium_risk_suppliers=("risk_category", lambda s: int((s == "Medium Risk").sum())),
            low_risk_suppliers=("risk_category", lambda s: int((s == "Low Risk").sum())),
            total_orders=("total_orders", "sum"),
            delivered_orders=("delivered_orders", "sum"),
            avg_on_time_rate_pct=("on_time_rate_pct", "mean"),
            avg_in_full_rate_pct=("in_full_rate_pct", "mean"),
            avg_otif_rate_pct=("otif_rate_pct", "mean"),
            avg_delay_days=("average_delay_days", "mean"),
            avg_risk_score=("risk_score", "mean"),
            max_risk_score=("risk_score", "max"),
        )
    )
    round_cols = [
        "avg_on_time_rate_pct",
        "avg_in_full_rate_pct",
        "avg_otif_rate_pct",
        "avg_delay_days",
        "avg_risk_score",
        "max_risk_score",
    ]
    summary[round_cols] = summary[round_cols].round(2)
    return summary.sort_values("avg_risk_score", ascending=False).reset_index(drop=True)


def run_risk_scoring(report_dir: Path = REPORT_DIR) -> pd.DataFrame:
    """Load supplier performance CSV, compute risk scores, and export reports."""
    report_dir.mkdir(parents=True, exist_ok=True)
    perf_path = report_dir / "supplier_performance.csv"
    if not perf_path.exists():
        raise FileNotFoundError(
            f"Missing performance report: {perf_path}. Run supplier_analysis.py first."
        )

    performance = pd.read_csv(perf_path)
    risk_df = calculate_supplier_risk(performance)

    risk_out = report_dir / "supplier_risk_report.csv"
    region_out = report_dir / "regional_risk_summary.csv"
    category_out = report_dir / "category_risk_summary.csv"

    risk_df.to_csv(risk_out, index=False)
    build_group_summary(risk_df, "region").to_csv(region_out, index=False)
    build_group_summary(risk_df, "category_specialty").to_csv(category_out, index=False)

    print("========== SUPPLIER RISK INTELLIGENCE REPORT ==========")
    print(
        risk_df[
            [
                "risk_rank",
                "supplier_id",
                "region",
                "contract_tier",
                "risk_score",
                "risk_category",
            ]
        ].to_string(index=False)
    )
    print(f"\nRisk report saved at: {risk_out}")
    print(f"Regional summary saved at: {region_out}")
    print(f"Category summary saved at: {category_out}")
    return risk_df


if __name__ == "__main__":
    try:
        run_risk_scoring()
    except Exception as exc:
        print(f"Risk scoring error: {exc}", file=sys.stderr)
        sys.exit(1)
