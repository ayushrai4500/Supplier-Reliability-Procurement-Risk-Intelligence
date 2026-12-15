# Data Dictionary

All datasets in this project represent **simulated 2025 procurement data** (`20` suppliers and `1,200` purchase orders).

---

## 1. Raw & Cleaned Supplier Master (`suppliers.csv` / `suppliers_cleaned.csv`)

Grain: **1 row per supplier** (20 rows, `SUP001`–`SUP020`).

| Column Name | Oracle Type | Description | Example / Allowed Values |
|---|---|---|---|
| `supplier_id` | `VARCHAR2(10)` PK | Unique supplier identifier | `SUP001` – `SUP020` |
| `supplier_name` | `VARCHAR2(100)` | Display name of supplier | `Supplier 01` – `Supplier 20` |
| `region` | `VARCHAR2(30)` | Geographic operating region | `North`, `South`, `East`, `West`, `Central` |
| `category_specialty` | `VARCHAR2(50)` | Primary procurement category | `Electronics`, `Packaging`, `Raw Materials`, `Components`, `MRO` |
| `contract_tier` | `VARCHAR2(30)` | Commercial partnership tier | `Strategic`, `Preferred`, `Standard` |

---

## 2. Raw & Cleaned Purchase Orders (`purchase_orders.csv` / `purchase_orders_cleaned.csv`)

Grain: **1 row per purchase order** (1,200 rows, `PO00001`–`PO01200`).

| Column Name | Oracle Type / Derived | Description | Notes / Missing Data |
|---|---|---|---|
| `po_id` | `VARCHAR2(10)` PK | Unique purchase order ID | `PO00001` – `PO01200` (0 duplicates) |
| `supplier_id` | `VARCHAR2(10)` FK | References `suppliers(supplier_id)` | 0 orphan/invalid IDs |
| `order_date` | `DATE` | Date PO was issued | Range: `2025-01-01` to `2025-12-31` |
| `expected_delivery_date` | `DATE` | Promised delivery date (`order_date` + 5–30 days) | 0 missing |
| `actual_delivery_date` | `DATE` | Actual delivery date (nullable) | **23 missing values** (excluded from delivered-order KPI denominators) |
| `quantity_ordered` | `NUMBER(10)` | Units ordered (`> 0`) | Range: 30–1,200 |
| `quantity_received` | `NUMBER(10)` | Units received (`>= 0`) | 0 missing; 24 orders have `0` received |
| `unit_cost` | `NUMBER(10,2)` | Cost per unit (`>= 0`) | Range: 4.00–250.00 |
| `order_status` | `VARCHAR2(30)` | Order lifecycle label | `Open`, `Closed`, `Partially Received` |
| `item_category` | `VARCHAR2(50)` | PO item category | `Electronics`, `Packaging`, `Raw Materials`, `Components`, `MRO` |
| `delay_days` | Derived (Cleaned CSV) | `actual_delivery_date - expected_delivery_date` in days | Positive = late, Negative = early, Blank = missing `actual_delivery_date` |
| `quantity_shortfall` | Derived (Cleaned CSV) | `MAX(quantity_ordered - quantity_received, 0)` | Units short of ordered quantity |
| `order_value` | Derived (Cleaned CSV) | `ROUND(quantity_ordered * unit_cost, 2)` | Total PO monetary value |
| `is_delivered` | Derived (Cleaned CSV) | Boolean flag (`True` if `actual_delivery_date` present) | `1,177` True, `23` False |

---

## 3. Analytical Reports (`Reports/*.csv`)

### `Reports/supplier_performance.csv` (20 rows)
Includes supplier attributes (`supplier_id`, `supplier_name`, `region`, `category_specialty`, `contract_tier`) plus:
- `total_orders`: Total POs assigned to the supplier (sum = 1,200).
- `delivered_orders`: POs with non-null `actual_delivery_date` (sum = 1,177).
- `missing_delivery_orders`: `total_orders - delivered_orders` (sum = 23).
- `on_time_orders`, `in_full_orders`, `otif_orders`: Counts among delivered orders.
- `on_time_rate_pct`, `in_full_rate_pct`, `otif_rate_pct`: Percentages over `delivered_orders` (rounded to 2 decimals).
- `average_delay_days`: Mean `delay_days` over `delivered_orders` (rounded to 2 decimals).
- `total_ordered_qty`, `total_received_qty`, `total_shortfall_qty`, `total_order_value`: Volume and spend totals across all POs.

### `Reports/supplier_risk_report.csv` (20 rows)
Extends `supplier_performance.csv` with:
- `otif_failure_risk`: `100 - otif_rate_pct` (40% weight)
- `late_delivery_risk`: `100 - on_time_rate_pct` (25% weight)
- `incomplete_delivery_risk`: `100 - in_full_rate_pct` (25% weight)
- `delay_risk`: `MIN(MAX(average_delay_days, 0), 15) / 15 * 100` (10% weight)
- `risk_score`: Weighted composite score (`0` to `100`, rounded to 2 decimals)
- `risk_category`: `Low Risk` (`< 45`), `Medium Risk` (`45` to `< 70`), `High Risk` (`>= 70`)
- `action_priority`: `Immediate Corrective Action`, `Close Monitoring`, or `Maintain Partnership`
- `risk_rank`: Integer rank `1` (highest risk) to `20` (lowest risk)

### `Reports/regional_risk_summary.csv` & `Reports/category_risk_summary.csv` (5 rows each)
Aggregated counts (`supplier_count`, `high_risk_suppliers`, `medium_risk_suppliers`, `low_risk_suppliers`, `total_orders`, `delivered_orders`) and unweighted supplier averages (`avg_on_time_rate_pct`, `avg_in_full_rate_pct`, `avg_otif_rate_pct`, `avg_delay_days`, `avg_risk_score`, `max_risk_score`).
