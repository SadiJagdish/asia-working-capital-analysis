-- Duplicate primary keys should return zero rows.
SELECT invoice_no, COUNT(*) AS row_count
FROM ar_detail
GROUP BY invoice_no
HAVING COUNT(*) > 1;

SELECT supplier_invoice_no, COUNT(*) AS row_count
FROM ap_detail
GROUP BY supplier_invoice_no
HAVING COUNT(*) > 1;

SELECT stock_code, COUNT(*) AS row_count
FROM inventory_detail
GROUP BY stock_code
HAVING COUNT(*) > 1;

-- Financial controls.
SELECT 'AR negative balances' AS check_name, COUNT(*) AS exceptions
FROM ar_detail WHERE open_amount_hkd < -0.01
UNION ALL
SELECT 'AP negative balances', COUNT(*) FROM ap_detail WHERE open_amount_hkd < -0.01
UNION ALL
SELECT 'Inventory negative quantity', COUNT(*) FROM inventory_detail WHERE quantity_on_hand < 0
UNION ALL
SELECT 'Due date before invoice date', COUNT(*) FROM ar_detail WHERE due_date < invoice_date;

-- Reconciliation: these totals should tie to the management summary.
SELECT
    ROUND(SUM(open_amount_hkd), 2) AS open_ar_hkd,
    ROUND(SUM(invoice_amount_hkd), 2) AS lifetime_invoice_value_hkd
FROM ar_detail;

SELECT ROUND(SUM(open_amount_hkd), 2) AS open_ap_hkd FROM ap_detail;
SELECT ROUND(SUM(inventory_value_hkd), 2) AS inventory_hkd FROM inventory_detail;
