# Industrial Operations & Cost Optimization — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Audit Fixes:** Original PBIP `expressions.tmdl` hardcoded `DataFolder = "C:/Data-Analysis-Projects/..."`. Rebuilt portable SQLite + Python + Excel + Dashboard pipeline directly from cleaned CSVs.
- **Verified KPIs:** **$3,908,368.32 ($3.91M)** total plant cost across **1,866,109 units** (**$2.09/unit**); OEE ranges from **73.35%** (`Line 3`, availability bottleneck) to **85.85%** (`Line 2`, exceeding the 85% target).
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Industry_Operations_Clean_Model.xlsx](data/powerbi_tableau_import/Industry_Operations_Clean_Model.xlsx) | [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Industry Operations Dashboard](dashboards/Industry_Operations_Dashboard_Custom.png)
