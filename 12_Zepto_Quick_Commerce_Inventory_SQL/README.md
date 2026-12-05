# Zepto India Quick-Commerce Inventory & Pricing — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Original repo had only a raw PostgreSQL script without Python EDA, BI workbook, or dashboards. Rebuilt in SQLite + Python, removed 1 zero-MRP anomaly (`3,731` valid SKUs across `14` categories), converted paise to INR (`mrp / 100.0`), and engineered weight tiers & stockout alerts.
- **Verified KPIs:** **₹22.43 L (₹2,243,081)** estimated discounted inventory value (**₹24.93 L** at MRP), **7.62%** average catalog discount, **12.14%** SKU stockout rate (**8** high-MRP `>₹300` stockouts).
- **Key Insights:** `Munchies` and `Cooking Essentials` tie at **₹3.37 L** inventory value each; `Biscuits` (**28.6%**), `Beverages` (**21.7%**), and `Dairy, Bread & Batter` (**21.7%**) suffer the highest stockout rates despite being daily-essentials traffic drivers.

## 2. Artifacts
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Zepto_Inventory_Custom.ipynb](python/Zepto_Inventory_Custom.ipynb) | Excel: [Zepto_Inventory_Clean_Model.xlsx](data/powerbi_tableau_import/Zepto_Inventory_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Zepto Inventory Dashboard](dashboards/Zepto_Inventory_Dashboard_Custom.png)
