# SQL layer

The SQL folder is not included just to tick a skills box. It reproduces the control checks and management questions used in the Excel model and report.

## Files

- `01_schema.sql` creates the analytical tables and indexes.
- `02_data_quality_checks.sql` tests duplicates, negative balances, date logic and reconciliation totals.
- `03_working_capital_analysis.sql` contains the main finance questions used in the project.
- `04_management_views.sql` creates reusable views for a country scorecard, collection worklist and aged inventory review.
- `working_capital.db` is a preloaded SQLite database so the queries can be run immediately.

The processed CSV files remain the source of truth for this portfolio project. The SQLite database is a portable demonstration layer.
