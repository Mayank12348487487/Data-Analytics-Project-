# Amazon.in India Apparel Sales — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Fixed hardcoded `E:\...` path and non-mutating `df.rename()` bug from original notebook; separated cancelled vs. active fulfilled revenue in SQLite & Python; added state normalization, BI specs, and Slate & Teal Executive Dashboard.
- **Verified KPIs:** **128,976 order lines** (**120,229 unique orders**, **116,646 units**). Gross listed amount is **₹7.86 Cr (₹78,590,170)**, while active non-cancelled revenue is **₹7.17 Cr (₹71,671,747)** due to a **14.22%** cancellation rate! Only **0.68%** of lines are B2B.
- **Key Insights:** `T-shirt` (**₹3.57 Cr**, 14.6% cancel) and `Shirt` (**₹1.94 Cr**, 14.5% cancel) dominate demand. `Merchant`-fulfilled orders cancel at **17.5%** vs **12.8%** for `Amazon` (FBA) fulfilment — shifting high-volume SKUs to FBA directly reduces cancellation leakage. `Maharashtra` (**₹122.3 L**) and `Karnataka` (**₹96.5 L**) lead states.

## 2. Artifacts
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Amazon_India_Custom.ipynb](python/Amazon_India_Custom.ipynb) | Excel: [Amazon_India_Aggregated_BI.xlsx](data/powerbi_tableau_import/Amazon_India_Aggregated_BI.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Amazon India Dashboard](dashboards/Amazon_India_Dashboard_Custom.png)
