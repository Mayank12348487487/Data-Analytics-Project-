# Project 05: Order Fulfillment Analysis — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

- **Gap & Anomaly Audit:** Restored missing SQL, Python, BI workbook, and Dashboard layers. Audited synthetic anomalies: **2,473 joined line items** have `ship_date < order_date`, and **162 orders** in `orders.csv` (`2,000` total) have no line items in `order_details.csv` (`1,838` matched orders).
- **Verified KPIs:** **1,838 matched orders**, **$3,616,957.83 ($3.62M)** gross line revenue, **48.54%** delivered rate, **124.81 days** avg ship delay (on valid positive-date orders).
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Order_Fulfillment_Clean_Model.xlsx](data/powerbi_tableau_import/Order_Fulfillment_Clean_Model.xlsx)

![Order Fulfillment Dashboard](dashboards/Order_Fulfillment_Dashboard_Custom.png)
