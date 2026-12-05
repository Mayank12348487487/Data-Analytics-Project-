# Supply Chain & Inventory Optimization — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Bug Fix Applied:** Original `python/generate_and_load_data.py` retained an `.abs()` call that converted `-stock - 1` invalid readings into `+1`, violating the dbt test `assert_stockout_implies_zero_stock`. `CUSTOM_VERSION` sets negative readings to `NULL` with `was_invalid_reading = 1` and maps `NULL` PO suppliers to `-1` (`No supplier on record`).
- **Verified KPIs:** **80 SKUs**, **15 suppliers**, **8.61%** overall 52-week stockout rate, **$248,900.33** latest inventory value, **72.81%** supplier on-time delivery rate, and **11** unknown-supplier POs preserved via `-1` surrogate key.
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Supply_Chain_Clean_Model.xlsx](data/powerbi_tableau_import/Supply_Chain_Clean_Model.xlsx) | [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Supply Chain Dashboard](dashboards/Supply_Chain_Dashboard_Custom.png)
