# Data dictionary

The repository keeps raw source-style files separate from processed analytical outputs.

## Core keys

| Dataset | Primary key | Purpose |
| --- | --- | --- |
| Customers | `customer_id` | Stable customer identifier |
| Sales invoices | `invoice_no` | Invoice-level identifier |
| Payments | `payment_id` | Payment transaction identifier |
| Suppliers | `supplier_id` | Stable supplier identifier |
| Supplier invoices | `supplier_invoice_no` | AP invoice identifier |
| Inventory | `stock_code` | Stable item identifier |

Names and descriptions are attributes, not primary keys.

## Processed outputs

### `ar_detail.csv`
Invoice-level receivables with customer attributes, HKD conversion, payments, open balance, days overdue and aging bucket.

### `ap_detail.csv`
Supplier invoices with operating market, due date, payment status, open AP and an early-payment flag.

### `inventory_detail.csv`
Stock-code-level inventory with country, value, last movement date, age in days and aging bucket.

### `customer_analysis.csv`
Customer-level sales, open AR, overdue AR and weighted days overdue.

### `supplier_analysis.csv`
Supplier-level purchase and payment metrics.

### `country_analysis.csv`
Market-level revenue, AR, AP, inventory, DSO, DPO, DIO and cash conversion cycle.

### `scenario_analysis.csv`
Base, Moderate, Target and Stretch working-capital scenarios.
