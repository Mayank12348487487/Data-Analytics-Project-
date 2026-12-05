# Telecom Customer Churn & Retention ROI — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

---

## 1. Business Problem Statement
A telecom subscription provider loses **24.15%** of its 6,000 customers (`1,449` churned), bleeding **$116,500/month ($1.40M annualized)** in recurring revenue. Leadership needs to understand which contract, service, billing, and support friction factors drive churn, deploy a leak-free predictive model, and quantify retention campaign ROI before allocating outreach budgets.

---

## 2. Dataset Information
- **Source:** Synthetic telecom customer & support ticket tables (`../data/raw/customers.csv`: 6,025 raw rows; `support_tickets.csv`: 7,178 rows).
- **Data Dictionary & BI Specs:** [DATA_DICTIONARY_AND_BI_SPECS.md](bi_specs/DATA_DICTIONARY_AND_BI_SPECS.md) | [POWERBI_AND_TABLEAU_MEASURES.md](bi_specs/POWERBI_AND_TABLEAU_MEASURES.md).

---

## 3. Data Cleaning & Audit (`sql/01_schema_and_cleaning.sql`)
- Deduplicated **25 duplicate `customer_id` rows** via `ROW_NUMBER() OVER (PARTITION BY customer_id)`.
- Imputed **16 blank `total_charges`** to `0.0` (verified 100% have `tenure_months = 0`).
- **New Audit Fix:** Standardized **1,385 inconsistent `"No internet service"` labels** across `online_security`, `tech_support`, and `streaming_tv` to `"No internet"`.
- Engineered `addon_count` (0–3 value-add services), `is_autopay`, and `sla_breach_48h` (`resolution_hours > 48`).

---

## 4. SQL, Python & Notebook Artifacts
- SQL: [`01_schema_and_cleaning.sql`](sql/01_schema_and_cleaning.sql) & [`02_custom_churn_queries.sql`](sql/02_custom_churn_queries.sql)
- Python ETL & Modeling: [`rebuild_pipeline.py`](python/rebuild_pipeline.py), [`custom_churn_modeling.py`](python/custom_churn_modeling.py)
- Executed Notebook: [`Telecom_Churn_Analysis_Custom.ipynb`](python/Telecom_Churn_Analysis_Custom.ipynb)
- Clean Excel Import Workbook: [`Telecom_Churn_Clean_Model.xlsx`](data/powerbi_tableau_import/Telecom_Churn_Clean_Model.xlsx)

---

## 5. Redesigned Dashboards (`dashboards/`)
![Page 1 Churn Overview](dashboards/Page1_Churn_Overview_Dashboard.png)
![Page 2 Churn Drivers and Model](dashboards/Page2_Churn_Drivers_and_Model_Dashboard.png)
![Page 3 Retention ROI and Watchlist](dashboards/Page3_Retention_ROI_and_Watchlist_Dashboard.png)

---

## 6. Verified Insights & Recommendations
1. **Contract & Early-Tenure Risk:** Month-to-month contracts in Year 1 (`0-12m`) churn at **47.78%** (647/1,354) vs. **0.59%** for loyal `49+m` two-year contracts. Year-1 subscribers represent **46.3%** (671/1,449) of all churn.
2. **Fiber Add-On Stickiness (New Insight):** Among Fiber optic subscribers, churn falls from **43.38%** (0 add-ons) to **39.74%** (1 add-on), **32.39%** (2 add-ons), and **21.43%** (3 add-ons) — cutting churn in half.
3. **Support Tickets vs. 48h SLA Breach:** Customers with 0 tickets churn at **17.03%** vs. **~27.6%** for ticket raisers; >48h SLA breaches occur on **2.97%** (213/7,178) of tickets.
4. **Leak-Free ML Model:** 5-fold Stratified OOF Logistic Regression achieves **0.8649 ROC-AUC** (outperforming Gradient Boosting **0.8557**) and captures **54.3%** of churners in the top 20% riskiest accounts (**2.72x lift**).
5. **Selective Retention ROI:** Targeting High-risk active subscribers (`392` accounts, `$34,987/mo` MRR) yields **+192.4% ROI (`+$21,949` net benefit)**, whereas untargeted outreach to all `4,551` active customers destroys value (**-31.3% ROI, `-$31,276`**).
6. **Recommendations:** Bundle Tech Support + Online Security free for 90 days on new Fiber Month-to-month signups; deploy a 12-month upgrade credit at Month 2–3; nudge Electronic Check payers (**28.78%** churn) onto Auto-Pay (**21.9%–22.6%** churn); hand the **110 rule-based watchlist** & **392 ML High-risk active** accounts to retention agents.
