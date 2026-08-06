# APAC Working Capital Analysis

A financial and operations analysis of a synthetic distribution business operating across Hong Kong, Thailand, Malaysia, Singapore and India.

The business problem is simple: sales are healthy, but too much cash is tied up in receivables and inventory. I built the project to answer where the pressure is coming from, what can be controlled, and how much cash could reasonably be released.

> **Data note:** The transaction data is synthetic. It was intentionally designed with duplicates, incorrect due dates, inconsistent source values and partial payments so the cleaning and reconciliation work reflects a real analyst workflow.

## What management wanted to know

1. Where is working capital tied up?
2. Which markets have the weakest cash conversion cycle?
3. Which customers should collections focus on first?
4. Are supplier terms being used efficiently?
5. How much inventory has been sitting for more than 180 and 365 days?
6. What happens to cash if DSO improves by 5, 10 or 15 days?
7. Which findings are strong enough to act on, and which need operational follow-up first?

## Key findings

| Metric | Result |
| --- | ---: |
| TTM revenue | HKD 107,180,975 |
| Open accounts receivable | HKD 58,366,006 |
| Open accounts payable | HKD 23,279,276 |
| Inventory | HKD 9,387,128 |
| DSO | 198.8 days |
| DPO | 110.1 days |
| DIO | 44.4 days |
| Cash conversion cycle | 133.1 days |
| Overdue share of open AR | 76% |
| Inventory older than 180 days | HKD 6,714,045 (72%) |
| Target scenario cash release | HKD 3,875,178 |

The five largest overdue customers represent about **17% of total overdue AR**. That matters, but it also tells me the collections problem is broader than a handful of accounts.

**Malaysia has the longest cash conversion cycle at 159.0 days.** Hong Kong has the highest DSO at 222.9 days. Singapore has the shortest cash conversion cycle, but this is partly supported by long supplier payment timing, so I would not treat that result as risk-free.

The target scenario combines a **10-day DSO improvement** with a **10% inventory release**, producing an estimated cash release of approximately **HKD 3.9 million**.

## Excel financial model

**File:** [`excel/APAC_Working_Capital_Model_v2.xlsx`](excel/APAC_Working_Capital_Model_v2.xlsx)

This is an interactive financial model rather than a static screenshot.

The **Controls** sheet lets the user change:
- Country
- DSO improvement target
- Inventory release target
- COGS assumption
- As-of date

The workbook recalculates the executive, collections and inventory views.

Main sheets:
- Controls
- Dashboard
- Collections Dashboard
- Inventory Dashboard
- Scenario Engine
- Data Quality
- Country Analysis
- AR Detail
- AP Detail
- Inventory Detail
- Customer Analysis
- Supplier Analysis

Finance model conventions:
- Blue font for editable assumptions
- Green font for links from other worksheets
- Black font for calculations
- Yellow fill for assumptions that need review
- Signed financial values and scenario outputs are formula driven

![Excel dashboard](screenshots/excel_executive_dashboard.png)

## Python

**Notebook:** [`python/Working_Capital_Analysis.ipynb`](python/Working_Capital_Analysis.ipynb)

**Pipeline:** [`python/run_pipeline.py`](python/run_pipeline.py)

Python handles work that would be fragile to do manually:
- Duplicate removal
- Date validation
- Payment reconciliation
- FX conversion
- AR aging
- Inventory aging
- Customer and supplier summaries
- Country-level working capital calculations
- Scenario outputs
- Reconciliation assertions

The notebook is committed with executed outputs so the analysis can be reviewed directly on GitHub.

## SQL

**Database:** [`sql/working_capital.db`](sql/working_capital.db)

SQL is used as an independent analytical layer.

Files:
- `01_schema.sql`
- `02_data_quality_checks.sql`
- `03_working_capital_analysis.sql`
- `04_management_views.sql`

Management views cover:
- Country working capital scorecard
- Collection priority
- Inventory review

Executed query outputs are saved in [`sql/results/`](sql/results/).

## Tableau

**Packaged workbook:** [`tableau/APAC_Working_Capital_Control_Room.twbx`](tableau/APAC_Working_Capital_Control_Room.twbx)

The package contains:
- Cash conversion cycle by country
- DSO by country
- Top overdue customers
- Inventory aging
- APAC Working Capital Control Room dashboard

The underlying `.twb` is included as well.

## Management report

**PDF:** [`report/APAC_Working_Capital_Management_Report.pdf`](report/APAC_Working_Capital_Management_Report.pdf)

The report is written as a management review rather than a software walkthrough. It explains:
- The questions management asked
- The controls applied
- What the metrics mean
- Where judgment is required
- Recommended actions
- Assumptions and limitations

## Repository structure

```text
asia-working-capital-analysis-v2/
├── data/
│   ├── raw/
│   └── processed/
├── excel/
│   └── APAC_Working_Capital_Model_v2.xlsx
├── python/
│   ├── 00_generate_synthetic_data.py
│   ├── 01_data_cleaning.py
│   ├── 02_working_capital_analysis.py
│   ├── 03_scenario_analysis.py
│   ├── Working_Capital_Analysis.ipynb
│   └── run_pipeline.py
├── sql/
│   ├── 01_schema.sql
│   ├── 02_data_quality_checks.sql
│   ├── 03_working_capital_analysis.sql
│   ├── 04_management_views.sql
│   ├── working_capital.db
│   └── results/
├── tableau/
│   ├── APAC_Working_Capital_Control_Room.twb
│   ├── APAC_Working_Capital_Control_Room.twbx
│   └── Data/
├── report/
├── screenshots/
├── README.md
└── requirements.txt
```

## Reproduce the analysis

```bash
pip install -r requirements.txt
cd python
python run_pipeline.py
```

## Analyst judgment and limitations

This project is deliberately not framed as "old inventory is bad" or "every overdue invoice is a collection failure."

Aged stock can be needed for projects, service levels or long lead times. Overdue receivables may include disputes or credit notes. Long supplier payment timing can improve working capital while also creating supplier risk.

The model identifies where management should investigate first. It does not pretend a ratio alone is enough to make an operating decision.

The COGS ratio is a model assumption of 72%. Cash-release scenarios are estimates, not forecasts.
