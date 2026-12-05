# Online Retail II Customer Segmentation & RFM — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Business Problem & Audit Findings
- **Audit Correction:** Original README claimed `£8.91M` revenue and `4,372` customers (Online Retail I figures), omitting `customer_segments.csv`. Verified SQL & Python audit on the actual files (`805,549` transactions, `5,878` customers) establishes the true metrics: **£17,743,429.18 (£17.74M)** total revenue across **36,969 invoices**, **5,878 unique customers**, and **41 countries**.
- **Missing Components Rebuilt:** Added full SQLite SQL queries, Python validation & dashboard, Excel import model, and Data Dictionary/DAX/Tableau specs.

## 2. Verified Insights & Recommendations
- **Extreme Pareto Concentration:** `Champions` (`1,292` customers = **21.98%** of base) generate **£12.09M (68.14%** of revenue)! Combined with `Loyal` (`1,141` = 19.41%, **£2.64M**), the top 41% drives **83.0%** of revenue.
- **Win-Back Urgency:** `At Risk` (`1,727` customers = **29.38%**) hold **£2.02M (11.38%)** of historical revenue and require targeted re-engagement.
- **Geographic Focus:** **United Kingdom** generates **£14.72M (83.0%)**, followed by **EIRE (£0.62M, 3.5%)** and **Netherlands (£0.55M, 3.1%)**.

## 3. Artifacts & Dashboard
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [RFM_Segmentation_Custom.ipynb](python/RFM_Segmentation_Custom.ipynb) | Excel: [Customer_Segmentation_Clean_Model.xlsx](data/powerbi_tableau_import/Customer_Segmentation_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![RFM Segmentation Dashboard](dashboards/RFM_Segmentation_Dashboard_Custom.png)
