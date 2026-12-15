-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 01: Create Core Tables and Integrity Constraints (Oracle SQL)
-- ============================================================================
-- Note: Run this script once in Oracle FreeSQL on a clean schema.
-- Dataset is 100% synthetic (simulated 2025 procurement data).
-- ============================================================================

-- =====================================
-- 1. SUPPLIERS MASTER TABLE
-- =====================================

CREATE TABLE suppliers (
    supplier_id        VARCHAR2(10)  PRIMARY KEY,
    supplier_name      VARCHAR2(100) NOT NULL,
    region             VARCHAR2(30)  NOT NULL,
    category_specialty VARCHAR2(50)  NOT NULL,
    contract_tier      VARCHAR2(30)  NOT NULL
);


-- =====================================
-- 2. PURCHASE ORDERS TRANSACTION TABLE
-- =====================================

CREATE TABLE purchase_orders (
    po_id                  VARCHAR2(10) PRIMARY KEY,
    supplier_id            VARCHAR2(10) NOT NULL,
    order_date             DATE         NOT NULL,
    expected_delivery_date DATE         NOT NULL,
    actual_delivery_date   DATE,
    quantity_ordered       NUMBER(10)   NOT NULL,
    quantity_received      NUMBER(10),
    unit_cost              NUMBER(10,2) NOT NULL,
    order_status           VARCHAR2(30) NOT NULL,
    item_category          VARCHAR2(50) NOT NULL,

    CONSTRAINT fk_po_supplier
        FOREIGN KEY (supplier_id)
        REFERENCES suppliers(supplier_id),

    CONSTRAINT chk_quantity_ordered
        CHECK (quantity_ordered > 0),

    CONSTRAINT chk_quantity_received
        CHECK (quantity_received >= 0),

    CONSTRAINT chk_unit_cost
        CHECK (unit_cost >= 0),

    CONSTRAINT chk_expected_after_order
        CHECK (expected_delivery_date >= order_date)
);


-- =====================================
-- 3. SCHEMA VERIFICATION (OPTIONAL)
-- =====================================

SELECT table_name
FROM user_tables
WHERE table_name IN ('SUPPLIERS', 'PURCHASE_ORDERS')
ORDER BY table_name;
