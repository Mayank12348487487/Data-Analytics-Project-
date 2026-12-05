# Sales & Customer Analytics Pipeline — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Original CSVs were gitignored and PBIP `DataFolder` pointed to `C:/Data-Analysis-Projects/...`. Extracted clean star-schema CSVs from `excel/sales_analysis.xlsx`, built SQLite pipeline, and rendered Slate & Teal Dashboard.
- **Verified KPIs:** **5,875 total orders** (**5,133 completed**, **12.63%** cancelled/returned), **$7,278,182.93 ($7.28M)** net completed revenue, **$4,797,902.52** cost, **$2,480,280.41 ($2.48M)** net profit (**34.08%** margin).
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Sales_Pipeline_Clean_Model.xlsx](data/powerbi_tableau_import/Sales_Pipeline_Clean_Model.xlsx) | [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Sales Pipeline Dashboard](dashboards/Sales_Pipeline_Dashboard_Custom.png)
