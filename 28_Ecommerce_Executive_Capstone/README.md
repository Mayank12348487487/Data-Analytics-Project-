# Project 10: E-Commerce Executive Capstone — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

- **Gap & Reconciliation Audit:** Restored missing SQL, Python, BI workbook, and Dashboard layers. Reconciled CSV schemas against `volume1/README.md` (which match actual headers, unlike `project_10/README.md`). Flagged synthetic table mismatch: `orders.total` sums to **$10.22M ($10,223,124.65)** whereas `order_items.line_total` sums to **$28.88M ($28,876,557.19)**, plus `ship_date < order_date` anomalies.
- **Verified KPIs:** **20,000 orders**, **4,903 active buyers** (of 5,000 registered), **$511.16** avg order total, **43.21%** delivered rate, **50,000 line items**, **1,000 SKUs**.
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Ecommerce_Capstone_Aggregated_BI.xlsx](data/powerbi_tableau_import/Ecommerce_Capstone_Aggregated_BI.xlsx)

![E-Commerce Capstone Dashboard](dashboards/Ecommerce_Capstone_Dashboard_Custom.png)
