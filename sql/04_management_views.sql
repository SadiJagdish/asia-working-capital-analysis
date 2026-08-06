DROP VIEW IF EXISTS vw_country_scorecard;
CREATE VIEW vw_country_scorecard AS
SELECT
    country,
    sales_ttm_hkd,
    open_ar_hkd,
    open_ap_hkd,
    inventory_hkd,
    dso_days,
    dpo_days,
    dio_days,
    cash_conversion_cycle_days,
    open_ar_hkd + inventory_hkd - open_ap_hkd AS net_working_capital_hkd
FROM country_analysis;

DROP VIEW IF EXISTS vw_collection_priority;
CREATE VIEW vw_collection_priority AS
SELECT
    customer_id,
    customer_name,
    country,
    risk_category,
    open_ar_hkd,
    overdue_ar_hkd,
    avg_days_overdue_weighted,
    CASE
        WHEN risk_category = 'High' AND overdue_ar_hkd >= 500000 THEN 'Immediate'
        WHEN overdue_ar_hkd >= 1000000 THEN 'Immediate'
        WHEN overdue_ar_hkd >= 500000 THEN 'High'
        WHEN overdue_ar_hkd > 0 THEN 'Standard'
        ELSE 'Monitor'
    END AS collection_priority
FROM customer_analysis;

DROP VIEW IF EXISTS vw_inventory_review;
CREATE VIEW vw_inventory_review AS
SELECT
    stock_code,
    item_description,
    country,
    category,
    inventory_value_hkd,
    inventory_age_days,
    CASE
        WHEN inventory_age_days > 365 THEN 'Review >365 days'
        WHEN inventory_age_days > 180 THEN 'Review 181-365 days'
        ELSE 'Normal review'
    END AS review_status
FROM inventory_detail;
