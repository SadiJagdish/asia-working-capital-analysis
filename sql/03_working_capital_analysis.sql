-- 1. Country working-capital scorecard.
SELECT
    country,
    ROUND(sales_ttm_hkd, 0) AS sales_ttm_hkd,
    ROUND(open_ar_hkd, 0) AS open_ar_hkd,
    ROUND(open_ap_hkd, 0) AS open_ap_hkd,
    ROUND(inventory_hkd, 0) AS inventory_hkd,
    ROUND(dso_days, 1) AS dso_days,
    ROUND(dpo_days, 1) AS dpo_days,
    ROUND(dio_days, 1) AS dio_days,
    ROUND(cash_conversion_cycle_days, 1) AS ccc_days
FROM country_analysis
ORDER BY cash_conversion_cycle_days DESC;

-- 2. Largest overdue customers. This is the first collections worklist.
SELECT
    customer_id,
    customer_name,
    country,
    risk_category,
    ROUND(overdue_ar_hkd, 0) AS overdue_ar_hkd,
    ROUND(avg_days_overdue_weighted, 1) AS weighted_days_overdue
FROM customer_analysis
WHERE overdue_ar_hkd > 0
ORDER BY overdue_ar_hkd DESC
LIMIT 15;

-- 3. Aging mix by market.
SELECT
    country,
    aging_bucket,
    ROUND(SUM(open_amount_hkd), 0) AS open_ar_hkd,
    ROUND(100.0 * SUM(open_amount_hkd) / SUM(SUM(open_amount_hkd)) OVER (PARTITION BY country), 1) AS pct_of_country_ar
FROM ar_detail
WHERE open_amount_hkd > 0
GROUP BY country, aging_bucket
ORDER BY country,
    CASE aging_bucket
        WHEN 'Current' THEN 1 WHEN '1-30' THEN 2 WHEN '31-60' THEN 3
        WHEN '61-90' THEN 4 WHEN '91-180' THEN 5 WHEN '180+' THEN 6 ELSE 7 END;

-- 4. High-risk accounts with material balances.
SELECT
    customer_name,
    country,
    ROUND(open_ar_hkd, 0) AS open_ar_hkd,
    ROUND(overdue_ar_hkd, 0) AS overdue_ar_hkd,
    ROUND(avg_days_overdue_weighted, 1) AS weighted_days_overdue
FROM customer_analysis
WHERE risk_category = 'High' AND open_ar_hkd > 250000
ORDER BY overdue_ar_hkd DESC;

-- 5. Inventory that deserves a management review.
SELECT
    stock_code,
    item_description,
    country,
    category,
    inventory_age_days,
    ROUND(inventory_value_hkd, 0) AS inventory_value_hkd
FROM inventory_detail
WHERE inventory_age_days > 180
ORDER BY inventory_value_hkd DESC
LIMIT 25;

-- 6. Early payment leakage by supplier.
SELECT
    supplier_name,
    country AS supplier_country,
    payment_terms_days,
    ROUND(invoice_value_hkd, 0) AS invoice_value_hkd,
    ROUND(open_ap_hkd, 0) AS open_ap_hkd,
    ROUND(100 * early_payment_rate, 1) AS early_payment_rate_pct
FROM supplier_analysis
WHERE early_payment_rate > 0.35
ORDER BY early_payment_rate DESC, invoice_value_hkd DESC;
