# Power BI & Interactive Dashboard Guide

> **Immediate Usable Dashboard:** Open `PowerBI/interactive_dashboard.html` in any web browser (Chrome/Edge) for the live, 4-page interactive dashboard powered by your validated data (`0` calculation differences vs Python/SQL).

Power BI Desktop (`2.157.1354.0`) is installed on your Windows machine, and `.pbix` files are proprietary binary packages that must be saved directly inside Power BI Desktop (no headless CLI exists to generate `.pbix` files). Follow these steps whenever you want to assemble and save `PowerBI/Supplier_Risk_Intelligence.pbix`:

## Step 1: Load Data & Theme
1. Open **Power BI Desktop**.
2. Go to **View $\rightarrow$ Themes $\rightarrow$ Browse for themes** and select `PowerBI/Procurement_Risk_Theme.json`.
3. Go to **Home $\rightarrow$ Transform data** to open Power Query Editor.
4. Create a Parameter (`Manage Parameters $\rightarrow$ New Parameter`) named `ProjectRootPath` with Text value:
   `C:\Users\raiay\OneDrive\Documents\Desktop\Supplier_Reliability_Procurement_Risk_Intelligence`
5. Load the two tables (`Reports/supplier_risk_report.csv` as `Dim_Supplier_Risk` and `Data/Processed/purchase_orders_cleaned.csv` as `Fact_Purchase_Orders`) using **Get Data $\rightarrow$ Text/CSV** or pasting the M code from `PowerBI/Power_Query_Setup.m`.
6. Verify column data types (`order_date`, `expected_delivery_date`, `actual_delivery_date` = **Date**; `delay_days`, `quantity_shortfall`, `risk_score` = **Decimal/Whole Number**). Click **Close & Apply**.

## Step 2: Verify Star Schema Relationship
1. Open **Model view** (left sidebar).
2. Confirm `Dim_Supplier_Risk[supplier_id]` (`1`) connects to `Fact_Purchase_Orders[supplier_id]` (`*`) with **Single** cross-filter direction.

## Step 3: Add DAX Measures
1. Create a dedicated measure table (**Home $\rightarrow$ Enter data** $\rightarrow$ name it `_Key_Measures`) or add measures directly to `Fact_Purchase_Orders`.
2. Open `PowerBI/DAX_Measures.dax` and create the measures (at minimum: `Total Suppliers`, `Total Purchase Orders`, `Delivered Orders`, `OTIF %`, `On-Time Delivery %`, `In-Full Delivery %`, `Average Delay Days`, `High-Risk Suppliers`, `Average Risk Score`, `Risk Score (Dynamic)`, `Risk Color Hex`).
3. Format percentage measures (`OTIF %`, `On-Time Delivery %`, `In-Full Delivery %`) as **Percentage (2 decimals)** and `Average Risk Score` as **Decimal (2 decimals)**.

## Step 4: Build the 4 Report Pages
Follow `PowerBI/Dashboard_Specification.md` page by page:
1. `Executive Overview`
2. `Supplier Performance`
3. `Procurement Risk Intelligence`
4. `Supplier Drilldown`

## Step 5: Verify Numbers & Save
Check that Page 1 KPI cards match the validated Python/SQL numbers:
- `Total Suppliers` = `20`
- `Total Purchase Orders` = `1,200`
- `OTIF %` = `14.19%`
- `On-Time Delivery %` = `19.97%`
- `In-Full Delivery %` = `74.00%`
- `High-Risk Suppliers` = `2`
- `Average Risk Score` = `64.91`

Save the workbook as:
`PowerBI/Supplier_Risk_Intelligence.pbix`
