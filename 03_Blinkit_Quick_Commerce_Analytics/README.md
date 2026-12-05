# Blinkit Quick-Commerce Analytics — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Business Problem & Audit Findings
- **Problem:** Evaluate Blinkit quick-commerce revenue, category margins, delivery SLA performance, CSAT, inventory shrinkage, and marketing channel ROAS across 5,000 orders and 98,340 total rows.
- **Original Repo Audit Gaps:** `Screenshots/` folder missing; raw `blinkit_*.csv` gitignored (script skips); **major revenue reconciliation finding** — `Orders.csv` `SUM(order_total)` is **₹11.01M (₹11,009,308.50, AOV ₹2,201.86)** across **2,172 active ordering customers** (out of 2,500 registered), whereas `OrderItems.csv` sums to **₹4.97M (₹4,972,414.44)**, which the original README reported without reconciling the two tables.

## 2. Verified Insights & Recommendations
- **Category Profitability:** `Dairy & Breakfast` leads item revenue (**₹6.39 L**, 20% margin), while `Pet Care` generates the highest estimated gross profit (**₹1.89 L** at 35% margin). `Instant & Frozen Food` has the highest margin (**40%**) but lowest revenue (**₹3.07 L**).
- **Delivery SLA:** **69.40%** On-Time (`3,470` orders, 3.33★), `1,037` Slightly Delayed (3.39★), `493` Significantly Delayed (3.33★).
- **Marketing ROI:** Blended ROAS **1.97x** on **₹16.32M** spend (**₹32.19M** attributed revenue). **Email** leads ROAS (**2.05x**, CAC ₹53.53) vs App (**1.92x**, CAC ₹56.03).
- **Critical Shrinkage Alert:** Synthetic `Inventory.csv` shows **42.5%–68.2% damaged stock rates** (`Household Care` highest at **68.22%** = 8,210/12,034 units), indicating either cold-chain/handling failure or synthetic generation anomaly requiring warehouse audit.

## 3. Artifacts & Dashboard
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Blinkit_Analysis_Custom.ipynb](python/Blinkit_Analysis_Custom.ipynb) | Excel: [Blinkit_Clean_Model.xlsx](data/powerbi_tableau_import/Blinkit_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Blinkit Executive Dashboard](dashboards/Blinkit_Executive_Dashboard_Custom.png)
