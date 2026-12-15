-- ============================================================================
-- SUPPLIER RELIABILITY & PROCUREMENT RISK INTELLIGENCE
-- Script 01b: Insert 20 Synthetic Supplier Master Records (Oracle SQL)
-- ============================================================================
-- Run this script after 01_create_tables.sql and BEFORE 03_purchase_orders_inserts.sql.
-- Note: If suppliers are already loaded in Oracle FreeSQL, skip the INSERT ALL
-- block and run only the verification query at the bottom.
-- ============================================================================

INSERT ALL
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP001', 'Supplier 01', 'North',   'Electronics',   'Strategic')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP002', 'Supplier 02', 'South',   'Packaging',     'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP003', 'Supplier 03', 'East',    'Raw Materials', 'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP004', 'Supplier 04', 'West',    'Components',    'Strategic')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP005', 'Supplier 05', 'Central', 'MRO',           'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP006', 'Supplier 06', 'North',   'Packaging',     'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP007', 'Supplier 07', 'South',   'Electronics',   'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP008', 'Supplier 08', 'East',    'Components',    'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP009', 'Supplier 09', 'West',    'Raw Materials', 'Strategic')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP010', 'Supplier 10', 'Central', 'MRO',           'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP011', 'Supplier 11', 'North',   'Components',    'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP012', 'Supplier 12', 'South',   'Raw Materials', 'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP013', 'Supplier 13', 'East',    'Electronics',   'Strategic')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP014', 'Supplier 14', 'West',    'Packaging',     'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP015', 'Supplier 15', 'Central', 'Components',    'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP016', 'Supplier 16', 'North',   'MRO',           'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP017', 'Supplier 17', 'South',   'Packaging',     'Strategic')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP018', 'Supplier 18', 'East',    'Raw Materials', 'Preferred')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP019', 'Supplier 19', 'West',    'Electronics',   'Standard')
    INTO suppliers (supplier_id, supplier_name, region, category_specialty, contract_tier) VALUES ('SUP020', 'Supplier 20', 'Central', 'MRO',           'Preferred')
SELECT 1 FROM dual;

COMMIT;


-- =====================================
-- VERIFICATION QUERY
-- =====================================

SELECT COUNT(*) AS total_suppliers
FROM suppliers;
