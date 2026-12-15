"""Automated QA test suite for Supplier Reliability & Procurement Risk Intelligence."""

import sqlite3
import unittest
from pathlib import Path
import pandas as pd

from clean_data import clean_purchase_orders, clean_suppliers
from risk_scoring import calculate_supplier_risk, classify_risk
from supplier_analysis import compute_supplier_performance
from validate_data import load_raw_data, validate_datasets


BASE_DIR = Path(__file__).resolve().parent.parent


class TestProcurementPipeline(unittest.TestCase):
    """End-to-end data integrity, calculation, and SQL parity tests."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.suppliers_raw, cls.orders_raw = load_raw_data(BASE_DIR / "Data" / "Raw")
        cls.suppliers_clean = pd.read_csv(
            BASE_DIR / "Data" / "Processed" / "suppliers_cleaned.csv"
        )
        cls.orders_clean = pd.read_csv(
            BASE_DIR / "Data" / "Processed" / "purchase_orders_cleaned.csv"
        )
        cls.perf_report = pd.read_csv(BASE_DIR / "Reports" / "supplier_performance.csv")
        cls.risk_report = pd.read_csv(BASE_DIR / "Reports" / "supplier_risk_report.csv")
        cls.region_report = pd.read_csv(
            BASE_DIR / "Reports" / "regional_risk_summary.csv"
        )
        cls.category_report = pd.read_csv(
            BASE_DIR / "Reports" / "category_risk_summary.csv"
        )

    def test_raw_validation_passes(self) -> None:
        summary = validate_datasets(self.suppliers_raw, self.orders_raw)
        self.assertTrue(summary["passed"])
        self.assertEqual(summary["total_suppliers"], 20)
        self.assertEqual(summary["total_orders"], 1200)
        self.assertEqual(summary["duplicate_supplier_ids"], 0)
        self.assertEqual(summary["duplicate_po_ids"], 0)
        self.assertEqual(summary["invalid_supplier_references"], 0)
        self.assertEqual(summary["invalid_quantity_or_cost_records"], 0)
        self.assertEqual(summary["order_missing"]["actual_delivery_date"], 23)

    def test_processed_datasets_integrity(self) -> None:
        self.assertEqual(len(self.suppliers_clean), 20)
        self.assertEqual(self.suppliers_clean["supplier_id"].nunique(), 20)
        self.assertEqual(len(self.orders_clean), 1200)
        self.assertEqual(self.orders_clean["po_id"].nunique(), 1200)
        self.assertTrue(
            self.orders_clean["supplier_id"]
            .isin(self.suppliers_clean["supplier_id"])
            .all()
        )
        self.assertEqual(int(self.orders_clean["actual_delivery_date"].isna().sum()), 23)
        self.assertEqual(int(self.orders_clean["is_delivered"].sum()), 1177)

    def test_reports_denominators_and_totals(self) -> None:
        self.assertEqual(len(self.perf_report), 20)
        self.assertEqual(len(self.risk_report), 20)
        self.assertEqual(int(self.risk_report["total_orders"].sum()), 1200)
        self.assertEqual(int(self.risk_report["delivered_orders"].sum()), 1177)
        self.assertEqual(int(self.risk_report["missing_delivery_orders"].sum()), 23)
        self.assertEqual(len(self.region_report), 5)
        self.assertEqual(len(self.category_report), 5)

    def test_risk_formula_and_categories(self) -> None:
        for _, row in self.risk_report.iterrows():
            expected_score = round(
                (100 - row["otif_rate_pct"]) * 0.40
                + (100 - row["on_time_rate_pct"]) * 0.25
                + (100 - row["in_full_rate_pct"]) * 0.25
                + (min(max(row["average_delay_days"], 0), 15) / 15 * 100) * 0.10,
                2,
            )
            self.assertEqual(row["risk_score"], expected_score)
            self.assertEqual(row["risk_category"], classify_risk(expected_score))

        # Check key benchmark suppliers from actual dataset
        scores = dict(zip(self.risk_report["supplier_id"], self.risk_report["risk_score"]))
        self.assertEqual(scores["SUP003"], 71.76)
        self.assertEqual(scores["SUP011"], 70.30)
        self.assertEqual(scores["SUP002"], 55.81)

    def test_zero_delivered_orders_edge_case(self) -> None:
        """Suppliers with zero delivered orders must not raise division-by-zero."""
        sup = clean_suppliers(
            pd.DataFrame(
                [
                    {
                        "supplier_id": "SUP999",
                        "supplier_name": "Zero Delivery Supplier",
                        "region": "North",
                        "category_specialty": "MRO",
                        "contract_tier": "Standard",
                    }
                ]
            )
        )
        po = clean_purchase_orders(
            pd.DataFrame(
                [
                    {
                        "po_id": "PO99999",
                        "supplier_id": "SUP999",
                        "order_date": "2025-05-01",
                        "expected_delivery_date": "2025-05-10",
                        "actual_delivery_date": None,
                        "quantity_ordered": 100,
                        "quantity_received": 0,
                        "unit_cost": 10.0,
                        "order_status": "Open",
                        "item_category": "MRO",
                    }
                ]
            )
        )
        perf = compute_supplier_performance(sup, po)
        risk = calculate_supplier_risk(perf)
        self.assertEqual(int(risk.loc[0, "total_orders"]), 1)
        self.assertEqual(int(risk.loc[0, "delivered_orders"]), 0)
        self.assertTrue(pd.isna(risk.loc[0, "risk_score"]))
        self.assertEqual(risk.loc[0, "risk_category"], "No Completed Deliveries")

    def test_python_and_sql_parity(self) -> None:
        """Verify SQL scoring logic matches Python supplier_risk_report.csv 100%."""
        conn = sqlite3.connect(":memory:")
        try:
            self.suppliers_clean.to_sql("suppliers", conn, index=False)
            self.orders_clean.to_sql("purchase_orders", conn, index=False)

            sql = """
            WITH order_counts AS (
                SELECT supplier_id, COUNT(po_id) AS total_orders
                FROM purchase_orders GROUP BY supplier_id
            ),
            delivered_metrics AS (
                SELECT
                    s.supplier_id,
                    COUNT(po.po_id) AS delivered_orders,
                    ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1 ELSE 0 END)
                          / NULLIF(COUNT(po.po_id), 0), 2) AS on_time_rate_pct,
                    ROUND(100.0 * SUM(CASE WHEN po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END)
                          / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS in_full_rate_pct,
                    ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date
                                            AND po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END)
                          / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS otif_rate_pct,
                    ROUND(AVG(julianday(po.actual_delivery_date) - julianday(po.expected_delivery_date)), 2) AS average_delay_days
                FROM suppliers s
                LEFT JOIN purchase_orders po
                    ON s.supplier_id = po.supplier_id
                    AND po.actual_delivery_date IS NOT NULL
                GROUP BY s.supplier_id
            )
            SELECT
                dm.supplier_id,
                COALESCE(oc.total_orders, 0) AS total_orders,
                dm.delivered_orders,
                dm.on_time_rate_pct,
                dm.in_full_rate_pct,
                dm.otif_rate_pct,
                dm.average_delay_days,
                ROUND(
                    (100.0 - dm.otif_rate_pct) * 0.40
                    + (100.0 - dm.on_time_rate_pct) * 0.25
                    + (100.0 - dm.in_full_rate_pct) * 0.25
                    + (MIN(MAX(dm.average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
                    2
                ) AS risk_score
            FROM delivered_metrics dm
            LEFT JOIN order_counts oc ON dm.supplier_id = oc.supplier_id
            """
            sql_df = pd.read_sql_query(sql, conn)
        finally:
            conn.close()

        merged = self.risk_report[
            [
                "supplier_id",
                "total_orders",
                "delivered_orders",
                "on_time_rate_pct",
                "in_full_rate_pct",
                "otif_rate_pct",
                "average_delay_days",
                "risk_score",
            ]
        ].merge(sql_df, on="supplier_id", suffixes=("_py", "_sql"))

        for col in [
            "total_orders",
            "delivered_orders",
            "on_time_rate_pct",
            "in_full_rate_pct",
            "otif_rate_pct",
            "average_delay_days",
            "risk_score",
        ]:
            self.assertTrue(
                (merged[f"{col}_py"] == merged[f"{col}_sql"]).all(),
                f"Parity mismatch in column {col}",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
