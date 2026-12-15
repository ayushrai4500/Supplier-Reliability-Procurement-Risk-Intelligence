# Power BI Dashboard Specification
**Title:** SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE  
**Scope:** Simulated 2025 Procurement Dataset (20 Suppliers, 1,200 Purchase Orders)

---

## 1. Data Model Architecture (Star Schema)

Use two clean tables connected in **Model View**:

| Table Name | Source File | Role | Grain |
|---|---|---|---|
| `Dim_Supplier_Risk` | `Reports/supplier_risk_report.csv` | Dimension + Pre-verified Risk Summary | 1 row per `supplier_id` (20 rows) |
| `Fact_Purchase_Orders` | `Data/Processed/purchase_orders_cleaned.csv` | Transaction Fact Table | 1 row per `po_id` (1,200 rows) |

**Relationship:**
- `Dim_Supplier_Risk[supplier_id]` (`1`) $\rightarrow$ `Fact_Purchase_Orders[supplier_id]` (`*`)
- Cross-filter direction: **Single** (`Dim_Supplier_Risk` filters `Fact_Purchase_Orders`).

**Verified Baseline KPIs (for QA check after building):**
- Total Suppliers: `20`
- Total Purchase Orders: `1,200` (`1,177` delivered, `23` missing `actual_delivery_date`)
- Portfolio OTIF %: `14.19%` (Supplier Avg: `14.38%`)
- Portfolio On-Time %: `19.97%` (Supplier Avg: `20.29%`)
- Portfolio In-Full %: `74.00%` (Supplier Avg: `73.91%`)
- High-Risk Suppliers: `2` (`SUP003` = `71.76`, `SUP011` = `70.30`)
- Average Supplier Risk Score: `64.91`

---

## 2. Global Slicers (Consistent Across Pages 1–3)

Place a sleek left or top slicer bar with **5 interactive slicers** (sync slicers across Pages 1–3; keep Supplier slicer focused on Page 4):
1. **Supplier** (`Dim_Supplier_Risk[supplier_name]`) — Dropdown
2. **Region** (`Dim_Supplier_Risk[region]`) — Dropdown / Tile
3. **Item Category** (`Fact_Purchase_Orders[item_category]`) — Dropdown
4. **Contract Tier** (`Dim_Supplier_Risk[contract_tier]`) — Dropdown
5. **Risk Category** (`Dim_Supplier_Risk[risk_category]`) — Tile / Dropdown

---

## 3. Page-by-Page Design Specification

### PAGE 1 — EXECUTIVE OVERVIEW

**Header Banner:** `SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE | Executive Overview (Simulated 2025 Data)`

**Top Row — 7 KPI Cards:**
1. `Total Suppliers` (`[Total Suppliers]` $\rightarrow$ `20`)
2. `Total Purchase Orders` (`[Total Purchase Orders]` $\rightarrow$ `1,200`)
3. `Average OTIF %` (`[OTIF %]` formatted `0.00%` $\rightarrow$ `14.19%`)
4. `Average On-Time Delivery %` (`[On-Time Delivery %]` $\rightarrow$ `19.97%`)
5. `Average In-Full Delivery %` (`[In-Full Delivery %]` $\rightarrow$ `74.00%`)
6. `High-Risk Suppliers` (`[High-Risk Suppliers]` $\rightarrow$ `2`, conditional font color `#C0392B`)
7. `Average Risk Score` (`[Average Risk Score]` $\rightarrow$ `64.91`)

**Main Canvas — 4 Charts (2×2 Grid):**
1. **Top-Left — Supplier Risk Distribution (Donut Chart):**
   - Legend: `Dim_Supplier_Risk[risk_category]`
   - Values: `[Total Suppliers]`
   - Colors: `High Risk` = `#C0392B`, `Medium Risk` = `#D68910`, `Low Risk` = `#1E8449`
2. **Top-Right — Supplier Performance Overview (Clustered Column Chart or Scatter Plot):**
   - X-axis: `Dim_Supplier_Risk[supplier_id]` (sorted by `OTIF %` descending)
   - Y-axis: `[On-Time Delivery %]`, `[In-Full Delivery %]`, `[OTIF %]`
3. **Bottom-Left — Risk by Region (Clustered Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[region]`
   - X-axis: `[Average Risk Score]` (sorted descending: East `67.36` $\rightarrow$ South `61.90`)
   - Data labels ON; conditional color by `[Risk Color Hex]`
4. **Bottom-Right — Top 5 Highest-Risk Suppliers (Horizontal Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_name]`
   - X-axis: `Dim_Supplier_Risk[risk_score]`
   - Visual-level filter: Top N (`Top 5` by `risk_score`)
   - Tooltip: `OTIF %`, `On-Time %`, `In-Full %`, `Average Delay Days`, `Region`, `Contract Tier`

---

### PAGE 2 — SUPPLIER PERFORMANCE

**Header Banner:** `SUPPLIER PERFORMANCE ANALYSIS`

**Charts (3×2 Grid):**
1. **Supplier-Wise OTIF Comparison (Clustered Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_id]` | X-axis: `[OTIF %]` (sorted descending)
2. **On-Time Delivery Comparison (Clustered Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_id]` | X-axis: `[On-Time Delivery %]` (conditional color scale)
3. **In-Full Delivery Comparison (Clustered Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_id]` | X-axis: `[In-Full Delivery %]`
4. **Average Delay by Supplier (Clustered Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_id]` | X-axis: `[Average Delay Days]` (sorted descending; `SUP018` `7.71` days highest)
5. **Region-Wise Performance (Clustered Column Chart):**
   - X-axis: `Dim_Supplier_Risk[region]` | Y-axis: `[On-Time Delivery %]`, `[In-Full Delivery %]`, `[OTIF %]`
6. **Category-Wise Performance (Clustered Column Chart):**
   - X-axis: `Fact_Purchase_Orders[item_category]` | Y-axis: `[On-Time Delivery %]`, `[In-Full Delivery %]`, `[OTIF %]`
   - *(Note: Also add a toggle or tooltip showing `Dim_Supplier_Risk[category_specialty]` if needed.)*

---

### PAGE 3 — PROCUREMENT RISK INTELLIGENCE

**Header Banner:** `PROCUREMENT RISK INTELLIGENCE & INTERVENTION PRIORITY`

**Charts & Tables:**
1. **High / Medium / Low Risk Distribution (Bar or Donut Chart):**
   - `Dim_Supplier_Risk[risk_category]` vs `[Total Suppliers]` (`2` High, `18` Medium, `0` Low)
2. **Supplier Risk Ranking & Score Comparison (Horizontal Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_name]` (sorted by `risk_score` descending)
   - X-axis: `Dim_Supplier_Risk[risk_score]`
   - Constant Reference Lines: `70` (High Risk Threshold, dashed `#C0392B`) and `45` (Medium Risk Threshold, dashed `#D68910`)
3. **Risk Component Breakdown (100% or Stacked Bar Chart):**
   - Y-axis: `Dim_Supplier_Risk[supplier_id]`
   - X-axis (weighted contributions or component scores):
     - `Dim_Supplier_Risk[otif_failure_risk]`
     - `Dim_Supplier_Risk[late_delivery_risk]`
     - `Dim_Supplier_Risk[incomplete_delivery_risk]`
     - `Dim_Supplier_Risk[delay_risk]`
4. **Risk by Region (Bar Chart):** `Dim_Supplier_Risk[region]` vs `[Average Risk Score]`
5. **Risk by Contract Tier (Column Chart):** `Dim_Supplier_Risk[contract_tier]` vs `[Average Risk Score]` (`Strategic` `65.39`, `Preferred` `64.93`, `Standard` `64.60`)
6. **High-Risk & Watchlist Supplier Action Table (Table Visual):**
   - Columns: `risk_rank`, `supplier_id`, `supplier_name`, `region`, `category_specialty`, `contract_tier`, `otif_rate_pct`, `average_delay_days`, `risk_score`, `risk_category`, `action_priority`
   - Conditional formatting: background/pill color on `risk_category` and `risk_score` data bars.

---

### PAGE 4 — SUPPLIER DRILLDOWN

**Header Banner:** `SUPPLIER PROFILE & ORDER-LEVEL DRILLDOWN`

**Top Control & Details:**
- **Single-Select Supplier Slicer:** `Dim_Supplier_Risk[supplier_name]` (Single selection ON)
- **Supplier Profile Card / Multi-Row Card:** `supplier_id`, `supplier_name`, `region`, `category_specialty`, `contract_tier`, `risk_category`, `action_priority`

**KPI Cards (6 Cards):**
1. `Total Orders` (`[Total Purchase Orders]`)
2. `Delivered Orders` (`[Delivered Orders]`)
3. `OTIF %` (`[OTIF %]`)
4. `On-Time %` (`[On-Time Delivery %]`)
5. `In-Full %` (`[In-Full Delivery %]`)
6. `Risk Score` (`[Risk Score (Dynamic)]`, colored via `[Risk Color Hex]`)

**Visuals:**
1. **Risk Component Breakdown (Horizontal Bar Chart):** Displays the selected supplier's `otif_failure_risk`, `late_delivery_risk`, `incomplete_delivery_risk`, and `delay_risk`.
2. **Item Category Breakdown for Selected Supplier (Clustered Bar Chart):** `Fact_Purchase_Orders[item_category]` vs `[Total Purchase Orders]` & `[OTIF %]`.
3. **Order-Level Details Table (Table Visual):**
   - Columns from `Fact_Purchase_Orders`: `po_id`, `order_date`, `expected_delivery_date`, `actual_delivery_date`, `item_category`, `order_status`, `quantity_ordered`, `quantity_received`, `quantity_shortfall`, `delay_days`, `order_value`
   - Conditional formatting: highlight `delay_days > 0` in light red/amber and `quantity_shortfall > 0` in amber.

---

## 4. Design & Governance Rules

- Do **not** plot fake multi-year historical trend lines (dataset covers synthetic 2025 POs only).
- Include a subtle footer on every page: `Simulated 2025 Procurement Dataset | Rule-Based Risk Scoring (40% OTIF Failure, 25% Late, 25% Incomplete, 10% Delay)`.
- Keep card alignment snapped to grid, avoid 3D charts, and disable unnecessary visual headers/shadows.
