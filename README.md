# Supplier Reliability & Procurement Risk Intelligence System

> **Data Disclaimer:** All datasets, supplier names (`SUP001`–`SUP020`), and purchase orders (`PO00001`–`PO01200`) in this project are **100% synthetic (simulated 2025 procurement records)** created for analytics learning and portfolio demonstration. They do not represent actual HCL supplier records.

---

## Business Problem

Procurement teams often struggle to identify unreliable suppliers before late deliveries or incomplete shipments disrupt operations. Relying on gut instinct or isolated order counts hides systemic issues such as chronic On-Time In-Full (OTIF) failures, regional bottlenecks, and high-value contract underperformance.

This end-to-end **Data Analytics & Risk Intelligence** project combines **Python**, **Oracle SQL (FreeSQL)**, and **Power BI** to evaluate supplier reliability across 1,200 purchase orders, compute standardized weighted risk scores, and prioritize corrective supplier interventions.

---

## Project Objectives & Business Questions Answered

1. **Which suppliers are most reliable?** (`SUP002` leads with `25.53%` OTIF and lowest risk score `55.81`)
2. **Which suppliers frequently deliver late?** (`SUP011` at `10.77%` On-Time and `SUP003` at `12.70%` On-Time; `SUP018` averages `7.71` delay days)
3. **Which suppliers fail to deliver complete quantities?** (`SUP008` at `60.87%` In-Full, `SUP003` at `63.49%` In-Full, `SUP015` at `65.08%` In-Full)
4. **Which suppliers have the lowest OTIF performance?** (`SUP011` at `7.69%`, `SUP004` at `9.09%`, `SUP003` at `9.52%`)
5. **Which suppliers have the highest procurement risk?** (`SUP003` at `71.76` and `SUP011` at `70.30` — both **High Risk**)
6. **Which regions have higher supplier risk?** (**East** highest at `67.36` avg risk, followed by **North** at `65.74`; **South** lowest at `61.90`)
7. **Which categories need improvement?** (**Components** specialty averages `68.92` risk; **MRO** PO item category averages `68.26` risk and `11.30%` OTIF)
8. **Which suppliers require immediate corrective action?** (`SUP003` and `SUP011` at High Risk $\ge 70$, plus watchlist suppliers `SUP015` = `69.34` and `SUP008` = `68.44`)

---

## Tech Stack

- **Python 3.14.4 & Pandas 3.0.5:** Data validation, cleaning, feature engineering, OTIF analytics, and weighted risk scoring
- **Oracle SQL (Oracle FreeSQL):** Relational schema with integrity constraints, CTE-based KPI analysis, regional/category/tier aggregations, and executive reporting
- **Power BI Desktop:** 2-table Star Schema, DAX measures with safe `DIVIDE` denominators, corporate JSON theme, and 4-page interactive dashboard

---

## Repository Structure

```text
Supplier_Reliability_Procurement_Risk_Intelligence/
├── Data/
│   ├── Raw/
│   │   ├── suppliers.csv                   # 20 synthetic suppliers (SUP001–SUP020)
│   │   └── purchase_orders.csv             # 1,200 simulated 2025 purchase orders
│   └── Processed/
│       ├── suppliers_cleaned.csv           # Standardized supplier master table
│       └── purchase_orders_cleaned.csv     # Cleaned POs + delay_days, quantity_shortfall, order_value
├── Python/
│   ├── generate_purchase_orders.py         # Deterministic synthetic PO generator (seed=42)
│   ├── validate_data.py                    # Integrity, missing-value, duplicate & date checks
│   ├── clean_data.py                       # Standardization and derived column creation
│   ├── supplier_analysis.py                # Standardized delivered-order KPI calculations
│   ├── risk_scoring.py                     # Weighted risk scoring & summary CSV exports
│   ├── build_interactive_dashboard.py      # Generates standalone 4-page interactive HTML dashboard
│   ├── test_pipeline.py                    # Automated unittest QA & SQL parity suite
│   └── run_pipeline.py                     # Master pipeline orchestrator (preserves Raw data)
├── SQL/
│   ├── 01_create_tables.sql                # Oracle DDL for suppliers & purchase_orders
│   ├── 01b_insert_suppliers.sql            # Oracle INSERT ALL for 20 suppliers
│   ├── 02_import_purchase_orders.py        # Generates batched Oracle INSERT ALL script
│   ├── 03_purchase_orders_inserts.sql      # 1,200 PO insert statements (12 batches of 100)
│   ├── 04_supplier_performance_analysis.sql# Verification & standardized performance queries
│   ├── 05_supplier_risk_scoring.sql        # Weighted risk scoring, ranking & risk categories
│   ├── 06_regional_and_category_risk.sql   # Region, specialty, item category & tier analysis
│   └── 07_high_risk_and_executive_summary.sql # Action list, Top/Bottom 5 & executive KPIs
├── PowerBI/
│   ├── Procurement_Risk_Theme.json         # Corporate Power BI theme
│   ├── DAX_Measures.dax                    # Complete DAX measure library
│   ├── Power_Query_Setup.m                 # Parameterized M scripts for CSV ingestion
│   ├── Dashboard_Specification.md          # 4-page visual & slicer blueprint
│   ├── interactive_dashboard.html          # Standalone 4-page interactive web dashboard
│   └── README_PowerBI.md                   # Step-by-step build guide
├── Reports/
│   ├── supplier_performance.csv            # Supplier-level KPIs (20 rows)
│   ├── supplier_risk_report.csv            # Ranked risk scores & categories (20 rows)
│   ├── regional_risk_summary.csv           # Aggregated risk metrics by region (5 rows)
│   └── category_risk_summary.csv           # Aggregated risk metrics by specialty (5 rows)
├── Documentation/
│   ├── project_overview.md
│   ├── data_dictionary.md
│   ├── methodology.md
│   ├── python_explanations.md
│   ├── sql_explanations.md
│   ├── powerbi_dashboard_guide.md
│   └── project_report.md
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How to Reproduce This Project

### 1. Set Up Python Environment
```powershell
pip install -r requirements.txt
```

### 2. Run the Master Python Pipeline & Automated Tests
This validates raw datasets, refreshes cleaned CSVs, regenerates all reports, and updates the interactive dashboard without overwriting `Data/Raw/`:
```powershell
python Python/run_pipeline.py
python Python/test_pipeline.py
```

### 3. Execute Oracle SQL Analysis (Oracle FreeSQL)
1. Run `SQL/01_create_tables.sql` to create `suppliers` and `purchase_orders`.
2. Run `SQL/01b_insert_suppliers.sql` to insert the 20 suppliers.
3. Run `SQL/03_purchase_orders_inserts.sql` to load all 1,200 purchase orders.
4. Execute `SQL/04_supplier_performance_analysis.sql`, `SQL/05_supplier_risk_scoring.sql`, `SQL/06_regional_and_category_risk.sql`, and `SQL/07_high_risk_and_executive_summary.sql`.

### 4. Open the Interactive Dashboard (No Setup Required)
Open the standalone 4-page dashboard directly in any modern browser (Chrome or Microsoft Edge):
- **File Explorer:** Double-click `PowerBI/interactive_dashboard.html`
- **PowerShell:**
  ```powershell
  Start-Process "PowerBI\interactive_dashboard.html"
  ```
The dashboard includes all 4 pages (`Executive Overview`, `Supplier Performance`, `Procurement Risk Intelligence`, `Supplier Drilldown`), 5 interactive filters, and order-level drilldown across all 1,200 POs.

*(Optional — Power BI Desktop `.pbix` build: Follow `PowerBI/README_PowerBI.md` to import `Reports/supplier_risk_report.csv`, `Data/Processed/purchase_orders_cleaned.csv`, `PowerBI/Procurement_Risk_Theme.json`, and `PowerBI/DAX_Measures.dax`.)*

---

## Key Verified Results Snapshot

| Metric | Verified Value |
|---|---|
| Total Suppliers | `20` |
| Total Purchase Orders | `1,200` (`1,177` delivered, `23` missing `actual_delivery_date`) |
| Portfolio On-Time Delivery Rate | `19.97%` (Supplier Mean: `20.29%`) |
| Portfolio In-Full Delivery Rate | `74.00%` (Supplier Mean: `73.91%`) |
| Portfolio OTIF Rate | `14.19%` (Supplier Mean: `14.38%`) |
| Portfolio Average Delay | `6.34` days |
| Average Supplier Risk Score | `64.91` (`0` Low Risk, `18` Medium Risk, `2` High Risk) |
| Total Procurement Spend | `89,444,105.72` |
| Total Quantity Shortfall | `61,541` units |

---

## Documentation Index

- [Project Overview](Documentation/project_overview.md)
- [Data Dictionary](Documentation/data_dictionary.md)
- [Methodology & Risk Scoring](Documentation/methodology.md)
- [Python Pipeline Explanations](Documentation/python_explanations.md)
- [Oracle SQL Explanations](Documentation/sql_explanations.md)
- [Power BI Dashboard Guide](Documentation/powerbi_dashboard_guide.md)
- [Final HCL Project Report](Documentation/project_report.md)
