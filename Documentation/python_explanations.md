# Python Pipeline Explanations

All Python scripts reside in `Python/` and run cleanly on **Python 3.14.4** with **Pandas 3.0.5** and **NumPy** (no heavy external dependencies).

---

## 1. Execution Order Overview

```text
python Python/run_pipeline.py
   │
   ├── 1. validate_data.py    ──► Checks Data/Raw/*.csv (raises error if critical issues)
   ├── 2. clean_data.py       ──► Writes Data/Processed/suppliers_cleaned.csv & purchase_orders_cleaned.csv
   ├── 3. supplier_analysis.py──► Writes Reports/supplier_performance.csv
   └── 4. risk_scoring.py     ──► Writes Reports/supplier_risk_report.csv, regional_risk_summary.csv, category_risk_summary.csv
```

> **Raw Data Protection:** `Python/generate_purchase_orders.py` is intentionally excluded from `run_pipeline.py` so refreshing analytics never overwrites `Data/Raw/purchase_orders.csv`.

---

## 2. Script-by-Script Breakdown

### `Python/generate_purchase_orders.py`
- **Purpose:** Generates 1,200 deterministic synthetic purchase orders (`PO00001`–`PO01200`) across 2025 using `random.seed(42)`.
- **Key Functions:**
  - `generate_orders(suppliers, num_orders=1200, seed=42)`: Simulates order dates, 5–30 day lead times, `-3` to `+15` day delays, ~25% partial deliveries, ~2.5% zero-receipt cases, and ~3% missing `actual_delivery_date` values.
  - `main()`: Reads `Data/Raw/suppliers.csv` and writes `Data/Raw/purchase_orders.csv`.

### `Python/validate_data.py`
- **Purpose:** Acts as the quality gate before any transformation runs.
- **Key Functions:**
  - `load_raw_data(raw_dir)`: Verifies both raw CSV files exist and loads them.
  - `validate_datasets(suppliers, orders)`: Checks dataset size, missing counts per column, duplicate `supplier_id` / `po_id`, orphan `supplier_id` references, negative/zero quantities or costs, and date order violations (`expected_delivery_date < order_date` or `actual_delivery_date < order_date`).
  - `run_validation(raw_dir)`: Prints the validation report and raises a `ValueError` if any critical check fails.

### `Python/clean_data.py`
- **Purpose:** Standardizes schemas and engineers row-level delivery metrics.
- **Key Functions:**
  - `clean_suppliers(suppliers)`: Normalizes column names, strips whitespace on text columns, deduplicates on `supplier_id`, and sorts by `supplier_id`.
  - `clean_purchase_orders(orders)`: Parses `order_date`, `expected_delivery_date`, and `actual_delivery_date` as datetimes; converts numeric fields; computes `delay_days`, `quantity_shortfall`, `order_value`, and `is_delivered`.
  - `run_cleaning(...)`: Saves `suppliers_cleaned.csv` and `purchase_orders_cleaned.csv` to `Data/Processed/`.

### `Python/supplier_analysis.py`
- **Purpose:** Computes supplier-level delivery performance KPIs with standardized denominators.
- **Key Functions:**
  - `_safe_pct(numerator, denominator)`: Uses `np.where(denominator > 0, (numerator / denominator) * 100.0, np.nan)` to avoid division-by-zero errors.
  - `compute_supplier_performance(suppliers, orders)`:
    1. Aggregates `total_orders`, `total_ordered_qty`, `total_received_qty`, `total_shortfall_qty`, and `total_order_value` across **all 1,200 POs**.
    2. Filters to delivered orders (`actual_delivery_date.notna()`) to compute `delivered_orders`, `on_time_rate_pct`, `in_full_rate_pct`, `otif_rate_pct`, and `average_delay_days`.
    3. Left-merges from `suppliers` so every supplier is retained even if `total_orders == 0`.
  - `run_supplier_analysis(...)`: Exports `Reports/supplier_performance.csv`.

### `Python/risk_scoring.py`
- **Purpose:** Applies the weighted risk model and generates summary tables.
- **Key Functions:**
  - `classify_risk(score)`: Maps `< 45` $\rightarrow$ `Low Risk`, `45–69.99` $\rightarrow$ `Medium Risk`, `>= 70` $\rightarrow$ `High Risk`, and `NaN` $\rightarrow$ `No Completed Deliveries`.
  - `assign_action_priority(category)`: Maps risk tier to procurement action (`Immediate Corrective Action`, `Close Monitoring`, `Maintain Partnership`, `Verify Delivery Records`).
  - `calculate_supplier_risk(performance)`: Computes the 4 risk components (`otif_failure_risk`, `late_delivery_risk`, `incomplete_delivery_risk`, `delay_risk`), weighted `risk_score`, and `risk_rank`.
  - `build_group_summary(risk_df, group_col)`: Aggregates metrics cleanly for `region` and `category_specialty`.
  - `run_risk_scoring(...)`: Writes `supplier_risk_report.csv`, `regional_risk_summary.csv`, and `category_risk_summary.csv`.

### `Python/run_pipeline.py`
- **Purpose:** Single command (`python Python/run_pipeline.py`) that executes validation, cleaning, performance analysis, and risk scoring in sequence with clean terminal summaries and exit code `1` on failure.
