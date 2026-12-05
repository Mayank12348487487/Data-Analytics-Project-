# Olist Brazilian E-Commerce Marketplace — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Business Problem & Audit Findings
- **Problem:** Evaluate marketplace GMV, freight burden, logistics SLA performance, seller footprint, and customer review sensitivity across 8 relational tables (`567,339` total rows).
- **Audit Fixes:** Original repo lacked Python ETL scripts, SQL validation queries, and `Screenshots/`. Note that `on_time_delivery` in `cleaned_orders.csv` is stored as text (`"On Time"` / late), and total GMV (`price + freight_value`) is **R$15.84M** (`R$13.59M` product sales + `R$2.25M` freight) across `98,666` orders and `95,420` unique buyers (`customer_unique_id`).

## 2. Verified Insights & Recommendations
- **Logistics Drives CSAT:** Orders delivered On-Time / Early (`n=88,658`) average **4.29★**, dropping to **3.18★** when 1–7 days late (`n=4,428`) and collapsing to **1.73★** when 8+ days late (`n=3,273`). Overall on-time delivery is **90.08%** (avg **12.47 days**).
- **Geographic & Category Concentration:** `SP` leads GMV (`R$5.92M`), while `Health Beauty` (`R$1.44M`), `Watches Gifts` (`R$1.31M`), and `Bed Bath Table` (`R$1.24M`) top category demand.
- **Payment Behavior:** Credit cards account for **78.5%** of payment value (averaging **3.5** installments), followed by Boleto (**17.9%**).
- **Recommendations:** Enforce seller dispatch SLAs to curb 8+ day delays, deploy regional fulfillment hubs outside SP to reduce freight ratios, and promote installment-enabled credit checkout.

## 3. Artifacts & Dashboard
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Olist_Marketplace_Custom.ipynb](python/Olist_Marketplace_Custom.ipynb) | Excel: [Olist_Aggregated_BI_Model.xlsx](data/powerbi_tableau_import/Olist_Aggregated_BI_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Olist Marketplace Dashboard](dashboards/Olist_Marketplace_Dashboard_Custom.png)
