# PhonePe Digital Payments Analytics — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Fixes Applied:** Extracted clean CSVs (`phonepe_users_clean.csv`, `phonepe_transactions_clean.csv`) from the 22 MB `.xlsx` binary, built a reproducible SQLite pipeline (`sql/custom_analysis.sql`), added Data Dictionary & DAX/Tableau specs, and reconciled active transacting users (**100,761** transacting vs **110,002** registered vs "108K" claimed in original README).
- **Verified KPIs:** **300,000 transactions**, **₹3.47 Billion (₹347.43 Cr)** Total Payment Value (TPV), **₹11,581** avg ticket size, **96.00%** payment success rate.
- **Key Insights:** `Loans` drives **72.89% of TPV** (**₹253.25 Cr**, avg ticket ₹50,650), whereas `Money_Transfer` leads volume (`150,000` tx = 50% of count, **₹37.82 Cr**). Among the 12,007 non-successful transactions (4.00%), `Server error` (`4,053`), `Wrong PIN` (`3,315`), and `Insufficient amount` (`3,304`) account for 88.9% of failures. `Gen X` (**₹130.2 Cr**) and `Millennials` (**₹128.4 Cr**) contribute 74.4% of TPV.

## 2. Artifacts
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [PhonePe_Analysis_Custom.ipynb](python/PhonePe_Analysis_Custom.ipynb) | Excel: [PhonePe_Aggregated_BI_Model.xlsx](data/powerbi_tableau_import/PhonePe_Aggregated_BI_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![PhonePe Executive Dashboard](dashboards/PhonePe_Executive_Dashboard_Custom.png)
