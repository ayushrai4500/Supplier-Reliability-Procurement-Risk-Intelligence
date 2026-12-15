-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 04: Data Verification & Supplier Performance Analysis (Oracle SQL)
-- ============================================================================
-- Methodology Rule:
--   * total_orders counts all purchase orders per supplier (1,200 total).
--   * Delivery performance rates (On-Time %, In-Full %, OTIF %, Avg Delay)
--     exclude orders with missing actual_delivery_date (23 records) from the
--     delivered-order denominator (1,177 delivered orders), matching Python.
--   * NULLIF(..., 0) ensures safe division without divide-by-zero errors.
-- ============================================================================


-- 0. Data Load & Integrity Verification
SELECT
    (SELECT COUNT(*) FROM suppliers) AS total_suppliers,
    (SELECT COUNT(*) FROM purchase_orders) AS total_purchase_orders,
    (SELECT COUNT(*) FROM purchase_orders WHERE actual_delivery_date IS NOT NULL) AS delivered_orders,
    (SELECT COUNT(*) FROM purchase_orders WHERE actual_delivery_date IS NULL) AS missing_delivery_date_orders,
    (SELECT COUNT(*) FROM purchase_orders po
     WHERE NOT EXISTS (SELECT 1 FROM suppliers s WHERE s.supplier_id = po.supplier_id)) AS orphan_orders
FROM dual;


-- 1. Total vs Delivered Orders per Supplier
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    s.category_specialty,
    s.contract_tier,
    COUNT(po.po_id) AS total_orders,
    COUNT(po.actual_delivery_date) AS delivered_orders,
    COUNT(po.po_id) - COUNT(po.actual_delivery_date) AS missing_delivery_orders
FROM suppliers s
LEFT JOIN purchase_orders po
    ON s.supplier_id = po.supplier_id
GROUP BY
    s.supplier_id,
    s.supplier_name,
    s.region,
    s.category_specialty,
    s.contract_tier
ORDER BY
    total_orders DESC,
    s.supplier_id;


-- 2. On-Time Delivery Rate per Supplier (Delivered Orders Only)
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    COUNT(po.po_id) AS delivered_orders,
    SUM(
        CASE
            WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1
            ELSE 0
        END
    ) AS on_time_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN po.actual_delivery_date <= po.expected_delivery_date THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(po.po_id), 0),
        2
    ) AS on_time_rate_pct
FROM suppliers s
LEFT JOIN purchase_orders po
    ON s.supplier_id = po.supplier_id
    AND po.actual_delivery_date IS NOT NULL
GROUP BY
    s.supplier_id,
    s.supplier_name,
    s.region
ORDER BY
    on_time_rate_pct DESC NULLS LAST,
    s.supplier_id;


-- 3. In-Full Delivery Rate per Supplier (Delivered Orders Only — Standardized Denominator)
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    COUNT(po.po_id) AS delivered_orders,
    SUM(
        CASE
            WHEN po.quantity_received >= po.quantity_ordered THEN 1
            ELSE 0
        END
    ) AS in_full_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN po.quantity_received >= po.quantity_ordered THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(po.po_id), 0),
        2
    ) AS in_full_rate_pct
FROM suppliers s
LEFT JOIN purchase_orders po
    ON s.supplier_id = po.supplier_id
    AND po.actual_delivery_date IS NOT NULL
    AND po.quantity_received IS NOT NULL
GROUP BY
    s.supplier_id,
    s.supplier_name,
    s.region
ORDER BY
    in_full_rate_pct DESC NULLS LAST,
    s.supplier_id;


-- 4. OTIF Rate per Supplier (Delivered Orders Only)
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    COUNT(po.po_id) AS delivered_orders,
    SUM(
        CASE
            WHEN po.actual_delivery_date <= po.expected_delivery_date
             AND po.quantity_received >= po.quantity_ordered
            THEN 1
            ELSE 0
        END
    ) AS otif_orders,
    ROUND(
        100.0 * SUM(
            CASE
                WHEN po.actual_delivery_date <= po.expected_delivery_date
                 AND po.quantity_received >= po.quantity_ordered
                THEN 1
                ELSE 0
            END
        ) / NULLIF(COUNT(po.po_id), 0),
        2
    ) AS otif_rate_pct
FROM suppliers s
LEFT JOIN purchase_orders po
    ON s.supplier_id = po.supplier_id
    AND po.actual_delivery_date IS NOT NULL
    AND po.quantity_received IS NOT NULL
GROUP BY
    s.supplier_id,
    s.supplier_name,
    s.region
ORDER BY
    otif_rate_pct DESC NULLS LAST,
    s.supplier_id;


-- 5. Average Delivery Delay per Supplier (Delivered Orders Only)
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    COUNT(po.po_id) AS delivered_orders,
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
    s.region
ORDER BY
    average_delay_days DESC NULLS LAST,
    s.supplier_id;


-- 6. Unified Supplier Performance Summary (All KPIs Combined)
WITH order_totals AS (
    SELECT
        supplier_id,
        COUNT(po_id) AS total_orders,
        SUM(quantity_ordered) AS total_ordered_qty,
        SUM(NVL(quantity_received, 0)) AS total_received_qty,
        SUM(GREATEST(quantity_ordered - NVL(quantity_received, 0), 0)) AS total_shortfall_qty,
        ROUND(SUM(quantity_ordered * unit_cost), 2) AS total_order_value
    FROM purchase_orders
    GROUP BY supplier_id
),
delivered_kpis AS (
    SELECT
        supplier_id,
        COUNT(po_id) AS delivered_orders,
        SUM(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END) AS on_time_orders,
        SUM(CASE WHEN quantity_received >= quantity_ordered THEN 1 ELSE 0 END) AS in_full_orders,
        SUM(
            CASE
                WHEN actual_delivery_date <= expected_delivery_date
                 AND quantity_received >= quantity_ordered
                THEN 1 ELSE 0
            END
        ) AS otif_orders,
        ROUND(
            100.0 * SUM(CASE WHEN actual_delivery_date <= expected_delivery_date THEN 1 ELSE 0 END)
            / NULLIF(COUNT(po_id), 0),
            2
        ) AS on_time_rate_pct,
        ROUND(
            100.0 * SUM(CASE WHEN quantity_received >= quantity_ordered THEN 1 ELSE 0 END)
            / NULLIF(COUNT(CASE WHEN quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS in_full_rate_pct,
        ROUND(
            100.0 * SUM(
                CASE
                    WHEN actual_delivery_date <= expected_delivery_date
                     AND quantity_received >= quantity_ordered
                    THEN 1 ELSE 0
                END
            ) / NULLIF(COUNT(CASE WHEN quantity_received IS NOT NULL THEN 1 END), 0),
            2
        ) AS otif_rate_pct,
        ROUND(AVG(actual_delivery_date - expected_delivery_date), 2) AS average_delay_days
    FROM purchase_orders
    WHERE actual_delivery_date IS NOT NULL
    GROUP BY supplier_id
)
SELECT
    s.supplier_id,
    s.supplier_name,
    s.region,
    s.category_specialty,
    s.contract_tier,
    NVL(ot.total_orders, 0) AS total_orders,
    NVL(dk.delivered_orders, 0) AS delivered_orders,
    NVL(ot.total_orders, 0) - NVL(dk.delivered_orders, 0) AS missing_delivery_orders,
    NVL(dk.on_time_orders, 0) AS on_time_orders,
    NVL(dk.in_full_orders, 0) AS in_full_orders,
    NVL(dk.otif_orders, 0) AS otif_orders,
    dk.on_time_rate_pct,
    dk.in_full_rate_pct,
    dk.otif_rate_pct,
    dk.average_delay_days,
    NVL(ot.total_ordered_qty, 0) AS total_ordered_qty,
    NVL(ot.total_received_qty, 0) AS total_received_qty,
    NVL(ot.total_shortfall_qty, 0) AS total_shortfall_qty,
    NVL(ot.total_order_value, 0) AS total_order_value
FROM suppliers s
LEFT JOIN order_totals ot
    ON s.supplier_id = ot.supplier_id
LEFT JOIN delivered_kpis dk
    ON s.supplier_id = dk.supplier_id
ORDER BY
    dk.otif_rate_pct DESC NULLS LAST,
    s.supplier_id;
