# Viva & Technical Interview Q&A (28 Questions)

Each question includes a **concise interview answer (English)** followed by a **simple Hinglish explanation** so you can understand the core concept thoroughly.

---

### 1. What is the main objective of your project?
- **Answer:** The project builds an end-to-end procurement intelligence system using Python, Oracle SQL, and Power BI to evaluate supplier delivery reliability (`On-Time`, `In-Full`, `OTIF`), compute a weighted rule-based procurement risk score (`0–100`), and highlight High-Risk suppliers, regions, and categories needing corrective action.
- **Hinglish:** Is project ka goal simple hai — raw purchase orders se pata lagana ki kaunsa supplier time par aur poori quantity deliver kar raha hai (`OTIF`), aur ek transparent risk score banakar management ko batana ki kin suppliers par turant action lena zaroori hai.

### 2. Is this real HCL procurement data?
- **Answer:** No. The dataset (`20` suppliers and `1,200` purchase orders for 2025) is 100% synthetically generated using Python (`random.seed(42)`) strictly for training and portfolio demonstration.
- **Hinglish:** Bilkul nahi — yeh 100% simulated/synthetic data hai jo practice aur demo ke liye banaya gaya hai, real HCL data nahi hai. Interview mein yeh hamesha clearly batana chahiye.

### 3. What is OTIF and why is it the most important metric here?
- **Answer:** OTIF stands for **On-Time In-Full**. An order passes OTIF only if it arrives on or before `expected_delivery_date` **AND** `quantity_received >= quantity_ordered`. It carries the highest weight (`40%`) in our risk formula because delivering on time with half the quantity—or delivering full quantity two weeks late—still disrupts operations.
- **Hinglish:** OTIF ka matlab hai **samay par (`On-Time`) aur poori quantity (`In-Full`)**. Agar saaman time par aaya par kam aaya, ya poora aaya par late aaya, toh factory ya business ka kaam ruk jaata hai. Isliye OTIF ko sabse zyada `40%` weight diya gaya hai.

### 4. Why did you exclude the 23 orders with missing `actual_delivery_date` from delivery KPIs?
- **Answer:** An order without a recorded `actual_delivery_date` cannot be verified as on-time or late. Excluding those `23` records from the denominator (`1,177` delivered orders) prevents distorting reliability rates and ensures `On-Time`, `In-Full`, and `OTIF` use the exact same denominator across Python, Oracle SQL, and Power BI. Meanwhile, `total_orders` still reports all `1,200` orders.
- **Hinglish:** Jin 23 orders ki delivery date hi nahi likhi, unhe hum na "on-time" bol sakte hain na "late". Agar unhe denominator mein rakhte toh percentage galat ho jaata. Isliye delivery rates sirf `1,177` delivered orders par nikaale hain, aur `total_orders` mein poore `1,200` dikhaye hain.

### 5. Explain the exact bug/mismatch you found and fixed between Python and SQL.
- **Answer:** Originally, Python computed `in_full_rate_pct` across all `1,200` orders while SQL (`05_supplier_risk_scoring.sql`) computed it only over the `1,177` delivered orders (`actual_delivery_date IS NOT NULL`). That caused `13` out of `20` suppliers to differ slightly between Python CSVs and SQL outputs. Aligning both to use delivered orders resolved the discrepancy with `0` differences across all `20` suppliers.
- **Hinglish:** Pehle Python `in_full_rate` saare `1,200` orders par nikaal raha tha, jabki SQL `LEFT JOIN` sirf `1,177` delivered orders le raha tha — is wajah se 13 suppliers ke scores match nahi ho rahe the. Dono ka denominator same karne ke baad Python aur SQL mein `0` difference bacha.

### 6. Walk me through your Weighted Supplier Risk Score formula.
- **Answer:** $\text{Risk Score} = 0.40(100 - \text{OTIF\%}) + 0.25(100 - \text{On-Time\%}) + 0.25(100 - \text{In-Full\%}) + 0.10\left(\frac{\min(\max(\text{Avg Delay},\ 0),\ 15)}{15} \times 100\right)$. Scores `< 45` are `Low Risk`, `45–69.99` are `Medium Risk`, and `>= 70` are `High Risk`.
- **Hinglish:** Har metric ko pehle `0–100` risk scale par laate hain (100 minus rate), delay ko `0` se `15` din ke beech cap karke percentage banate hain, aur phir `40%`, `25%`, `25%`, `10%` weights se jod dete hain. `70+` High Risk, `45–69.99` Medium Risk, aur `< 45` Low Risk hota hai.

### 7. Why did you cap `Average Delay Days` at 0 and 15 in the Delay Score?
- **Answer:** Early deliveries (`delay < 0`) should give `0` delay penalty, not negative risk. Capping the upper bound at `15` days normalizes the component onto a `0–100` scale so an extreme delay outlier cannot distort the `0–100` weighted total.
- **Hinglish:** Agar koi supplier jaldi delivery de (`negative delay`), toh usko `0` penalty milni chahiye. Aur `15` din ka upper limit isliye lagaya taaki Delay Score `0` se `100` ke beech hi rahe aur poora formula `100` se upar na bhaage.

### 8. Is your Risk Score a Machine Learning prediction?
- **Answer:** No, it is a deterministic, rule-based scorecard derived from observed historical KPIs—not a predicted probability. Explaining this clearly shows analytical integrity.
- **Hinglish:** Nahi, yeh ML probability nahi hai — yeh ek **rule-based business scorecard** hai jo seedha observed performance par calculate hota hai.

### 9. Why are there 0 Low-Risk suppliers in your dataset?
- **Answer:** Because the synthetic PO generator simulated delivery delays uniformly from `-3` to `+15` days, roughly `80%` of delivered orders arrived late (`19.97%` portfolio On-Time, `14.19%` OTIF), pushing every supplier's risk score above `55`.
- **Hinglish:** Kyunki synthetic data mein delay `-3` se `+15` din tak random tha, almost `80%` orders late hue — isliye kisi bhi supplier ka risk score `45` se neeche nahi aaya (`SUP002` sabse kam `55.81` par hai).

### 10. Which suppliers require immediate corrective action and why?
- **Answer:** `SUP003` (`Risk Score = 71.76`, East, Standard, Raw Materials) with `9.52%` OTIF and `63.49%` In-Full, and `SUP011` (`Risk Score = 70.30`, North, Preferred, Components) with `7.69%` OTIF and `10.77%` On-Time. Watchlist suppliers right below `70` are `SUP015` (`69.34`) and `SUP008` (`68.44`).
- **Hinglish:** `SUP003` (`71.76`) aur `SUP011` (`70.30`) High Risk (`>= 70`) mein hain — inka OTIF 10% se bhi kam hai. Saath hi `SUP015` (`69.34`) aur `SUP008` (`68.44`) border par hain toh unhe watchlist mein rakhna chahiye.

### 11. Which supplier is the best performer?
- **Answer:** `SUP002` (`Supplier 02`, South, Packaging, Preferred) ranks 20th in risk (`55.81`) with the highest OTIF (`25.53%`), `29.79%` On-Time, and `80.85%` In-Full.
- **Hinglish:** `SUP002` sabse reliable hai kyunki uska risk score sabse kam (`55.81`) aur OTIF sabse zyada (`25.53%`) hai.

### 12. What surprising insight did Contract Tier analysis reveal?
- **Answer:** `Strategic` suppliers averaged a `65.39` risk score and `11.76%` OTIF—performing slightly worse than `Preferred` (`64.93` risk) and `Standard` (`64.60` risk). This highlights weak SLA enforcement on Strategic contracts.
- **Hinglish:** Normally log sochte hain ki `Strategic` suppliers best honge, par data mein unka average risk (`65.39`) `Standard` (`64.60`) se bhi thoda zyada nikla! Matlab Strategic contracts par strict SLA tracking lagani padegi.

### 13. Why do `category_specialty` and `item_category` show different risk rankings?
- **Answer:** `suppliers.category_specialty` reflects a supplier's primary domain (`Components` suppliers average `68.92` risk), whereas `purchase_orders.item_category` tracks what was actually ordered on each PO (`MRO` orders have `68.26` risk and `11.30%` OTIF). Analyzing both gives supplier-level and product-level visibility.
- **Hinglish:** `category_specialty` batata hai ki supplier kis cheez ka specialist hai, jabki `item_category` batata hai ki us specific PO mein kya mangwaya gaya. Dono check karne se supplier problem aur item problem alag-alag dikh jaati hain.

### 14. Why does `run_pipeline.py` NOT run `generate_purchase_orders.py`?
- **Answer:** To protect raw data reproducibility (`Data/Raw/`). Refreshing analytics or reports should re-validate, clean, and re-score existing records without overwriting the underlying raw dataset.
- **Hinglish:** Agar har baar report chalate waqt raw data regenerate karoge toh purana raw data overwrite ho jaayega. Isliye `run_pipeline.py` sirf validate, clean, analyze aur risk score karta hai.

### 15. How do you prevent division-by-zero errors in Python, SQL, and Power BI?
- **Answer:** In Python we use `np.where(denominator > 0, ..., np.nan)`; in Oracle SQL we use `NULLIF(COUNT(...), 0)` and `CASE WHEN delivered_orders = 0 THEN NULL`; in Power BI DAX we use `DIVIDE(numerator, denominator, BLANK())`.
- **Hinglish:** Teeno tools mein safe guards lagaye hain: Python mein `np.where`, SQL mein `NULLIF(..., 0)`, aur Power BI mein `DIVIDE()` — taaki agar kisi supplier ke `0` delivered orders hon toh code crash na ho.

### 16. What checks are inside `validate_data.py`?
- **Answer:** It checks file existence, dataset row counts, missing values per column, duplicate `supplier_id` and `po_id`, foreign key validity (no orphan `supplier_id`), positive `quantity_ordered`, non-negative `quantity_received` and `unit_cost`, and chronological dates (`expected_delivery_date >= order_date`, `actual_delivery_date >= order_date`).
- **Hinglish:** `validate_data.py` pipeline ka gatekeeper hai — duplicate IDs, missing values, galat supplier IDs, negative quantities, aur ulte dates ko pakad kar error raise karta hai agar koi critical galti mile.

### 17. What does `clip(lower=0)` do in `clean_data.py` and `risk_scoring.py`?
- **Answer:** In `clean_data.py`, `(quantity_ordered - quantity_received).clip(lower=0)` sets over-deliveries to `0` shortfall instead of negative shortfall. In `risk_scoring.py`, `.clip(lower=0, upper=15)` bounds `average_delay_days` between `0` and `15`.
- **Hinglish:** `clip()` values ko ek limit ke andar bandh deta hai — jaise agar extra saaman aa gaya toh shortfall negative hone ki jagah `0` rahe, aur delay `0` se `15` din ke beech rahe.

### 18. Why did you use `LEFT JOIN` instead of `INNER JOIN` in SQL?
- **Answer:** A `LEFT JOIN` from `suppliers` ensures all `20` master suppliers appear in performance and risk reports even if a supplier has `0` orders or `0` delivered orders—an `INNER JOIN` would silently hide inactive or undelivered suppliers.
- **Hinglish:** `INNER JOIN` sirf unhi suppliers ko dikhata jinke delivered orders hain. `LEFT JOIN` se saare 20 master suppliers report mein dikhte hain, chahe kisi ke `0` orders hi kyun na hon.

### 19. What is a CTE (`WITH` clause) in Oracle SQL and why use it?
- **Answer:** A Common Table Expression (`CTE`) is a temporary named result set inside a query. We used CTEs (`order_counts`, `delivered_metrics`, `risk_scored`) so intermediate KPIs are computed once cleanly and reused for risk scoring, ranking, and regional summaries—making SQL readable and maintainable.
- **Hinglish:** CTE (`WITH`) ek temporary table jaisa hota hai jo sirf usi query ke andar kaam karta hai. Isse complex risk formula step-by-step clean tareeke se likha ja sakta hai bina nested subqueries ke jaal mein fanse.

### 20. Why does `03_purchase_orders_inserts.sql` use `INSERT ALL ... SELECT 1 FROM dual`?
- **Answer:** In browser-based Oracle FreeSQL, running 1,200 individual `INSERT` statements is slow and can hit session limits. Oracle's `INSERT ALL` loads 100 rows per batch in a single round trip, and `TO_DATE(..., 'YYYY-MM-DD')` guarantees date strings parse regardless of session `NLS_DATE_FORMAT`.
- **Hinglish:** Browser wale Oracle FreeSQL mein 1,200 alag-alag `INSERT` chalane par slow ya timeout ho sakta hai. `INSERT ALL` 100-100 rows ek saath fast load karta hai, aur `TO_DATE` date format error se bachata hai.

### 21. What is the Oracle equivalent of `LIMIT 5` used in your SQL scripts?
- **Answer:** `FETCH FIRST 5 ROWS ONLY` (Oracle 12c+ ANSI syntax), used after `ORDER BY` in `07_high_risk_and_executive_summary.sql` for Top 5 Highest-Risk and Top 5 Most Reliable suppliers.
- **Hinglish:** MySQL/PostgreSQL mein `LIMIT 5` hota hai, par Oracle mein `LIMIT` nahi chalta — wahan `ORDER BY ... FETCH FIRST 5 ROWS ONLY` use karte hain.

### 22. What is the difference between `WHERE` and `ON` filtering in a `LEFT JOIN`?
- **Answer:** Putting `po.actual_delivery_date IS NOT NULL` inside the `LEFT JOIN ... ON` clause filters only the joined `purchase_orders` rows while still keeping every `suppliers` row. Putting it in `WHERE` would convert the `LEFT JOIN` into an `INNER JOIN` and drop suppliers with zero delivered orders.
- **Hinglish:** Yeh classic SQL interview question hai! `LEFT JOIN` ke `ON` mein condition rakhne se supplier row bachi rehti hai bhale hi order null ho. Agar wahi condition `WHERE` mein daaloge toh 0-order wala supplier gayab ho jaayega.

### 23. Explain your Power BI Data Model (Star Schema).
- **Answer:** We use a 2-table Star Schema: `Dim_Supplier_Risk` (1 row per supplier, `1` side) connected to `Fact_Purchase_Orders` (1,200 rows, `*` side) via `supplier_id` with single-direction filtering. This keeps slicer filtering (`Region`, `Contract Tier`, `Risk Category`, `Supplier`, `Item Category`) clean and fast.
- **Hinglish:** Ek Dimension table (`Dim_Supplier_Risk`, 20 rows) aur ek Fact table (`Fact_Purchase_Orders`, 1,200 rows) ko `supplier_id` par `1 -> *` link kiya hai. Isse saare slicers cleanly filter karte hain bina circular relationship ke.

### 24. Why did you write both `[Average Risk Score]` and `[Risk Score (Dynamic)]` in DAX?
- **Answer:** `AVERAGE(Dim_Supplier_Risk[risk_score])` reads the pre-computed supplier risk scores (`64.91`) for instant reconciliation when no item-level slicer is active. `[Risk Score (Dynamic)]` recalculates the 4-component weighted formula directly from `Fact_Purchase_Orders` using `CALCULATE` and `AVERAGEX`, so it updates accurately if a user slices by `Item Category` (e.g., `MRO`).
- **Hinglish:** Static column `Item Category` (`MRO`, `Packaging`) par filter karne se change nahi hota kyunki supplier table mein item category nahi hai. Isliye dynamic DAX measure banaya hai jo `Fact_Purchase_Orders` se live recalculate karta hai!

### 25. What is the difference between `Portfolio OTIF % (14.19%)` and `Avg Supplier OTIF % (14.38%)`?
- **Answer:** Portfolio OTIF (`14.19%`) divides total OTIF orders across all `1,177` delivered orders (weighting larger suppliers more), whereas Average Supplier OTIF (`14.38%`) averages the `20` suppliers equally (`AVERAGEX`). Documenting both prevents confusion between order-level and supplier-level cards.
- **Hinglish:** Portfolio OTIF poore `1,177` orders ko ek saath dekh kar nikalta hai (`14.19%`), jabki Supplier Average har supplier ko equal weight dekar `20` ka mean nikalta hai (`14.38%`). Dono sahi hain, bas context samajhna zaroori hai.

### 26. What are `ROUND` differences you should watch out for between Python and Oracle SQL?
- **Answer:** Python/Pandas uses round-half-to-even (banker's rounding) while Oracle `ROUND()` uses round-half-away-from-zero. On our dataset of `20` suppliers, both produced identical `2`-decimal values (`0` differences).
- **Hinglish:** Python `round()` aur Oracle `ROUND()` mein `.xx5` par kabhi-kabhi 0.01 ka farq aa sakta hai (banker's rounding vs half-up), lekin humare dataset par dono ne exact same values di hain.

### 27. What are the biggest limitations of this project and how would you improve it in v2?
- **Answer:** Limitations include synthetic uniform delays (`0` Low-Risk suppliers), independent `order_status` sampling, single-year (`2025`) scope, and unweighted PO spend. In v2, I would add spend-weighted risk scoring, monthly trend analysis, direct `oracledb` ETL pipelines, and a predictive late-delivery ML model.
- **Hinglish:** Sabse badi limitation yeh hai ki data synthetic aur sirf 2025 ka hai, aur risk score mein PO ki price (`order_value`) ka weight abhi nahi hai. Next version mein spend-weighted risk, multi-year trends, aur ML delay prediction add kar sakte hain.

### 28. Why did you verify `pandas` & `SQL` parity explicitly?
- **Answer:** In real analytics teams, when Python reports and SQL dashboards show different numbers for the same KPI, stakeholders lose trust in the data. Verifying `0` differences across all `20` suppliers guarantees a single source of truth.
- **Hinglish:** Agar Python kuch aur number dikhaye aur SQL dashboard kuch aur, toh management ka data par bharosa toot jaata hai. Parity check karke humne confirm kiya ki Python, SQL, aur Power BI ek hi sach (`single source of truth`) dikhate hain.
