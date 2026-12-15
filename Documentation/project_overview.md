# Project Overview

## 1. Background & Motivation

This project was developed following HCL's 5-day Data Analyst training program to demonstrate an end-to-end procurement analytics workflow: raw data validation, data cleaning, relational database querying in Oracle SQL, rule-based risk modeling in Python, and executive BI dashboard design in Power BI.

> **Simulation Notice:** All data in this repository is **synthetic (simulated for 2025)** and does not represent real HCL or client procurement records.

---

## 2. Business Problem

Procurement managers oversee hundreds of purchase orders across multiple regions, item categories, and supplier contract tiers (`Strategic`, `Preferred`, `Standard`). Without unified KPI tracking:
- Late deliveries cause production delays and safety-stock depletion.
- Partial shipments (`quantity_received < quantity_ordered`) create hidden supply shortfalls.
- Strategic contracts may underperform without visible SLA enforcement.
- Missing delivery dates can skew performance calculations if Python, SQL, and BI tools use inconsistent denominators.

---

## 3. Project Objectives

1. **Validate & Clean Data:** Enforce referential integrity, date consistency, and standardized formatting across 20 suppliers and 1,200 purchase orders.
2. **Standardize KPI Definitions:** Measure On-Time Delivery Rate, In-Full Delivery Rate, On-Time In-Full (OTIF) Rate, and Average Delay Days identically across Python, Oracle SQL, and Power BI.
3. **Quantify Procurement Risk:** Implement a transparent, rule-based weighted risk scoring model (0–100) and classify suppliers into `Low Risk`, `Medium Risk`, and `High Risk`.
4. **Enable Root-Cause & Actionable Intelligence:** Slice risk by supplier, region, category specialty, PO item category, and contract tier to flag suppliers needing immediate corrective intervention.

---

## 4. Architecture & Workflow

```text
Data/Raw/ (suppliers.csv, purchase_orders.csv)
   │
   ▼  Python/validate_data.py  ──► Integrity, duplicates, missing-value checks
   ▼  Python/clean_data.py     ──► Data/Processed/*_cleaned.csv (+ delay, shortfall, order_value)
   │
   ├──► Python/supplier_analysis.py ──► Reports/supplier_performance.csv
   │       └──► Python/risk_scoring.py ──► Reports/supplier_risk_report.csv
   │                                       Reports/regional_risk_summary.csv
   │                                       Reports/category_risk_summary.csv
   │
   ├──► SQL/ (Oracle FreeSQL)
   │       01_create_tables.sql ─► 01b_insert_suppliers.sql ─► 03_purchase_orders_inserts.sql
   │       ─► 04_supplier_performance_analysis.sql ─► 05_supplier_risk_scoring.sql
   │       ─► 06_regional_and_category_risk.sql ─► 07_high_risk_and_executive_summary.sql
   │
   └──► PowerBI/
           Star Schema (Dim_Supplier_Risk + Fact_Purchase_Orders) + DAX_Measures.dax
           ─► 4-Page Executive & Drilldown Dashboard
```

---

## 5. Tools & Technologies

| Layer | Tool / Technology | Purpose |
|---|---|---|
| Data Processing & Modeling | Python `3.14.4`, `pandas 3.0.5`, `numpy` | Validation, cleaning, KPI aggregation, risk scoring, CSV exports |
| Relational Analytics | Oracle SQL (Oracle FreeSQL) | DDL constraints, `INSERT ALL`, CTEs, `NULLIF` safety, multi-dimensional risk queries |
| Visualization & BI | Microsoft Power BI Desktop | Star schema modeling, DAX measures, conditional formatting, 4-page dashboard |
| Version Control | Git & GitHub | Reproducible repository structure and documentation |
