# Power BI Dashboard Guide

**Dashboard Title:** `SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE`  
**Implementation Artifacts:** Stored in `PowerBI/` (`Procurement_Risk_Theme.json`, `DAX_Measures.dax`, `Power_Query_Setup.m`, `Dashboard_Specification.md`, `README_PowerBI.md`).

> **Note:** Power BI Desktop `.pbix` files are binary packages created in the Power BI Desktop application. Follow `PowerBI/README_PowerBI.md` to generate and save `PowerBI/Supplier_Risk_Intelligence.pbix` from the provided artifacts.

---

## 1. Data Model & Relationships

A clean **2-table Star Schema** keeps DAX simple and avoids many-to-many ambiguity:
1. **`Dim_Supplier_Risk`** (from `Reports/supplier_risk_report.csv`) — `1` side (`supplier_id`, `supplier_name`, `region`, `category_specialty`, `contract_tier`, `risk_score`, `risk_category`, `risk_rank`, `action_priority`).
2. **`Fact_Purchase_Orders`** (from `Data/Processed/purchase_orders_cleaned.csv`) — `*` side (`po_id`, `supplier_id`, dates, quantities, `unit_cost`, `order_status`, `item_category`, `delay_days`, `quantity_shortfall`, `order_value`, `is_delivered`).

**Relationship:** `Dim_Supplier_Risk[supplier_id] (1) ──► (*) Fact_Purchase_Orders[supplier_id]` (Single cross-filter direction).

---

## 2. Core DAX Measures & Denominator Consistency

All delivery measures in `PowerBI/DAX_Measures.dax` apply `NOT ISBLANK(Fact_Purchase_Orders[actual_delivery_date])` and `DIVIDE(..., ..., BLANK())`, ensuring Power BI matches Python and Oracle SQL:
- `Total Suppliers`: `20`
- `Total Purchase Orders`: `1,200` (`Delivered Orders = 1,177`, `Missing Delivery Orders = 23`)
- `OTIF %`: `14.19%` (Portfolio) / `14.38%` (`Avg Supplier OTIF %`)
- `On-Time Delivery %`: `19.97%` (Portfolio) / `20.29%` (`Avg Supplier On-Time %`)
- `In-Full Delivery %`: `74.00%` (Portfolio) / `73.91%` (`Avg Supplier In-Full %`)
- `High-Risk Suppliers`: `2`
- `Average Risk Score`: `64.91`
- `Risk Score (Dynamic)` & `Supplier Risk Category (Dynamic)`: Recalculate automatically even when `Fact_Purchase_Orders[item_category]` is sliced.

---

## 3. Four-Page Dashboard Structure

1. **Page 1 — Executive Overview:** 7 KPI cards (`Total Suppliers`, `Total Purchase Orders`, `Average OTIF %`, `Average On-Time Delivery %`, `Average In-Full Delivery %`, `High-Risk Suppliers`, `Average Risk Score`) + Supplier Risk Distribution Donut + Supplier Performance Overview + Risk by Region + Top 5 Highest-Risk Suppliers.
2. **Page 2 — Supplier Performance:** Supplier-wise comparisons for OTIF %, On-Time %, In-Full %, Average Delay Days, Region-wise performance, and Category-wise performance.
3. **Page 3 — Procurement Risk Intelligence:** Risk category distribution (`2` High, `18` Medium, `0` Low), full Supplier Risk Ranking with `70` and `45` threshold lines, Risk Component Breakdown, Risk by Region, Risk by Contract Tier, and High-Risk Action Table.
4. **Page 4 — Supplier Drilldown:** Single-select Supplier selector, supplier profile details, 6 supplier KPIs, component risk bars, item category breakdown, and order-level PO table with conditional highlighting for `delay_days > 0` and `quantity_shortfall > 0`.

Interactive slicers (`Supplier`, `Region`, `Item Category`, `Contract Tier`, `Risk Category`) enable instant filtering across the dashboard.
