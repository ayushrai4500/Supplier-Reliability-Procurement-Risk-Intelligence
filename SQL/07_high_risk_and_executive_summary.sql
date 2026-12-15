-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 07: High-Risk Suppliers, Action List & Executive Summary (Oracle SQL)
-- ============================================================================
-- Answers key business questions:
--   * Which suppliers require immediate corrective action (High Risk >= 70)?
--   * Which suppliers are top 5 highest risk vs top 5 most reliable?
--   * What are the overall portfolio executive KPIs?
-- ============================================================================


-- 1. High-Risk & Watchlist Suppliers Requiring Action
WITH order_counts AS (
    SELECT supplier_id, COUNT(po_id) AS total_orders
    FROM purchase_orders
    GROUP BY supplier_id
),
supplier_risk AS (
    SELECT
        s.supplier_id,
        s.supplier_name,
        s.region,
        s.category_specialty,
        s.contract_tier,
        NVL(oc.total_orders, 0) AS total_orders,
        COUNT(po.po_id) AS delivered_orders,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1 ELSE 0 END) / NULLIF(COUNT(po.po_id), 0), 2) AS on_time_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS in_full_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date AND po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS otif_rate_pct,
        ROUND(AVG(po.actual_delivery_date - po.expected_delivery_date), 2) AS average_delay_days
    FROM suppliers s
    LEFT JOIN order_counts oc
        ON s.supplier_id = oc.supplier_id
    LEFT JOIN purchase_orders po
        ON s.supplier_id = po.supplier_id
        AND po.actual_delivery_date IS NOT NULL
    GROUP BY s.supplier_id, s.supplier_name, s.region, s.category_specialty, s.contract_tier, oc.total_orders
),
scored AS (
    SELECT
        sr.*,
        CASE
            WHEN sr.delivered_orders = 0 THEN NULL
            ELSE ROUND(
                (100.0 - sr.otif_rate_pct) * 0.40
                + (100.0 - sr.on_time_rate_pct) * 0.25
                + (100.0 - sr.in_full_rate_pct) * 0.25
                + (LEAST(GREATEST(sr.average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
                2
            )
        END AS risk_score
    FROM supplier_risk sr
)
SELECT
    supplier_id,
    supplier_name,
    region,
    category_specialty,
    contract_tier,
    total_orders,
    delivered_orders,
    on_time_rate_pct,
    in_full_rate_pct,
    otif_rate_pct,
    average_delay_days,
    risk_score,
    CASE
        WHEN risk_score >= 70 THEN 'High Risk - Immediate Corrective Action'
        ELSE 'High-Medium Watchlist (65-70) - Escalate Review'
    END AS intervention_status
FROM scored
WHERE risk_score >= 65
ORDER BY risk_score DESC;


-- 2. Top 5 Highest-Risk Suppliers (Oracle 12c+ FETCH FIRST syntax)
WITH supplier_risk AS (
    SELECT
        s.supplier_id,
        s.supplier_name,
        s.region,
        s.contract_tier,
        COUNT(po.po_id) AS delivered_orders,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1 ELSE 0 END) / NULLIF(COUNT(po.po_id), 0), 2) AS on_time_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS in_full_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date AND po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS otif_rate_pct,
        ROUND(AVG(po.actual_delivery_date - po.expected_delivery_date), 2) AS average_delay_days
    FROM suppliers s
    LEFT JOIN purchase_orders po
        ON s.supplier_id = po.supplier_id
        AND po.actual_delivery_date IS NOT NULL
    GROUP BY s.supplier_id, s.supplier_name, s.region, s.contract_tier
)
SELECT
    supplier_id,
    supplier_name,
    region,
    contract_tier,
    otif_rate_pct,
    on_time_rate_pct,
    in_full_rate_pct,
    average_delay_days,
    ROUND(
        (100.0 - otif_rate_pct) * 0.40
        + (100.0 - on_time_rate_pct) * 0.25
        + (100.0 - in_full_rate_pct) * 0.25
        + (LEAST(GREATEST(average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
        2
    ) AS risk_score
FROM supplier_risk
WHERE delivered_orders > 0
ORDER BY risk_score DESC
FETCH FIRST 5 ROWS ONLY;


-- 3. Top 5 Most Reliable Suppliers (Lowest Risk / Highest OTIF)
WITH supplier_risk AS (
    SELECT
        s.supplier_id,
        s.supplier_name,
        s.region,
        s.contract_tier,
        COUNT(po.po_id) AS delivered_orders,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1 ELSE 0 END) / NULLIF(COUNT(po.po_id), 0), 2) AS on_time_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS in_full_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date AND po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS otif_rate_pct,
        ROUND(AVG(po.actual_delivery_date - po.expected_delivery_date), 2) AS average_delay_days
    FROM suppliers s
    LEFT JOIN purchase_orders po
        ON s.supplier_id = po.supplier_id
        AND po.actual_delivery_date IS NOT NULL
    GROUP BY s.supplier_id, s.supplier_name, s.region, s.contract_tier
)
SELECT
    supplier_id,
    supplier_name,
    region,
    contract_tier,
    otif_rate_pct,
    on_time_rate_pct,
    in_full_rate_pct,
    average_delay_days,
    ROUND(
        (100.0 - otif_rate_pct) * 0.40
        + (100.0 - on_time_rate_pct) * 0.25
        + (100.0 - in_full_rate_pct) * 0.25
        + (LEAST(GREATEST(average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
        2
    ) AS risk_score
FROM supplier_risk
WHERE delivered_orders > 0
ORDER BY risk_score ASC, otif_rate_pct DESC
FETCH FIRST 5 ROWS ONLY;


-- 4. Executive Summary KPIs (Portfolio Overview)
WITH supplier_risk AS (
    SELECT
        s.supplier_id,
        COUNT(po.po_id) AS delivered_orders,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1 ELSE 0 END) / NULLIF(COUNT(po.po_id), 0), 2) AS on_time_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS in_full_rate_pct,
        ROUND(100.0 * SUM(CASE WHEN po.actual_delivery_date <= po.expected_delivery_date AND po.quantity_received >= po.quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN po.quantity_received IS NOT NULL THEN 1 END), 0), 2) AS otif_rate_pct,
        ROUND(AVG(po.actual_delivery_date - po.expected_delivery_date), 2) AS average_delay_days
    FROM suppliers s
    LEFT JOIN purchase_orders po
        ON s.supplier_id = po.supplier_id
        AND po.actual_delivery_date IS NOT NULL
    GROUP BY s.supplier_id
),
scored AS (
    SELECT
        sr.*,
        CASE
            WHEN sr.delivered_orders = 0 THEN NULL
            ELSE ROUND(
                (100.0 - sr.otif_rate_pct) * 0.40
                + (100.0 - sr.on_time_rate_pct) * 0.25
                + (100.0 - sr.in_full_rate_pct) * 0.25
                + (LEAST(GREATEST(sr.average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
                2
            )
        END AS risk_score
    FROM supplier_risk sr
),
po_summary AS (
    SELECT
        COUNT(*) AS total_purchase_orders,
        COUNT(actual_delivery_date) AS delivered_orders,
        COUNT(*) - COUNT(actual_delivery_date) AS missing_delivery_orders,
        ROUND(100.0 * SUM(CASE WHEN actual_delivery_date IS NOT NULL AND actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END) / NULLIF(COUNT(actual_delivery_date), 0), 2) AS portfolio_on_time_pct,
        ROUND(100.0 * SUM(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received >= quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received IS NOT NULL THEN 1 END), 0), 2) AS portfolio_in_full_pct,
        ROUND(100.0 * SUM(CASE WHEN actual_delivery_date IS NOT NULL AND actual_delivery_date <= expected_delivery_date AND quantity_received >= quantity_ordered THEN 1 ELSE 0 END) / NULLIF(COUNT(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received IS NOT NULL THEN 1 END), 0), 2) AS portfolio_otif_pct,
        ROUND(AVG(CASE WHEN actual_delivery_date IS NOT NULL THEN actual_delivery_date - expected_delivery_date END), 2) AS portfolio_avg_delay_days,
        SUM(GREATEST(quantity_ordered - NVL(quantity_received, 0), 0)) AS total_shortfall_units,
        ROUND(SUM(quantity_ordered * unit_cost), 2) AS total_procurement_spend
    FROM purchase_orders
)
SELECT
    (SELECT COUNT(*) FROM scored) AS total_suppliers,
    (SELECT SUM(CASE WHEN risk_score >= 70 THEN 1 ELSE 0 END) FROM scored) AS high_risk_suppliers,
    (SELECT SUM(CASE WHEN risk_score >= 45 AND risk_score < 70 THEN 1 ELSE 0 END) FROM scored) AS medium_risk_suppliers,
    (SELECT SUM(CASE WHEN risk_score < 45 THEN 1 ELSE 0 END) FROM scored) AS low_risk_suppliers,
    (SELECT ROUND(AVG(risk_score), 2) FROM scored) AS avg_supplier_risk_score,
    (SELECT ROUND(AVG(on_time_rate_pct), 2) FROM scored) AS avg_supplier_on_time_pct,
    (SELECT ROUND(AVG(in_full_rate_pct), 2) FROM scored) AS avg_supplier_in_full_pct,
    (SELECT ROUND(AVG(otif_rate_pct), 2) FROM scored) AS avg_supplier_otif_pct,
    ps.total_purchase_orders,
    ps.delivered_orders,
    ps.missing_delivery_orders,
    ps.portfolio_on_time_pct,
    ps.portfolio_in_full_pct,
    ps.portfolio_otif_pct,
    ps.portfolio_avg_delay_days,
    ps.total_shortfall_units,
    ps.total_procurement_spend
FROM po_summary ps;
