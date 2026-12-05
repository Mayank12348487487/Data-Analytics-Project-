# Customer Behavior Trend Analysis — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Removed hardcoded Windows path (`E:\Data Analyst Projects\...`) and hardcoded PostgreSQL credentials from the original notebook; added SQLite reproducible pipeline, Data Dictionary, BI DAX/Tableau specs, and redesigned dashboard.
- **Verified KPIs:** **3,900 transactions**, **$233,081** total revenue, **$59.76** avg purchase, **3.75/5** avg rating (37 missing ratings imputed by category median), **27.0%** subscription rate, **43.0%** discount usage (`discount_applied == promo_code_used` 100%, redundant promo column dropped).
- **Key Insights:** `Clothing` leads revenue (**$104.3K**), `Fall` is peak season (**$60.0K**), `Young Adult` quartile spends **$62.1K**, and `2-Day Shipping` ($60.73) / `Express` ($60.48) average higher baskets than `Standard` ($58.46).

## 2. Artifacts
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Customer_Behavior_Custom.ipynb](python/Customer_Behavior_Custom.ipynb) | Excel: [Customer_Behavior_Clean_Model.xlsx](data/powerbi_tableau_import/Customer_Behavior_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Customer Behavior Dashboard](dashboards/Customer_Behavior_Dashboard_Custom.png)
