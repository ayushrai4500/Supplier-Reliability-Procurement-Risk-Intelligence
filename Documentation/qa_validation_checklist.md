# Final Automated Quality Assurance Validation Report

**Project:** Supplier Reliability & Procurement Risk Intelligence System  
**Validation Scope:** Raw Data, Python Pipeline, Oracle SQL Parity, Dashboard Deliverables, Documentation & Security

| # | Validation Check | Status | Evidence / Result |
|---|---|---|---|
| 1 | `20` suppliers verified (`SUP001`–`SUP020`) | **PASS** | `suppliers.csv` & `suppliers_cleaned.csv`: `20` rows, `20` unique IDs |
| 2 | `1,200` purchase orders verified (`PO00001`–`PO01200`) | **PASS** | `purchase_orders.csv` & `purchase_orders_cleaned.csv`: `1,200` rows, `1,200` unique PO IDs |
| 3 | Zero duplicate PO IDs & supplier IDs | **PASS** | `duplicate_po_ids = 0`, `duplicate_supplier_ids = 0` |
| 4 | Referential integrity (no invalid supplier IDs) | **PASS** | `invalid_supplier_references = 0` |
| 5 | Missing dates handled consistently (`23` missing `actual_delivery_date`) | **PASS** | Excluded from delivered-order denominators (`1,177` delivered orders) across Python, SQL, DAX, and HTML dashboard |
| 6 | Delivery metrics (`On-Time`, `In-Full`, `OTIF`, `Avg Delay`) | **PASS** | Portfolio: `19.97%` On-Time, `74.00%` In-Full, `14.19%` OTIF, `6.34` avg delay days |
| 7 | Weighted risk scoring formula & category classification | **PASS** | `0` formula mismatches; `High Risk` (`>=70`): `2` (`SUP003=71.76`, `SUP011=70.30`); `Medium Risk` (`45-69.99`): `18` (`SUP002=55.81` lowest); `Low Risk`: `0` |
| 8 | Zero-delivery edge case (divide-by-zero protection) | **PASS** | Verified via `test_zero_delivered_orders_edge_case` in `Python/test_pipeline.py` |
| 9 | Python pipeline execution (`python Python/run_pipeline.py`) | **PASS** | Exit code `0`; preserves `Data/Raw/` while refreshing processed CSVs, reports, and dashboard |
| 10 | Automated QA unittest suite (`python Python/test_pipeline.py`) | **PASS** | `6/6` tests passed (`0.303s`) |
| 11 | CSV reports & summaries generated | **PASS** | `supplier_performance.csv` (20), `supplier_risk_report.csv` (20), `regional_risk_summary.csv` (5), `category_risk_summary.csv` (5) |
| 12 | Python & SQL calculation parity | **PASS** | `0` differences across all `20` suppliers verified in `test_python_and_sql_parity` (SQLite relational engine) |
| 13 | Live execution inside browser-based Oracle FreeSQL | **BLOCKED** | External browser authentication/session required; Oracle-compatible scripts (`01`–`07`) completed and mathematically verified locally |
| 14 | Usable interactive 4-page dashboard (`PowerBI/interactive_dashboard.html`) | **PASS** | Verified JS engine against CSV (`0` mismatches across all `20` suppliers); 4 pages, 5 slicers, drilldown table |
| 15 | Native binary Power BI `.pbix` creation | **BLOCKED** | Power BI Desktop (`2.157.1354.0`) is installed, but provides no headless CLI/API to generate binary `.pbix` files without manual GUI Save; complete theme JSON, DAX measures, Power Query M, 4-page spec, and interactive HTML alternative provided |
| 16 | Documentation & interview prep completeness | **PASS** | `README.md` + `11` guides in `Documentation/` including final report, 12-slide presentation, 28 viva Q&A, GitHub/career kit |
| 17 | Security & credential scan | **PASS** | Regex scan for API keys/passwords/tokens across all project files: `0` hits |
