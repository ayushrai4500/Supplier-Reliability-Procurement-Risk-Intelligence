# Methodology & Risk Scoring Framework

## 1. Data Cleaning & Validation Rules

Before computing KPIs, `Python/validate_data.py` and `Python/clean_data.py` verify:
- **Zero duplicate keys:** `supplier_id` (20 unique) and `po_id` (1,200 unique).
- **Referential integrity:** Every `purchase_orders.supplier_id` exists in `suppliers.supplier_id` (0 orphans).
- **Numeric validity:** `quantity_ordered > 0`, `quantity_received >= 0`, `unit_cost >= 0`.
- **Date sanity:** `expected_delivery_date >= order_date`, and where present, `actual_delivery_date >= order_date`.
- **String standardization:** Leading/trailing whitespace stripped across categorical and key fields.

---

## 2. Missing-Data Treatment & Standardized Denominators

Out of `1,200` purchase orders, **`23` orders (`1.92%`) have a missing `actual_delivery_date`**.

**Standardized Rule (Enforced Identically in Python, Oracle SQL, and Power BI):**
1. **Volume & Spend Totals (`total_orders`, `total_ordered_qty`, `total_shortfall_qty`, `total_order_value`):** Calculated across **all `1,200` purchase orders** so total procurement exposure is never undercounted.
2. **Delivery Performance Metrics (`on_time_rate_pct`, `in_full_rate_pct`, `otif_rate_pct`, `average_delay_days`):** Calculated **strictly on delivered orders (`actual_delivery_date IS NOT NULL`, `1,177` orders)** — excluding the 23 orders with missing delivery dates from the denominator.
   - *Why?* Treating an order without a recorded delivery date as "on-time" or "late" would distort delivery reliability, and mixing a 1,200-order denominator for In-Full with a 1,177-order denominator for On-Time/OTIF causes arithmetic inconsistency between OTIF and its components.
3. **Zero-Delivery Safety:** Both Python (`np.where(denom > 0, ..., np.nan)`) and Oracle SQL (`NULLIF(..., 0)` + `CASE WHEN delivered_orders = 0 THEN NULL`) prevent division-by-zero errors if a supplier has zero completed deliveries, assigning `"No Completed Deliveries"` rather than crashing or fabricating `0%` risk.

---

## 3. Core Performance KPI Formulas

For every delivered order (`actual_delivery_date` present and `quantity_received` present):

$$\text{On-Time Flag} = \begin{cases} 1 & \text{if } \text{actual\_delivery\_date} \le \text{expected\_delivery\_date} \\ 0 & \text{otherwise} \end{cases}$$

$$\text{In-Full Flag} = \begin{cases} 1 & \text{if } \text{quantity\_received} \ge \text{quantity\_ordered} \\ 0 & \text{otherwise} \end{cases}$$

$$\text{OTIF Flag} = \text{On-Time Flag} \times \text{In-Full Flag}$$

$$\text{On-Time Delivery Rate (\%)} = \text{ROUND}\left(\frac{\sum \text{On-Time}}{\text{Delivered Orders}} \times 100,\ 2\right)$$

$$\text{In-Full Delivery Rate (\%)} = \text{ROUND}\left(\frac{\sum \text{In-Full}}{\text{Delivered Orders}} \times 100,\ 2\right)$$

$$\text{OTIF Rate (\%)} = \text{ROUND}\left(\frac{\sum \text{OTIF}}{\text{Delivered Orders}} \times 100,\ 2\right)$$

$$\text{Average Delay Days} = \text{ROUND}\left(\text{AVG}(\text{actual\_delivery\_date} - \text{expected\_delivery\_date}),\ 2\right)$$

---

## 4. Weighted Supplier Risk Scoring Formula

The **Supplier Risk Score** is a deterministic, rule-based index on a `0` to `100` scale (not a predictive probability):

$$\text{Risk Score} = 0.40 \times \text{OTIF Failure} + 0.25 \times \text{Late Delivery} + 0.25 \times \text{Incomplete Delivery} + 0.10 \times \text{Delay Score}$$

Where:
- **OTIF Failure Score (40% weight):** $100 - \text{OTIF Rate (\%)}$
- **Late Delivery Score (25% weight):** $100 - \text{On-Time Delivery Rate (\%)}$
- **Incomplete Delivery Score (25% weight):** $100 - \text{In-Full Delivery Rate (\%)}$
- **Delay Score (10% weight):** $\frac{\min(\max(\text{Average Delay Days},\ 0),\ 15)}{15} \times 100$

**Why these weights?**
- **OTIF Failure (40%)** carries the highest weight because an order must be *both* on-time and complete to avoid operational disruption.
- **Late Delivery (25%)** and **Incomplete Delivery (25%)** penalize schedule slippage and quantity shortages equally.
- **Delay Score (10%)** captures *severity* of lateness (capped at `15` days so extreme outliers remain normalized on a `0–100` scale).

---

## 5. Risk Classification & Action Policy

| Risk Score Range | Risk Category | Recommended Action |
|---|---|---|
| `0` to `< 45` | **Low Risk** | Maintain Partnership |
| `45` to `< 70` | **Medium Risk** | Close Monitoring (Watchlist if `65–69.99`) |
| `70` to `100` | **High Risk** | Immediate Corrective Action |
| `NULL` (0 delivered) | **No Completed Deliveries** | Verify Delivery Records |

---

## 6. Cross-Platform Parity Guarantee

To ensure `Python`, `Oracle SQL`, and `Power BI` match down to `0.01`, intermediate supplier percentages (`on_time_rate_pct`, `in_full_rate_pct`, `otif_rate_pct`, `average_delay_days`) are rounded to 2 decimal places first, and the final `risk_score` is rounded to 2 decimal places after weighted summation. Automated parity checks confirmed **0 differences** across all 20 suppliers.
