"""Build customer, supplier and market working-capital views."""
import json
import pandas as pd
from config import RAW, PROCESSED, AS_OF_DATE, TTM_START, COGS_RATE

AS_OF = pd.Timestamp(AS_OF_DATE)
TTM = pd.Timestamp(TTM_START)


def main():
    customers = pd.read_csv(RAW / "customers.csv")
    raw_sales = pd.read_csv(RAW / "sales_invoices.csv")
    raw_payments = pd.read_csv(RAW / "payments.csv")
    raw_supplier = pd.read_csv(RAW / "supplier_invoices.csv", parse_dates=["due_date", "payment_date"])

    ar = pd.read_csv(PROCESSED / "ar_detail.csv", parse_dates=["invoice_date", "due_date"])
    ap = pd.read_csv(PROCESSED / "ap_detail.csv", parse_dates=["invoice_date", "due_date", "payment_date"])
    inventory = pd.read_csv(PROCESSED / "inventory_detail.csv", parse_dates=["last_movement_date"])

    customer = ar.groupby(
        ["customer_id", "customer_name", "country", "industry", "risk_category", "credit_terms_days"], as_index=False
    ).agg(sales_hkd=("invoice_amount_hkd", "sum"), open_ar_hkd=("open_amount_hkd", "sum"), invoice_count=("invoice_no", "count"))

    overdue = ar.loc[(ar["days_overdue"] > 0) & (ar["open_amount_hkd"] > 0)].copy()
    overdue["weighted_days"] = overdue["days_overdue"] * overdue["open_amount_hkd"]
    overdue_summary = overdue.groupby("customer_id", as_index=False).agg(
        overdue_ar_hkd=("open_amount_hkd", "sum"), weighted_days=("weighted_days", "sum")
    )
    overdue_summary["avg_days_overdue_weighted"] = overdue_summary["weighted_days"] / overdue_summary["overdue_ar_hkd"]
    customer = customer.merge(overdue_summary[["customer_id", "overdue_ar_hkd", "avg_days_overdue_weighted"]], on="customer_id", how="left")
    customer[["overdue_ar_hkd", "avg_days_overdue_weighted"]] = customer[["overdue_ar_hkd", "avg_days_overdue_weighted"]].fillna(0)
    customer.sort_values("overdue_ar_hkd", ascending=False).to_csv(PROCESSED / "customer_analysis.csv", index=False)

    supplier = ap.groupby(["supplier_id", "supplier_name", "supplier_country", "payment_terms_days"], as_index=False).agg(
        invoice_value_hkd=("invoice_amount_hkd", "sum"), open_ap_hkd=("open_amount_hkd", "sum"),
        invoice_count=("supplier_invoice_no", "count"), paid_count=("status", lambda x: (x == "Paid").sum()),
        early_count=("paid_early", "sum")
    )
    supplier["early_payment_rate"] = (supplier["early_count"] / supplier["paid_count"].replace(0, pd.NA)).fillna(0)
    supplier.rename(columns={"supplier_country": "country"})[[
        "supplier_id", "supplier_name", "country", "payment_terms_days", "invoice_value_hkd", "open_ap_hkd",
        "early_payment_rate", "invoice_count"
    ]].sort_values("open_ap_hkd", ascending=False).to_csv(PROCESSED / "supplier_analysis.csv", index=False)

    ttm = ar.loc[ar["invoice_date"] >= TTM]
    country = ttm.groupby("country", as_index=False)["invoice_amount_hkd"].sum().rename(columns={"invoice_amount_hkd": "sales_ttm_hkd"})
    country_ar = ar.groupby("country", as_index=False)["open_amount_hkd"].sum().rename(columns={"open_amount_hkd": "open_ar_hkd"})
    # Operating country is carried on every supplier invoice so AP reconciles to the group total.
    country_ap = ap.groupby("operating_country", as_index=False)["open_amount_hkd"].sum().rename(columns={"operating_country": "country", "open_amount_hkd": "open_ap_hkd"})
    country_inv = inventory.groupby("country", as_index=False)["inventory_value_hkd"].sum().rename(columns={"inventory_value_hkd": "inventory_hkd"})

    country = country.merge(country_ar, on="country", how="left").merge(country_ap, on="country", how="left").merge(country_inv, on="country", how="left").fillna(0)
    country["cogs_hkd"] = country["sales_ttm_hkd"] * COGS_RATE
    country["dso_days"] = country["open_ar_hkd"] / country["sales_ttm_hkd"] * 365
    country["dpo_days"] = country["open_ap_hkd"] / country["cogs_hkd"] * 365
    country["dio_days"] = country["inventory_hkd"] / country["cogs_hkd"] * 365
    country["cash_conversion_cycle_days"] = country["dso_days"] + country["dio_days"] - country["dpo_days"]
    country_out = country[["country", "sales_ttm_hkd", "open_ar_hkd", "open_ap_hkd", "inventory_hkd", "dso_days", "dpo_days", "dio_days", "cash_conversion_cycle_days"]].sort_values("dso_days", ascending=False)
    country_out.to_csv(PROCESSED / "country_analysis.csv", index=False)

    revenue = ttm["invoice_amount_hkd"].sum()
    open_ar = ar["open_amount_hkd"].sum()
    open_ap = ap["open_amount_hkd"].sum()
    inventory_value = inventory["inventory_value_hkd"].sum()
    cogs = revenue * COGS_RATE
    dso = open_ar / revenue * 365
    dpo = open_ap / cogs * 365
    dio = inventory_value / cogs * 365
    ccc = dso + dio - dpo

    top_customers = pd.read_csv(PROCESSED / "customer_analysis.csv").head(5)
    summary = {
        "as_of_date": AS_OF.date().isoformat(), "ttm_revenue_hkd": round(revenue, 2), "open_ar_hkd": round(open_ar, 2),
        "open_ap_hkd": round(open_ap, 2), "inventory_hkd": round(inventory_value, 2), "cogs_assumption": COGS_RATE,
        "cogs_hkd": round(cogs, 2), "dso_days": round(dso, 1), "dpo_days": round(dpo, 1), "dio_days": round(dio, 1),
        "cash_conversion_cycle_days": round(ccc, 1), "duplicate_invoice_rows_removed": int(raw_sales.duplicated("invoice_no").sum()),
        "duplicate_payment_rows_removed": int(raw_payments.duplicated("payment_id").sum()),
        "invalid_due_dates_corrected": int((pd.to_datetime(raw_sales["due_date"]) < pd.to_datetime(raw_sales["invoice_date"])).sum()),
        "early_paid_supplier_invoices": int(raw_supplier["payment_date"].notna().mul(raw_supplier["payment_date"] < raw_supplier["due_date"]).sum()),
        "top_overdue_customers": top_customers.to_dict(orient="records"), "country_metrics": country_out.to_dict(orient="records")
    }
    (PROCESSED / "summary.json").write_text(json.dumps(summary, indent=2))

    # A hard reconciliation check. A portfolio model should fail loudly when it does not tie.
    assert abs(country_out["open_ar_hkd"].sum() - open_ar) < 1
    assert abs(country_out["open_ap_hkd"].sum() - open_ap) < 1
    assert abs(country_out["inventory_hkd"].sum() - inventory_value) < 1

    print(f"TTM revenue: HKD {revenue:,.0f}")
    print(f"Open AR: HKD {open_ar:,.0f}")
    print(f"Open AP: HKD {open_ap:,.0f}")
    print(f"Inventory: HKD {inventory_value:,.0f}")
    print(f"CCC: {ccc:.1f} days")


if __name__ == "__main__":
    main()
