"""Create a small scenario table used by the report and Tableau dashboard."""
import json
import pandas as pd
from config import PROCESSED


def main():
    summary = json.loads((PROCESSED / "summary.json").read_text())
    revenue = summary["ttm_revenue_hkd"]
    inventory = summary["inventory_hkd"]
    rows = []
    for name, days, inv_pct in [("Base", 0, 0.00), ("Moderate", 5, 0.05), ("Target", 10, 0.10), ("Stretch", 15, 0.15)]:
        ar_release = revenue / 365 * days
        inv_release = inventory * inv_pct
        rows.append({
            "scenario": name, "dso_improvement_days": days, "ar_cash_release_hkd": round(ar_release, 2),
            "inventory_release_pct": inv_pct, "inventory_cash_release_hkd": round(inv_release, 2),
            "total_cash_release_hkd": round(ar_release + inv_release, 2)
        })
    pd.DataFrame(rows).to_csv(PROCESSED / "scenario_analysis.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
