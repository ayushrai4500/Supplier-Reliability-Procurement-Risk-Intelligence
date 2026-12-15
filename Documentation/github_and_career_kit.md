# GitHub & Career Kit

## 1. GitHub Repository Description & Topics

**Repository Name:** `supplier-reliability-procurement-risk-intelligence`

**Short Description (GitHub About):**
> End-to-end Data Analytics & Procurement Risk Intelligence project using Python, Oracle SQL, and Power BI to evaluate supplier OTIF reliability and quantify weighted procurement risk across 1,200 simulated purchase orders.

**Recommended GitHub Topics:**
`data-analytics` `procurement-analytics` `supplier-risk` `otif` `python` `pandas` `oracle-sql` `power-bi` `dax` `hcl-project`

---

## 2. Suggested Commit History (Clean & Logical)

When you are ready to initialize Git and commit locally (do **not** push without reviewing `git status` first):

```powershell
cd C:\Users\raiay\OneDrive\Documents\Desktop\Supplier_Reliability_Procurement_Risk_Intelligence
git init
git branch -M main

# Commit 1: Project structure & raw simulated data
git add .gitignore requirements.txt Data/Raw/
git commit -m "chore: initialize project structure and simulated 2025 raw datasets"

# Commit 2: Python validation, cleaning, OTIF & risk pipeline
git add Python/ Data/Processed/ Reports/
git commit -m "feat(python): add standardized validation, cleaning, OTIF analysis, and risk scoring pipeline"

# Commit 3: Oracle SQL schema, inserts, and risk intelligence queries
git add SQL/
git commit -m "feat(sql): add Oracle DDL, batched inserts, and multi-dimensional risk intelligence queries"

# Commit 4: Power BI star schema, DAX library, theme, and blueprint
git add PowerBI/
git commit -m "feat(powerbi): add star schema specs, DAX measures, corporate theme, and 4-page dashboard guide"

# Commit 5: Comprehensive documentation, report, and interview prep
git add README.md Documentation/
git commit -m "docs: add project overview, methodology, final report, presentation deck, and viva Q&A"
```

---

## 3. Resume Project Bullets (ATS-Friendly)

**Supplier Reliability & Procurement Risk Intelligence System** | *Python, Oracle SQL, Power BI, DAX*
- Built an end-to-end procurement analytics pipeline evaluating `20` suppliers and `1,200` simulated 2025 purchase orders (`$89.4M` simulated spend value) with automated validation, cleaning, and zero-division-safe KPI reporting.
- Standardized OTIF (`14.19%`), On-Time (`19.97%`), In-Full (`74.00%`), and Average Delay (`6.34` days) calculations across Python, Oracle SQL CTEs, and Power BI DAX by aligning delivered-order denominators (`1,177` delivered POs).
- Designed a weighted rule-based risk scoring engine (`40%` OTIF failure, `25%` late delivery, `25%` incomplete delivery, `10%` normalized delay) flagging `2` High-Risk suppliers (`SUP003` at `71.76`, `SUP011` at `70.30`) and regional hotspots (`East` at `67.36` avg risk).
- Architected a 2-table Power BI Star Schema with parameterized Power Query M scripts, dynamic DAX measures, and a 4-page executive-to-order drilldown specification.

---

## 4. LinkedIn Project Post (Ready to Share)

> Excited to share my latest Data Analytics project built after completing HCL's 5-day Data Analyst training program: **Supplier Reliability & Procurement Risk Intelligence System**!
>
> **The Problem:** Procurement teams often struggle to spot unreliable vendors early when late shipments, partial deliveries, and missing delivery logs sit in disconnected tables.
>
> **What I Built (100% Simulated 2025 Dataset — 20 Suppliers, 1,200 POs):**
> - **Python (`pandas`, `numpy`):** Modular validation, cleaning, OTIF calculation, and weighted risk scoring pipeline (`run_pipeline.py`).
> - **Oracle SQL (FreeSQL):** Relational DDL with FK/CHECK constraints, batched `INSERT ALL`, CTE-driven performance & risk scoring queries, plus regional, category, and contract-tier intelligence.
> - **Power BI & DAX:** 2-table Star Schema (`Dim_Supplier_Risk` + `Fact_Purchase_Orders`), standardized `DIVIDE`/`CALCULATE` measures, corporate JSON theme, and a 4-page dashboard design from Executive Overview down to individual PO drilldown.
>
> **Key Analytical Insights:**
> - Identified `2` High-Risk suppliers (`SUP003` — `71.76`, `SUP011` — `70.30`) requiring immediate corrective action.
> - Found **East** (`67.36` avg risk) and **Components** (`68.92` avg specialty risk) as top risk hotspots.
> - Discovered **Strategic** tier suppliers averaged `65.39` risk (`11.76%` OTIF), highlighting a need for tighter SLA enforcement.
>
> *Disclaimer: All supplier and purchase order records are synthetically generated for learning and demonstration.*
>
> #DataAnalytics #Python #OracleSQL #PowerBI #SupplyChainAnalytics #Procurement #DataScience #BTechCSE
