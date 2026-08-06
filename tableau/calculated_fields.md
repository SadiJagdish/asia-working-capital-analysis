# Suggested Tableau calculated fields

These calculations match the Excel model.

## DSO

```text
SUM([Open AR (HKD)]) / SUM([TTM Sales (HKD)]) * 365
```

## DPO

```text
SUM([Open AP (HKD)]) / (SUM([TTM Sales (HKD)]) * 0.72) * 365
```

## DIO

```text
SUM([Inventory (HKD)]) / (SUM([TTM Sales (HKD)]) * 0.72) * 365
```

## Cash Conversion Cycle

```text
[DSO] + [DIO] - [DPO]
```

## Overdue Share

```text
SUM([Overdue AR (HKD)]) / TOTAL(SUM([Overdue AR (HKD)]))
```

The 72% COGS assumption is deliberately visible in the Excel model. In Tableau, it can be converted to a parameter if you want the dashboard to be interactive.
