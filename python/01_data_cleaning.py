"""Clean source transactions and build analysis-ready AR, AP and inventory tables."""
from pathlib import Path
import pandas as pd
from config import RAW, PROCESSED, AS_OF_DATE

PROCESSED.mkdir(parents=True, exist_ok=True)
AS_OF = pd.Timestamp(AS_OF_DATE)


def month_start(series: pd.Series) -> pd.Series:
    return series.dt.to_period("M").dt.to_timestamp()


def load_sources():
    return {
        "customers": pd.read_csv(RAW / "customers.csv"),
        "suppliers": pd.read_csv(RAW / "suppliers.csv"),
        "sales": pd.read_csv(RAW / "sales_invoices.csv"),
        "payments": pd.read_csv(RAW / "payments.csv"),
        "supplier_invoices": pd.read_csv(RAW / "supplier_invoices.csv"),
        "inventory": pd.read_csv(RAW / "inventory.csv"),
        "fx": pd.read_csv(RAW / "fx_rates.csv"),
    }


def clean_ar(src):
    customers, sales, payments, fx = src["customers"], src["sales"], src["payments"], src["fx"]
    sales = sales.drop_duplicates(subset="invoice_no", keep="first").copy()
    payments = payments.drop_duplicates(subset="payment_id", keep="first").copy()

    for frame, cols in [(sales, ["invoice_date", "due_date"]), (payments, ["payment_date"]), (fx, ["month"])]:
        for col in cols:
            frame[col] = pd.to_datetime(frame[col], errors="coerce")

    sales = sales.drop(columns=["country"]).merge(
        customers[["customer_id", "customer_name", "country", "industry", "risk_category", "credit_terms_days"]],
        on="customer_id", how="left"
    )

    # Due dates before invoice dates are treated as source errors. Reset using the customer's agreed terms.
    bad_due = sales["due_date"] < sales["invoice_date"]
    sales.loc[bad_due, "due_date"] = sales.loc[bad_due, "invoice_date"] + pd.to_timedelta(
        sales.loc[bad_due, "credit_terms_days"], unit="D"
    )

    sales["month"] = month_start(sales["invoice_date"])
    sales = sales.merge(fx.rename(columns={"hkd_per_unit": "fx_to_hkd"}), on=["month", "currency"], how="left")
    sales["invoice_amount_hkd"] = sales["invoice_amount"] * sales["fx_to_hkd"]

    invoice_fx = sales.set_index("invoice_no")["fx_to_hkd"]
    payments["payment_fx_to_hkd"] = payments["invoice_no"].map(invoice_fx)
    payments["amount_received_hkd"] = payments["amount_received"] * payments["payment_fx_to_hkd"]
    paid = payments.groupby("invoice_no", as_index=False)["amount_received_hkd"].sum()

    ar = sales.merge(paid, on="invoice_no", how="left")
    ar["amount_received_hkd"] = ar["amount_received_hkd"].fillna(0)
    ar["open_amount_hkd"] = (ar["invoice_amount_hkd"] - ar["amount_received_hkd"]).clip(lower=0)
    ar["days_overdue"] = (AS_OF - ar["due_date"]).dt.days.clip(lower=0)

    def bucket(row):
        if row["open_amount_hkd"] < 0.5:
            return "Paid"
        d = row["days_overdue"]
        if d == 0: return "Current"
        if d <= 30: return "1-30"
        if d <= 60: return "31-60"
        if d <= 90: return "61-90"
        if d <= 180: return "91-180"
        return "180+"

    ar["aging_bucket"] = ar.apply(bucket, axis=1)
    return ar[[
        "invoice_no", "customer_id", "customer_name", "country", "industry", "risk_category",
        "credit_terms_days", "invoice_date", "due_date", "currency", "invoice_amount", "fx_to_hkd",
        "invoice_amount_hkd", "amount_received_hkd", "open_amount_hkd", "days_overdue", "aging_bucket"
    ]].rename(columns={"amount_received_hkd": "payments_hkd"}), int(bad_due.sum())


def clean_ap(src):
    suppliers, ap, fx = src["suppliers"], src["supplier_invoices"], src["fx"]
    for col in ["invoice_date", "due_date", "payment_date"]:
        ap[col] = pd.to_datetime(ap[col], errors="coerce")
    fx["month"] = pd.to_datetime(fx["month"], errors="coerce")

    ap = ap.merge(
        suppliers[["supplier_id", "supplier_name", "country", "payment_terms_days"]],
        on="supplier_id", how="left", suffixes=("", "_supplier")
    )
    ap["month"] = month_start(ap["invoice_date"])
    ap = ap.merge(fx.rename(columns={"hkd_per_unit": "fx_to_hkd"}), on=["month", "currency"], how="left")
    ap["invoice_amount_hkd"] = ap["invoice_amount"] * ap["fx_to_hkd"]
    ap["open_amount_hkd"] = ap["invoice_amount_hkd"].where(ap["status"].eq("Open"), 0)
    ap["days_until_due"] = (ap["due_date"] - AS_OF).dt.days
    ap["paid_early"] = ap["payment_date"].notna() & (ap["payment_date"] < ap["due_date"])

    return ap[[
        "supplier_invoice_no", "supplier_id", "supplier_name", "country", "operating_country",
        "payment_terms_days", "invoice_date", "due_date", "currency", "invoice_amount_hkd", "status",
        "payment_date", "open_amount_hkd", "days_until_due", "paid_early"
    ]].rename(columns={"country": "supplier_country"})


def clean_inventory(src):
    inventory = src["inventory"].copy()
    inventory["last_movement_date"] = pd.to_datetime(inventory["last_movement_date"], errors="coerce")
    inventory["inventory_value_hkd"] = inventory["quantity_on_hand"] * inventory["unit_cost_hkd"]
    inventory["inventory_age_days"] = (AS_OF - inventory["last_movement_date"]).dt.days
    inventory["aging_bucket"] = pd.cut(
        inventory["inventory_age_days"], bins=[-1, 90, 180, 365, float("inf")],
        labels=["0-90", "91-180", "181-365", "365+"]
    )
    return inventory[[
        "stock_code", "item_description", "category", "warehouse", "country", "quantity_on_hand",
        "unit_cost_hkd", "inventory_value_hkd", "last_movement_date", "inventory_age_days", "aging_bucket"
    ]]


def main():
    src = load_sources()
    ar, corrected_due_dates = clean_ar(src)
    ap = clean_ap(src)
    inventory = clean_inventory(src)

    ar.to_csv(PROCESSED / "ar_detail.csv", index=False)
    ap.to_csv(PROCESSED / "ap_detail.csv", index=False)
    inventory.to_csv(PROCESSED / "inventory_detail.csv", index=False)

    print(f"Clean invoices: {len(ar):,}")
    print(f"Corrected due dates: {corrected_due_dates:,}")
    print(f"Open AR: HKD {ar['open_amount_hkd'].sum():,.0f}")
    print(f"Open AP: HKD {ap['open_amount_hkd'].sum():,.0f}")
    print(f"Inventory: HKD {inventory['inventory_value_hkd'].sum():,.0f}")


if __name__ == "__main__":
    main()
