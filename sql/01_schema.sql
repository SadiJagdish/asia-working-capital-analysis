PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS ar_detail;
DROP TABLE IF EXISTS ap_detail;
DROP TABLE IF EXISTS inventory_detail;
DROP TABLE IF EXISTS customer_analysis;
DROP TABLE IF EXISTS supplier_analysis;
DROP TABLE IF EXISTS country_analysis;

CREATE TABLE ar_detail (
    invoice_no TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    customer_name TEXT NOT NULL,
    country TEXT NOT NULL,
    industry TEXT,
    risk_category TEXT,
    credit_terms_days INTEGER,
    invoice_date TEXT,
    due_date TEXT,
    currency TEXT,
    invoice_amount REAL,
    fx_to_hkd REAL,
    invoice_amount_hkd REAL,
    payments_hkd REAL,
    open_amount_hkd REAL,
    days_overdue INTEGER,
    aging_bucket TEXT
);

CREATE TABLE ap_detail (
    supplier_invoice_no TEXT PRIMARY KEY,
    supplier_id TEXT NOT NULL,
    supplier_name TEXT NOT NULL,
    supplier_country TEXT,
    operating_country TEXT NOT NULL,
    payment_terms_days INTEGER,
    invoice_date TEXT,
    due_date TEXT,
    currency TEXT,
    invoice_amount_hkd REAL,
    status TEXT,
    payment_date TEXT,
    open_amount_hkd REAL,
    days_until_due INTEGER,
    paid_early INTEGER
);

CREATE TABLE inventory_detail (
    stock_code TEXT PRIMARY KEY,
    item_description TEXT,
    category TEXT,
    warehouse TEXT,
    country TEXT,
    quantity_on_hand REAL,
    unit_cost_hkd REAL,
    inventory_value_hkd REAL,
    last_movement_date TEXT,
    inventory_age_days INTEGER,
    aging_bucket TEXT
);

CREATE TABLE customer_analysis (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT,
    country TEXT,
    industry TEXT,
    risk_category TEXT,
    credit_terms_days INTEGER,
    sales_hkd REAL,
    open_ar_hkd REAL,
    invoice_count INTEGER,
    overdue_ar_hkd REAL,
    avg_days_overdue_weighted REAL
);

CREATE TABLE supplier_analysis (
    supplier_id TEXT PRIMARY KEY,
    supplier_name TEXT,
    country TEXT,
    payment_terms_days INTEGER,
    invoice_value_hkd REAL,
    open_ap_hkd REAL,
    early_payment_rate REAL,
    invoice_count INTEGER
);

CREATE TABLE country_analysis (
    country TEXT PRIMARY KEY,
    sales_ttm_hkd REAL,
    open_ar_hkd REAL,
    open_ap_hkd REAL,
    inventory_hkd REAL,
    dso_days REAL,
    dpo_days REAL,
    dio_days REAL,
    cash_conversion_cycle_days REAL
);

CREATE INDEX idx_ar_country ON ar_detail(country);
CREATE INDEX idx_ar_due ON ar_detail(due_date);
CREATE INDEX idx_ar_customer ON ar_detail(customer_id);
CREATE INDEX idx_ap_operating_country ON ap_detail(operating_country);
CREATE INDEX idx_inventory_country ON inventory_detail(country);
CREATE INDEX idx_inventory_age ON inventory_detail(inventory_age_days);
