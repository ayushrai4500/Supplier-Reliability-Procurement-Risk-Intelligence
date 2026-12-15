# Final Project Report
## Supplier Reliability & Procurement Risk Intelligence System

**Prepared by:** BTech CSE (2nd Year) Data Analyst Trainee — Post-HCL 5-Day Data Analyst Training Program  
**Project Category:** Data Analytics | Procurement Analytics | Supplier Performance & Risk Intelligence  
**Dataset Scope:** Simulated 2025 Procurement Data (`20` Suppliers, `1,200` Purchase Orders)

> **Important Disclosure:** All records analyzed in this report are **100% synthetic (simulated)** and generated strictly for educational and analytical portfolio demonstration. None of the data represents actual HCL supplier records.

---

## 1. Executive Summary

This project establishes an end-to-end procurement intelligence workflow using **Python**, **Oracle SQL (FreeSQL)**, and **Power BI** to measure supplier delivery reliability and quantify procurement risk.

Across `1,200` simulated 2025 purchase orders (`89,444,105.72` total procurement spend and `61,541` total shortfall units), `1,177` orders have recorded delivery dates (`23` orders lack `actual_delivery_date`). Using a standardized delivered-order denominator across Python, SQL, and Power BI:
- **Portfolio On-Time Delivery Rate:** `19.97%` (Supplier Mean: `20.29%`)
- **Portfolio In-Full Delivery Rate:** `74.00%` (Supplier Mean: `73.91%`)
- **Portfolio OTIF Rate:** `14.19%` (Supplier Mean: `14.38%`)
- **Portfolio Average Delivery Delay:** `6.34` days
- **Average Supplier Risk Score:** `64.91 / 100`
- **Risk Tier Breakdown:** **`2` High-Risk suppliers (`>= 70`)**, **`18` Medium-Risk suppliers (`45–69.99`)**, and **`0` Low-Risk suppliers (`< 45`)**.

---

## 2. Business Questions & Verified Findings

### Q1. Which suppliers are most reliable?
- **`SUP002` (Supplier 02 — South, Packaging, Preferred)** is the most reliable supplier with the **lowest Risk Score (`55.81`)** and **highest OTIF Rate (`25.53%`)**, `29.79%` On-Time, `80.85%` In-Full, and `5.53` average delay days.
- Other top-5 performers by lowest risk score: `SUP010` (`60.61`, Central, MRO), `SUP020` (`61.78`, Central, MRO), `SUP007` (`61.88`, South, Electronics), and `SUP019` (`63.27`, West, Electronics).

### Q2. Which suppliers frequently deliver late?
- **`SUP011`** has the lowest On-Time Delivery Rate at **`10.77%`** (`7.37` avg delay days), followed by **`SUP003`** at **`12.70%`** (`6.92` avg delay days) and **`SUP018`** at **`14.29%`** (highest average delay at **`7.71` days**).

### Q3. Which suppliers fail to deliver complete ordered quantities?
- **`SUP008`** has the lowest In-Full Delivery Rate at **`60.87%`** (`4,341` shortfall units across 46 POs), followed by **`SUP003`** at **`63.49%`** (`4,651` shortfall units) and **`SUP015`** at **`65.08%`** (`5,018` shortfall units).
- Highest total shortfall unit volumes occurred with `SUP007` (`5,343` units), `SUP016` (`5,335` units), and `SUP010` (`5,053` units), driven by high order volumes.

### Q4. Which suppliers have the lowest OTIF performance?
- **`SUP011`** (`7.69%`), **`SUP004`** (`9.09%`), **`SUP003`** (`9.52%`), **`SUP001`** (`10.17%`), and **`SUP017`** (`10.17%`).

### Q5. Which suppliers have the highest procurement risk?
Using the weighted formula (`40%` OTIF Failure + `25%` Late Delivery + `25%` Incomplete Delivery + `10%` Normalized Delay):

| Rank | Supplier ID | Region | Specialty | Tier | OTIF % | On-Time % | In-Full % | Avg Delay (Days) | Risk Score | Risk Category |
|---|---|---|---|---|---:|---:|---:|---:|---:|---|
| 1 | `SUP003` | East | Raw Materials | Standard | `9.52%` | `12.70%` | `63.49%` | `6.92` | `71.76` | **High Risk** |
| 2 | `SUP011` | North | Components | Preferred | `7.69%` | `10.77%` | `75.38%` | `7.37` | `70.30` | **High Risk** |
| 3 | `SUP015` | Central | Components | Preferred | `11.11%` | `17.46%` | `65.08%` | `6.63` | `69.34` | Medium Risk (Watchlist) |
| 4 | `SUP008` | East | Components | Preferred | `15.22%` | `19.57%` | `60.87%` | `6.96` | `68.44` | Medium Risk (Watchlist) |
| 5 | `SUP004` | West | Components | Strategic | `9.09%` | `16.67%` | `72.73%` | `5.39` | `67.61` | Medium Risk (Watchlist) |

### Q6. Which regions have higher supplier risk?

| Region | Suppliers | High-Risk | Delivered Orders | Avg OTIF % | Avg Delay (Days) | Avg Risk Score |
|---|---:|---:|---:|---:|---:|---:|
| **East** | 4 | 1 | 220 | `12.61%` | `6.80` | **`67.36`** |
| **North** | 4 | 1 | 234 | `12.57%` | `6.39` | **`65.74`** |
| **West** | 4 | 0 | 260 | `13.48%` | `6.18` | `65.56` |
| **Central** | 4 | 0 | 242 | `16.08%` | `5.92` | `64.01` |
| **South** | 4 | 0 | 221 | `17.18%` | `6.33` | `61.90` |

**East** and **North** exhibit the highest average regional risk (`67.36` and `65.74`) and contain both High-Risk suppliers (`SUP003` and `SUP011`).

### Q7. Which categories need improvement?
- **By Supplier Category Specialty:** **Components** (`68.92` avg risk, `10.78%` avg OTIF) and **Raw Materials** (`66.63` avg risk, `12.37%` avg OTIF) are the weakest categories.
- **By PO Item Category:** **MRO** orders show the highest risk (`68.26`, `11.30%` OTIF, `7.10` avg delay days), followed by **Packaging** (`66.42`, `12.13%` OTIF).

### Q8. Contract Tier & Immediate Corrective Action
- **Contract Tier Observation:** **Strategic** suppliers average a `65.39` risk score and `11.76%` OTIF — slightly worse than **Preferred** (`64.93` risk, `14.74%` OTIF) and **Standard** (`64.60` risk, `15.70%` OTIF). In particular, Strategic supplier `SUP004` (`67.61` risk, `9.09%` OTIF) and `SUP001` (`65.83` risk, `10.17%` OTIF) require SLA audits.
- **Immediate Corrective Action Required:** `SUP003` (`71.76`) and `SUP011` (`70.30`), followed by Watchlist escalations for `SUP015` (`69.34`) and `SUP008` (`68.44`).

---

## 3. Business Recommendations

1. **Launch Corrective Action Plans (CAPs) for `SUP003` and `SUP011`:** Conduct root-cause reviews with `SUP003` (both late and incomplete deliveries) and `SUP011` (chronic delays averaging `7.37` days and `7.69%` OTIF), and shift backup volume to lower-risk suppliers (`SUP002`, `SUP010`, `SUP020`) where categories overlap.
2. **Enforce SLAs on Strategic Suppliers:** Renegotiate delivery penalty/bonus clauses with Strategic suppliers (`SUP004`, `SUP001`, `SUP017`, `SUP009`, `SUP013`), whose `11.76%` average OTIF trails Standard suppliers.
3. **Prioritize Components & MRO Supply Chains:** Address `Components` supplier bottlenecks (`SUP011`, `SUP015`, `SUP008`, `SUP004`) and tighten safety-stock buffers for `MRO` purchase orders (`7.10` average delay days).
4. **Close the 23 Missing Delivery Date Gaps:** Audit ERP/receiving logs for the 23 POs missing `actual_delivery_date` so open vs unrecorded deliveries are tracked accurately.

---

## 4. Limitations

1. **Simulated Dataset Characteristics:** Purchase orders were generated with uniform random delays (`-3` to `+15` days), causing ~80% late deliveries across all suppliers and `0` Low-Risk suppliers (`< 45`). In real procurement environments, supplier performance typically clusters more sharply by tier and lane.
2. **Independent `order_status` Simulation:** In synthetic generation, `order_status` (`Open`, `Closed`, `Partially Received`) was sampled independently of `actual_delivery_date` and `quantity_received`.
3. **Single-Year Cross-Section:** Data covers `2025` orders only (`1,200` POs), so multi-year trend forecasting is out of scope.
4. **Equal-Weighted Order Averages:** Supplier risk scores treat each delivered PO equally regardless of monetary order value.

---

## 5. Future Scope

1. **Spend-Weighted Risk Scoring:** Weight late/incomplete orders by `order_value` so high-value disruptions carry higher risk impact.
2. **Lead-Time & Seasonal Trend Analysis:** Incorporate monthly/quarterly rolling OTIF trends once multi-year data is collected.
3. **Automated Alerting & Database Integration:** Connect Python ETL directly to Oracle/PostgreSQL via `oracledb` or `SQLAlchemy` and trigger automated email/Slack alerts whenever a supplier crosses `risk_score >= 70`.
4. **Predictive Delay Modeling:** Train a supervised ML model (e.g., Gradient Boosting / Logistic Regression) on historical features to predict late-delivery probability at PO creation time.
