# Presentation Deck Content (12 Slides)
**Title:** Supplier Reliability & Procurement Risk Intelligence System  
**Audience:** HCL Data Analyst Training Evaluation Panel & Technical Interviewers  
**Disclaimer:** All records represent **simulated 2025 procurement data** (not actual HCL supplier records).

---

## Slide 1 — Project Introduction
- **Title:** Supplier Reliability & Procurement Risk Intelligence System
- **Domain:** Procurement & Supply Chain Data Analytics
- **Tech Stack:** Python (`3.14.4`, `pandas`), Oracle SQL (FreeSQL), Power BI Desktop (`DAX`, Power Query)
- **Objective:** Transform raw purchase order logs into actionable supplier reliability KPIs and a transparent procurement risk ranking.

## Slide 2 — Business Problem
- Late deliveries and partial shipments disrupt downstream operations and increase stockout risk.
- Isolated counts of "total orders" hide chronic OTIF (On-Time In-Full) failures.
- Without a unified risk score and standardized missing-data rules, procurement teams cannot prioritize which suppliers need immediate corrective action.

## Slide 3 — Project Objectives
1. Validate data quality and referential integrity across suppliers and purchase orders.
2. Standardize On-Time, In-Full, OTIF, and Average Delay metrics across Python, SQL, and Power BI.
3. Build a rule-based weighted Supplier Risk Score (`0–100`) and classify suppliers (`Low`, `Medium`, `High`).
4. Deliver regional, category, contract-tier, and order-level intelligence for procurement decisions.

## Slide 4 — Dataset Overview (Simulated 2025 Data)
- **Suppliers (`suppliers.csv`):** `20` synthetic suppliers (`SUP001`–`SUP020`) across `5` regions (`North`, `South`, `East`, `West`, `Central`), `5` category specialties, and `3` contract tiers (`Strategic`, `Preferred`, `Standard`).
- **Purchase Orders (`purchase_orders.csv`):** `1,200` simulated 2025 POs (`PO00001`–`PO01200`), totaling `89,444,105.72` in order value and `61,541` shortfall units.
- **Data Quality Check:** `0` duplicates, `0` invalid supplier IDs, `0` invalid quantities, `23` orders missing `actual_delivery_date` (`1,177` delivered orders).

## Slide 5 — Python Analytics Workflow
- **Orchestrator:** `Python/run_pipeline.py` runs 4 modular stages without overwriting raw files:
  1. `validate_data.py` — Schema, duplicates, FK integrity, date/quantity sanity checks.
  2. `clean_data.py` — Whitespace cleanup, type casting, `delay_days`, `quantity_shortfall`, `order_value`.
  3. `supplier_analysis.py` — Standardized KPI calculations using delivered-order denominators.
  4. `risk_scoring.py` — Weighted risk score, risk categories, and regional/category CSV exports.

## Slide 6 — Oracle SQL Analysis
- **DDL & Data Loading:** `01_create_tables.sql` (PK, FK, CHECK constraints), `01b_insert_suppliers.sql`, and `03_purchase_orders_inserts.sql` (12 batched `INSERT ALL` blocks).
- **Analytical Queries (`04`–`07`):**
  - Standardized `CTE` (`WITH`) calculations with `NULLIF(..., 0)` zero-division safety.
  - Supplier performance summary, weighted risk ranking (`ROW_NUMBER`), regional/category/tier breakdowns, high-risk action list, Top/Bottom 5 (`FETCH FIRST 5 ROWS ONLY`), and Executive Portfolio KPIs.
  - Verified **0 differences** between Python and SQL risk scores across all 20 suppliers.

## Slide 7 — Weighted Risk Scoring Methodology
- **Formula (Rule-Based, 0–100 Scale):**
  - `40%` **OTIF Failure Score** = `100 - OTIF Rate %`
  - `25%` **Late Delivery Score** = `100 - On-Time Rate %`
  - `25%` **Incomplete Delivery Score** = `100 - In-Full Rate %`
  - `10%` **Delay Score** = `MIN(MAX(Avg Delay Days, 0), 15) / 15 * 100`
- **Risk Categories:**
  - `0 to < 45`: **Low Risk** | `45 to < 70`: **Medium Risk** | `70 to 100`: **High Risk**
- **Missing Data Rule:** Orders without `actual_delivery_date` (`23` POs) are excluded from delivery performance denominators consistently across Python, SQL, and Power BI.

## Slide 8 — Power BI Dashboard Architecture
- **2-Table Star Schema:** `Dim_Supplier_Risk` (`1`) $\rightarrow$ `Fact_Purchase_Orders` (`*`) on `supplier_id`.
- **4 Interactive Pages:**
  1. **Executive Overview:** 7 KPI cards, Risk Distribution Donut, Performance Overview, Risk by Region, Top 5 Risky Suppliers.
  2. **Supplier Performance:** Supplier OTIF, On-Time, In-Full, Delay, Region, and Category comparisons.
  3. **Procurement Risk Intelligence:** Risk ranking with `70`/`45` threshold lines, component breakdown, Contract Tier risk, High-Risk Action Table.
  4. **Supplier Drilldown:** Single-supplier profile, dynamic KPIs, and order-level PO table with conditional formatting.

## Slide 9 — Key Findings (Verified Data Insights)
- **Portfolio Averages:** `19.97%` On-Time, `74.00%` In-Full, `14.19%` OTIF, `6.34` avg delay days, `64.91` avg supplier risk score.
- **High-Risk Suppliers (`>= 70`):** `SUP003` (`71.76`, East, Standard) and `SUP011` (`70.30`, North, Preferred).
- **Most Reliable Supplier:** `SUP002` (`55.81` risk score, `25.53%` OTIF, South, Preferred).
- **Regional & Category Hotspots:** **East** (`67.36` avg risk) & **North** (`65.74`); **Components** specialty (`68.92` avg risk) & **MRO** PO items (`68.26` risk, `11.30%` OTIF).
- **Contract Tier Gap:** **Strategic** tier averages `65.39` risk (`11.76%` OTIF), underperforming **Standard** (`64.60`).

## Slide 10 — Business Recommendations
1. Initiate immediate Corrective Action Plans (CAPs) for `SUP003` and `SUP011`; place `SUP015` (`69.34`) and `SUP008` (`68.44`) on executive watchlist.
2. Enforce delivery SLA penalties and quarterly business reviews for **Strategic** suppliers (`SUP004`, `SUP001`).
3. Diversify sourcing or increase safety stock for **East/North** lanes, **Components** suppliers, and **MRO** item orders.
4. Audit receiving workflows to resolve the `23` missing `actual_delivery_date` records.

## Slide 11 — Limitations
- Synthetic dataset generated with uniform random delays (`-3` to `+15` days), yielding `0` Low-Risk suppliers and ~80% late deliveries.
- `order_status` was sampled independently of delivery dates/quantities during simulation.
- Single-year (`2025`) snapshot prevents multi-year seasonal trend modeling.
- All orders carry equal weight in supplier risk scoring regardless of PO monetary value.

## Slide 12 — Future Improvements
1. Spend-weighted risk scoring (prioritizing high-dollar PO failures).
2. Multi-year monthly rolling OTIF trends and seasonality tracking.
3. Direct database-to-Python automation (`oracledb` / `SQLAlchemy`) with automated high-risk alerts.
4. Machine learning classification/regression to predict late-delivery risk at PO creation time.
