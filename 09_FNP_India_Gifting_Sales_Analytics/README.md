# FNP India Gifting Sales — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Added missing SQL & Python ETL layer, normalized multiline addresses in `customers.csv` (204 rows), enforced `DD-MM-YYYY` (`dayfirst=True`) date parsing on `orders.csv` (1,000 rows) + `products.csv` (70 SKUs), and prepared Power BI / Tableau star schema.
- **Verified KPIs:** **₹35.21 L (₹3,520,984)** total revenue across **1,000 orders** (**3,045** units, **100** active customers), **₹3,520** AOV, **5.53 days** avg delivery SLA.
- **Key Insights:** `Anniversary` (**₹6.75 L, 19.2%**) and `Raksha Bandhan` (**₹6.32 L, 17.9%**) lead gifting occasions; `Colors` (**₹10.06 L**), `Soft Toys` (**₹7.41 L**), and `Sweets` (**₹7.34 L**) lead product categories, with seasonal spikes in Feb–Mar (Holi/Valentine's) and Aug (Rakhi).

## 2. Artifacts
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [FNP_Sales_Custom.ipynb](python/FNP_Sales_Custom.ipynb) | Excel: [FNP_Sales_Clean_Model.xlsx](data/powerbi_tableau_import/FNP_Sales_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![FNP Sales Dashboard](dashboards/FNP_Sales_Dashboard_Custom.png)
