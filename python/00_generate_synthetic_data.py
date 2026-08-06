from pathlib import Path
from datetime import date, timedelta
import csv
import math
import random

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)

random.seed(42)

COUNTRIES = [
    ("Hong Kong", "HKD", 1.0),
    ("Singapore", "SGD", 5.80),
    ("Malaysia", "MYR", 1.67),
    ("Thailand", "THB", 0.225),
    ("India", "INR", 0.094),
]

COUNTRY_VARIANTS = {
    "Hong Kong": ["Hong Kong", "HK", "Hong Kong ", "hong kong"],
    "Singapore": ["Singapore", "SG", "Singapore ", "singapore"],
    "Malaysia": ["Malaysia", "MY", "Malaysia ", "malaysia"],
    "Thailand": ["Thailand", "TH", "Thailand ", "thailand"],
    "India": ["India", "IN", "India ", "india"],
}

BASE_RATES = {
    "HKD": 1.0,
    "SGD": 5.80,
    "MYR": 1.67,
    "THB": 0.225,
    "INR": 0.094,
    "CNY": 1.08,
    "JPY": 0.053,
    "KRW": 0.0056,
    "USD": 7.80,
}

def write_csv(name, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

# Customer master
industries = ["Retail", "Construction", "Manufacturing", "Hospitality",
              "Technology", "Healthcare", "Logistics"]
customers = []
for i in range(1, 61):
    country, currency, _ = random.choice(COUNTRIES)
    customers.append({
        "customer_id": f"CUST{i:03d}",
        "customer_name": (
            f"{random.choice(['Apex','Nova','Harbor','Summit','Metro','Prime','Orbit','Vertex','Crown','Blue'])} "
            f"{random.choice(['Trading','Industries','Group','Solutions','Supply','Holdings'])} {i:02d}"
        ),
        "country": country,
        "industry": random.choice(industries),
        "credit_terms_days": random.choice([30,30,30,45,45,60,75]),
        "credit_limit_hkd": random.choice([250000,400000,600000,850000,1200000,1800000]),
        "risk_category": random.choices(["Low","Medium","High"], weights=[0.55,0.32,0.13])[0],
        "currency": currency,
    })

# Supplier master
suppliers = []
supplier_markets = COUNTRIES + [
    ("China", "CNY", 1.08),
    ("Japan", "JPY", 0.053),
    ("South Korea", "KRW", 0.0056),
]
for i in range(1, 36):
    country, currency, _ = random.choice(supplier_markets)
    suppliers.append({
        "supplier_id": f"SUP{i:03d}",
        "supplier_name": (
            f"{random.choice(['Eastern','Pacific','Global','United','Golden','Evergreen','Pioneer','Alliance'])} "
            f"{random.choice(['Materials','Components','Supply','Industrial','Trading'])} {i:02d}"
        ),
        "country": country,
        "currency": currency,
        "payment_terms_days": random.choice([30,30,45,45,60,60,75]),
    })

# Monthly FX rates
months = []
month = date(2025, 1, 1)
for _ in range(19):
    months.append(month)
    month = date(month.year + (month.month == 12), 1 if month.month == 12 else month.month + 1, 1)

fx_rows = []
for month in months:
    for currency, base_rate in BASE_RATES.items():
        fx_rows.append({
            "month": month.isoformat(),
            "currency": currency,
            "hkd_per_unit": round(base_rate * (1 + random.uniform(-0.035, 0.035)), 6),
        })

fx_lookup = {(r["month"], r["currency"]): r["hkd_per_unit"] for r in fx_rows}

def month_key(d):
    return date(d.year, d.month, 1).isoformat()

# Sales invoices
sales = []
start = date(2025, 1, 1)
end = date(2026, 7, 31)
for i in range(1, 1451):
    customer = random.choice(customers)
    invoice_date = start + timedelta(days=random.randint(0, (end - start).days))
    due_date = invoice_date + timedelta(days=customer["credit_terms_days"])

    # A few bad dates are deliberate so the cleaning step has something to catch.
    if random.random() < 0.008:
        due_date = invoice_date - timedelta(days=random.choice([5, 10, 15]))

    amount_hkd = min(max(random.lognormvariate(math.log(85000), 0.8), 8000), 850000)
    rate = fx_lookup[(month_key(invoice_date), customer["currency"])]

    sales.append({
        "invoice_no": f"INV{i:05d}",
        "customer_id": customer["customer_id"],
        "invoice_date": invoice_date.isoformat(),
        "due_date": due_date.isoformat(),
        "currency": customer["currency"],
        "invoice_amount": round(amount_hkd / rate, 2),
        "tax_amount": round((amount_hkd / rate) * 0.05, 2),
        "country": random.choice(COUNTRY_VARIANTS[customer["country"]]),
        "status": "Open",
    })

# Exact duplicate invoice rows
for row in random.sample(sales, 12):
    sales.append(dict(row))

# Customer payments
customer_map = {c["customer_id"]: c for c in customers}
payments = []
payment_id = 1
as_of = date(2026, 8, 1)

for invoice in {r["invoice_no"]: r for r in sales}.values():
    customer = customer_map[invoice["customer_id"]]
    invoice_date = date.fromisoformat(invoice["invoice_date"])
    due_date = date.fromisoformat(invoice["due_date"])
    amount = invoice["invoice_amount"]
    draw = random.random()

    if draw < 0.68:
        mean_delay = 8 if customer["risk_category"] == "Low" else 20 if customer["risk_category"] == "Medium" else 38
        delay = int(random.gauss(mean_delay, 15))
        payment_date = max(invoice_date, due_date + timedelta(days=delay))
        if payment_date <= as_of:
            payments.append({
                "payment_id": f"PAY{payment_id:05d}",
                "invoice_no": invoice["invoice_no"],
                "payment_date": payment_date.isoformat(),
                "amount_received": round(amount, 2),
                "currency": invoice["currency"],
            })
            payment_id += 1
    elif draw < 0.82:
        payment_date = due_date + timedelta(days=max(0, int(random.gauss(20, 18))))
        if payment_date <= as_of:
            payments.append({
                "payment_id": f"PAY{payment_id:05d}",
                "invoice_no": invoice["invoice_no"],
                "payment_date": payment_date.isoformat(),
                "amount_received": round(amount * random.choice([0.35, 0.50, 0.65, 0.75]), 2),
                "currency": invoice["currency"],
            })
            payment_id += 1

for row in random.sample(payments, 8):
    payments.append(dict(row))

# Supplier invoices
supplier_invoices = []
supplier_map = {s["supplier_id"]: s for s in suppliers}
for i in range(1, 920):
    supplier = random.choice(suppliers)
    invoice_date = start + timedelta(days=random.randint(0, (end - start).days))
    due_date = invoice_date + timedelta(days=supplier["payment_terms_days"])
    amount_hkd = min(max(random.lognormvariate(math.log(70000), 0.75), 5000), 600000)
    rate = fx_lookup.get((month_key(invoice_date), supplier["currency"]), BASE_RATES[supplier["currency"]])
    status = random.choices(["Paid", "Open"], weights=[0.73, 0.27])[0]
    payment_date = ""
    if status == "Paid":
        payment_date = (due_date + timedelta(days=random.randint(-20, 25))).isoformat()

    supplier_invoices.append({
        "supplier_invoice_no": f"SINV{i:05d}",
        "supplier_id": supplier["supplier_id"],
        "invoice_date": invoice_date.isoformat(),
        "due_date": due_date.isoformat(),
        "currency": supplier["currency"],
        "invoice_amount": round(amount_hkd / rate, 2),
        "status": status,
        "payment_date": payment_date,
        "operating_country": random.choice([c[0] for c in COUNTRIES]),
    })

# Inventory snapshot
categories = ["Electrical","Mechanical","Safety","IT","Stationery","Piping","Tools","Consumables"]
inventory = []
for i in range(1, 281):
    country, _, _ = random.choice(COUNTRIES)
    last_movement = as_of - timedelta(days=random.randint(0, 520))
    quantity_on_hand = max(0, int(random.lognormvariate(math.log(55), 0.8)))
    unit_cost_hkd = round(random.uniform(35, 850), 2)
    inventory.append({
        "stock_code": f"STK{i:04d}",
        "item_description": f"{random.choice(['Valve','Cable','Coupling','Pump','Fitting','Sensor','Fastener','Seal','Panel','Tool'])} {i:04d}",
        "category": random.choice(categories),
        "warehouse": f"{country} WH-{random.randint(1,3)}",
        "country": country,
        "quantity_on_hand": quantity_on_hand,
        "unit_cost_hkd": unit_cost_hkd,
        "last_movement_date": last_movement.isoformat(),
    })

write_csv("customers.csv", customers)
write_csv("suppliers.csv", suppliers)
write_csv("sales_invoices.csv", sales)
write_csv("payments.csv", payments)
write_csv("supplier_invoices.csv", supplier_invoices)
write_csv("inventory.csv", inventory)
write_csv("fx_rates.csv", fx_rows)

print("Synthetic raw files created in data/raw")
