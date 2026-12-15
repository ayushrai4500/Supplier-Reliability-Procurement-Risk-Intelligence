-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 06: Regional, Category, and Contract-Tier Risk Analysis (Oracle SQL)
-- ============================================================================
-- Uses CTEs to compute standardized supplier risk scores first, then aggregates
-- across Region, Supplier Category Specialty, PO Item Category, and Contract Tier.
-- ============================================================================


-- 1. Regional Risk Analysis (Supplier Master Region)
WITH order_counts AS (
    SELECT supplier_id, COUNT(po_id) AS total_orders
    FROM purchase_orders
    GROUP BY supplier_id
),
supplier_risk AS (
    SELECT
        s.supplier_id,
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
    GROUP BY s.supplier_id, s.region, s.category_specialty, s.contract_tier, oc.total_orders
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
    region,
    COUNT(supplier_id) AS supplier_count,
    SUM(CASE WHEN risk_score >= 70 THEN 1 ELSE 0 END) AS high_risk_suppliers,
    SUM(CASE WHEN risk_score >= 45 AND risk_score < 70 THEN 1 ELSE 0 END) AS medium_risk_suppliers,
    SUM(CASE WHEN risk_score < 45 THEN 1 ELSE 0 END) AS low_risk_suppliers,
    SUM(total_orders) AS total_orders,
    SUM(delivered_orders) AS delivered_orders,
    ROUND(AVG(on_time_rate_pct), 2) AS avg_on_time_rate_pct,
    ROUND(AVG(in_full_rate_pct), 2) AS avg_in_full_rate_pct,
    ROUND(AVG(otif_rate_pct), 2) AS avg_otif_rate_pct,
    ROUND(AVG(average_delay_days), 2) AS avg_delay_days,
    ROUND(AVG(risk_score), 2) AS avg_risk_score,
    MAX(risk_score) AS max_risk_score
FROM scored
GROUP BY region
ORDER BY avg_risk_score DESC NULLS LAST;


-- 2. Supplier Category Specialty Risk Analysis
WITH order_counts AS (
    SELECT supplier_id, COUNT(po_id) AS total_orders
    FROM purchase_orders
    GROUP BY supplier_id
),
supplier_risk AS (
    SELECT
        s.supplier_id,
        s.category_specialty,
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
    GROUP BY s.supplier_id, s.category_specialty, oc.total_orders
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
    category_specialty,
    COUNT(supplier_id) AS supplier_count,
    SUM(CASE WHEN risk_score >= 70 THEN 1 ELSE 0 END) AS high_risk_suppliers,
    SUM(CASE WHEN risk_score >= 45 AND risk_score < 70 THEN 1 ELSE 0 END) AS medium_risk_suppliers,
    SUM(CASE WHEN risk_score < 45 THEN 1 ELSE 0 END) AS low_risk_suppliers,
    SUM(total_orders) AS total_orders,
    SUM(delivered_orders) AS delivered_orders,
    ROUND(AVG(on_time_rate_pct), 2) AS avg_on_time_rate_pct,
    ROUND(AVG(in_full_rate_pct), 2) AS avg_in_full_rate_pct,
    ROUND(AVG(otif_rate_pct), 2) AS avg_otif_rate_pct,
    ROUND(AVG(average_delay_days), 2) AS avg_delay_days,
    ROUND(AVG(risk_score), 2) AS avg_risk_score,
    MAX(risk_score) AS max_risk_score
FROM scored
GROUP BY category_specialty
ORDER BY avg_risk_score DESC NULLS LAST;


-- 3. Purchase Order Item-Category Performance & Risk Analysis
WITH item_cat_metrics AS (
    SELECT
        item_category,
        COUNT(po_id) AS total_orders,
        COUNT(actual_delivery_date) AS delivered_orders,
        ROUND(
            100.0 * SUM(CASE WHEN actual_delivery_date IS NOT NULL AND actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END)
            / NULLIF(COUNT(actual_delivery_date), 0),
            2
        ) AS on_time_rate_pct,
        ROUND(
            100.0 * SUM(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received >= quantity_ordered THEN 1 ELSE 0 END)
            / NULLIF(COUNT(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS in_full_rate_pct,
        ROUND(
            100.0 * SUM(
                CASE
                    WHEN actual_delivery_date IS NOT NULL
                     AND actual_delivery_date <= expected_delivery_date
                     AND quantity_received >= quantity_ordered
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(CASE WHEN actual_delivery_date IS NOT NULL AND quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS otif_rate_pct,
        ROUND(AVG(CASE WHEN actual_delivery_date IS NOT NULL THEN actual_delivery_date - expected_delivery_date END), 2) AS average_delay_days,
        SUM(GREATEST(quantity_ordered - NVL(quantity_received, 0), 0)) AS total_shortfall_qty,
        ROUND(SUM(quantity_ordered * unit_cost), 2) AS total_order_value
    FROM purchase_orders
    GROUP BY item_category
)
SELECT
    item_category,
    total_orders,
    delivered_orders,
    on_time_rate_pct,
    in_full_rate_pct,
    otif_rate_pct,
    average_delay_days,
    total_shortfall_qty,
    total_order_value,
    ROUND(
        (100.0 - otif_rate_pct) * 0.40
        + (100.0 - on_time_rate_pct) * 0.25
        + (100.0 - in_full_rate_pct) * 0.25
        + (LEAST(GREATEST(average_delay_days, 0), 15) / 15.0 * 100.0) * 0.10,
        2
    ) AS category_risk_score
FROM item_cat_metrics
ORDER BY category_risk_score DESC;


-- 4. Contract-Tier Risk Analysis (Strategic vs Preferred vs Standard)
WITH order_counts AS (
    SELECT supplier_id, COUNT(po_id) AS total_orders
    FROM purchase_orders
    GROUP BY supplier_id
),
supplier_risk AS (
    SELECT
        s.supplier_id,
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
    GROUP BY s.supplier_id, s.contract_tier, oc.total_orders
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
    contract_tier,
    COUNT(supplier_id) AS supplier_count,
    SUM(CASE WHEN risk_score >= 70 THEN 1 ELSE 0 END) AS high_risk_suppliers,
    SUM(CASE WHEN risk_score >= 45 AND risk_score < 70 THEN 1 ELSE 0 END) AS medium_risk_suppliers,
    SUM(CASE WHEN risk_score < 45 THEN 1 ELSE 0 END) AS low_risk_suppliers,
    SUM(total_orders) AS total_orders,
    SUM(delivered_orders) AS delivered_orders,
    ROUND(AVG(otif_rate_pct), 2) AS avg_otif_rate_pct,
    ROUND(AVG(risk_score), 2) AS avg_risk_score
FROM scored
GROUP BY contract_tier
ORDER BY avg_risk_score DESC NULLS LAST;
