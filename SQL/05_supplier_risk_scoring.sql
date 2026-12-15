-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 05: Weighted Supplier Risk Scoring & Classification (Oracle SQL)
-- ============================================================================
-- Weighted Risk Formula (0 to 100 scale, rule-based):
--   * OTIF Failure Score (40%)       = 100 - OTIF Rate %
--   * Late Delivery Score (25%)      = 100 - On-Time Rate %
--   * Incomplete Delivery Score (25%)= 100 - In-Full Rate %
--   * Delay Score (10%)              = LEAST(GREATEST(Avg Delay Days, 0), 15) / 15 * 100
--
-- Risk Categories:
--   * 0 to < 45  : Low Risk
--   * 45 to < 70 : Medium Risk
--   * 70 to 100  : High Risk
--   * NULL       : No Completed Deliveries
-- ============================================================================

WITH order_counts AS (
    SELECT
        supplier_id,
        COUNT(po_id) AS total_orders
    FROM purchase_orders
    GROUP BY supplier_id
),
delivered_metrics AS (
    SELECT
        s.supplier_id,
        s.supplier_name,
        s.region,
        s.category_specialty,
        s.contract_tier,
        COUNT(po.po_id) AS delivered_orders,

        ROUND(
            100.0 * SUM(
                CASE
                    WHEN po.actual_delivery_date <= po.expected_delivery_date
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(po.po_id), 0),
            2
        ) AS on_time_rate_pct,

        ROUND(
            100.0 * SUM(
                CASE
                    WHEN po.quantity_received >= po.quantity_ordered
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS in_full_rate_pct,

        ROUND(
            100.0 * SUM(
                CASE
                    WHEN po.actual_delivery_date <= po.expected_delivery_date
                     AND po.quantity_received >= po.quantity_ordered
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS otif_rate_pct,

        ROUND(
            AVG(po.actual_delivery_date - po.expected_delivery_date),
            2
        ) AS average_delay_days
    FROM suppliers s
    LEFT JOIN purchase_orders po
        ON s.supplier_id = po.supplier_id
        AND po.actual_delivery_date IS NOT NULL
    GROUP BY
        s.supplier_id,
        s.supplier_name,
        s.region,
        s.category_specialty,
        s.contract_tier
),
risk_scored AS (
    SELECT
        dm.supplier_id,
        dm.supplier_name,
        dm.region,
        dm.category_specialty,
        dm.contract_tier,
        NVL(oc.total_orders, 0) AS total_orders,
        dm.delivered_orders,
        NVL(oc.total_orders, 0) - dm.delivered_orders AS missing_delivery_orders,
        dm.on_time_rate_pct,
        dm.in_full_rate_pct,
        dm.otif_rate_pct,
        dm.average_delay_days,

        ROUND(100.0 - dm.otif_rate_pct, 2) AS otif_failure_risk,
        ROUND(100.0 - dm.on_time_rate_pct, 2) AS late_delivery_risk,
        ROUND(100.0 - dm.in_full_rate_pct, 2) AS incomplete_delivery_risk,
        ROUND(
            LEAST(GREATEST(dm.average_delay_days, 0), 15) / 15.0 * 100.0,
            2
        ) AS delay_risk,

        CASE
            WHEN dm.delivered_orders = 0 THEN NULL
            ELSE ROUND(
                (100.0 - dm.otif_rate_pct) * 0.40
                + (100.0 - dm.on_time_rate_pct) * 0.25
                + (100.0 - dm.in_full_rate_pct) * 0.25
                + (LEAST(GREATEST(dm.average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
                2
            )
        END AS risk_score
    FROM delivered_metrics dm
    LEFT JOIN order_counts oc
        ON dm.supplier_id = oc.supplier_id
)
SELECT
    ROW_NUMBER() OVER (
        ORDER BY risk_score DESC NULLS LAST, otif_rate_pct ASC NULLS LAST, supplier_id ASC
    ) AS risk_rank,
    supplier_id,
    supplier_name,
    region,
    category_specialty,
    contract_tier,
    total_orders,
    delivered_orders,
    missing_delivery_orders,
    on_time_rate_pct,
    in_full_rate_pct,
    otif_rate_pct,
    average_delay_days,
    otif_failure_risk,
    late_delivery_risk,
    incomplete_delivery_risk,
    delay_risk,
    risk_score,
    CASE
        WHEN risk_score IS NULL THEN 'No Completed Deliveries'
        WHEN risk_score >= 70   THEN 'High Risk'
        WHEN risk_score >= 45   THEN 'Medium Risk'
        ELSE 'Low Risk'
    END AS risk_category,
    CASE
        WHEN risk_score IS NULL THEN 'Verify Delivery Records'
        WHEN risk_score >= 70   THEN 'Immediate Corrective Action'
        WHEN risk_score >= 45   THEN 'Close Monitoring'
        ELSE 'Maintain Partnership'
    END AS action_priority
FROM risk_scored
ORDER BY
    risk_score DESC NULLS LAST,
    otif_rate_pct ASC NULLS LAST,
    supplier_id ASC;
