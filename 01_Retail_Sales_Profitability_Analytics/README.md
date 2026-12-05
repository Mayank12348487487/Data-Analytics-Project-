# Retail Sales & Profitability Analytics — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

---

## 1. Business Problem Statement
An Indian multi-category retail business (Technology, Furniture, Office Supplies across 10 cities) is growing top-line revenue steadily (**+18.30% YoY** in full Indian fiscal year `FY23-24`), yet company-wide net profit margin remains compressed at **8.28%**.

Management needs answers to four operational questions:
1. **Where is margin leaking?** How much gross revenue is eroded by discounting, and at what discount threshold do transactions turn unprofitable?
2. **Which categories and cities drive volume vs. margin?** Are high-revenue products and markets actually generating proportional profit?
3. **How seasonal is demand under the Indian Fiscal Year (Apr–Mar)?** What is the Q4 (Oct–Dec festive peak) concentration and Q1-2025 outlook?
4. **Which customers should be prioritized for retention or win-back**, and what is the quantified profit impact of enforcing discount governance?

---

## 2. Dataset Information
- **Source & Provenance:** Synthetic, seeded Indian retail dataset (INR) from `../data/raw/`, deliberately seeded with realistic data-quality defects.
- **Tables & Raw Volumes:**
  - `customers.csv`: 1,500 registered customers (`Consumer`, `Corporate`, `Home Office`) across 4 regions and 10 Indian cities.
  - `products.csv`: 60 SKUs across 3 categories (`Technology`, `Furniture`, `Office Supplies`) and 12 sub-categories.
  - `orders.csv`: 9,040 raw order rows (9,000 unique orders, Jan 2022 – Dec 2024).
  - `order_items.csv`: 16,758 line items (32,105 total units sold).
- **Clean Data Dictionary & Star Schema:** See [DATA_DICTIONARY.md](bi_specs/DATA_DICTIONARY.md) and [STAR_SCHEMA_AND_RELATIONSHIPS.md](bi_specs/STAR_SCHEMA_AND_RELATIONSHIPS.md).

---

## 3. Data Cleaning & Audit Steps (`sql/01_schema_and_cleaning.sql`)
Beyond the original pipeline checks, our expanded audit uncovered **two additional data governance issues**:

| Audit Check | Affected Rows | Resolution in Custom Pipeline |
|---|---|---|
| Duplicate `order_id` rows | 40 | Deduplicated via `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date)` keeping `rn = 1` |
| Messy `region` casing/whitespace (`'west'`, `' West '`) | 60 | Standardized via `TRIM()` and Title Case normalization |
| `NULL` discounts in `order_items` | 35 | Imputed to `0.0` and flagged via `discount_imputed_flag = 1` |
| **NEW: Orders dated prior to `raw_signup_date`** | **1,711 orders** | Retained for revenue accuracy; flagged (`pre_signup_anomaly = 1`) and reconciled via `effective_signup_date = MIN(raw_signup_date, first_order_date)` |
| **NEW: Zero-order registered customers** | **2 customers** | Retained in `dim_customer` with `is_active_buyer = 0` and excluded from active RFM `NTILE(5)` buckets so quintiles are not skewed |
| Orphan `order_items` / `orders` referential checks | 0 / 0 | Verified 100% referential integrity |

---

## 4. SQL Queries (`sql/`)
- [`01_schema_and_cleaning.sql`](sql/01_schema_and_cleaning.sql): Expanded 7-point DQ audit, normalized star-schema DDL (`dim_customer`, `dim_product`, `dim_date`, `fact_orders`, `fact_sales`), indexes, and unified `vw_retail_analytics` view.
- [`02_custom_business_queries.sql`](sql/02_custom_business_queries.sql): 10 original analytical queries using CTEs, `LAG`, `DENSE_RANK`, `NTILE`, running `SUM() OVER`, Indian FY mapping (`Apr–Mar`), SKU ABC/Pareto classification, and Laptop+Accessory basket attach rate.
- *Portability Note:* Written in SQLite 3; for PostgreSQL replace `strftime('%Y-%m', d)` with `TO_CHAR(d, 'YYYY-MM')` and `julianday` subtraction with `DATE_PART('day', a::timestamp - b::timestamp)`.

---

## 5. Python ETL, Analysis & Notebook (`python/`)
- [`rebuild_pipeline.py`](python/rebuild_pipeline.py): Reproducible ETL building `data/retail_analytics_custom.db`, star-schema CSVs (`data/clean/`), SQL outputs (`data/query_outputs/`), and the multi-sheet Excel import workbook (`data/powerbi_tableau_import/Retail_Sales_Clean_Model.xlsx`).
- [`custom_eda_and_modeling.py`](python/custom_eda_and_modeling.py): Runs non-parametric hypothesis tests (Spearman, Kruskal-Wallis, Mann-Whitney U with rank-biserial effect size, Chi-Square), 3 discount-cap policy simulations, 6-month hold-out seasonal-trend forecasting, and renders the 3 executive dashboard PNGs.
- [`Retail_Sales_Analysis_Custom.ipynb`](python/Retail_Sales_Analysis_Custom.ipynb): Executed Jupyter Notebook with full audit tables, statistical outputs, and simulations.

---

## 6. Redesigned Executive Dashboards (`dashboards/`)
All 3 dashboard pages follow a unified **Executive Slate & Teal** theme (`#0F2942`, `#0D9488`, `#D97706`, `#DC2626`) and carry the **`MY DATA ANALYTICS PORTFOLIO`** watermark.

### Page 1 — Executive Performance & Seasonality Overview
![Page 1 Executive Performance Dashboard](dashboards/Page1_Executive_Performance_Dashboard.png)

### Page 2 — Discount Leakage & Profitability Diagnostics
![Page 2 Discount Leakage and Profitability Dashboard](dashboards/Page2_Discount_Leakage_and_Profitability_Dashboard.png)

### Page 3 — Customer RFM Segmentation, CLV & Cohort Retention
![Page 3 Customer RFM and Retention Dashboard](dashboards/Page3_Customer_RFM_and_Retention_Dashboard.png)

---

## 7. Quantified Business Insights (Verified from Executed Outputs)
1. **Discount Leakage Absorbs More Than Total Net Profit:** Gross revenue is **₹32.80 Cr** (₹327,984,837), of which **₹3.01 Cr** (₹30,081,951 = **9.17%**) is given away as discounts, leaving **₹29.79 Cr** net revenue and **₹2.47 Cr** net profit (**8.28%** margin).
2. **10% Is the Profitability Cliff:**
   - `0%` discount (44.61% of lines): **16.68%** margin, **0.0%** loss lines (₹2.46 Cr profit).
   - `1–10%` discount (29.99% of lines): **9.93%** margin, **0.60%** loss lines (₹89.36 L profit).
   - `11–20%` discount (12.28% of lines): **-4.03%** margin, **38.63%** loss lines (**-₹12.58 L** net loss).
   - `21%+` discount (13.13% of lines): **-25.92%** margin, **83.95%** loss lines (**-₹75.95 L** net loss).
   - Across all 16,758 lines, **2,672 loss-making lines (15.94%)** erode **₹92.22 L** of profit. Discount rate vs. line margin has a strong negative correlation (**Spearman $r = -0.6716$, $p < 10^{-300}$**; Kruskal-Wallis $H = 8020.75$; Mann-Whitney rank-biserial effect size $r = 0.8431$).
3. **Volume vs. Margin Imbalance & Low Cross-Sell Attach Rate:**
   - **Laptops** generate **45.60%** of net revenue (₹13.58 Cr) at just **5.01%** margin, while **Bookcases** earn **2.16%** margin. Meanwhile **Accessories** earn **31.11%** margin yet contribute only **1.48%** of revenue — and only **11.47%** of laptop orders (152 of 1,325) include an accessory!
4. **Regional Efficiency Gap:** **Mumbai** leads revenue at **₹7.29 Cr** (24.48% share, 8.10% margin), whereas **Bengaluru** (#2 at ₹3.34 Cr) has the **lowest net margin (7.80%)** and **highest effective discount rate (9.70%)**. **Jaipur** achieves the **highest net margin (9.31%)** with the lowest effective discount (**7.81%**).
5. **Indian Fiscal Year & Festive Concentration:** Full fiscal year `FY23-24` grew **+18.30%** YoY (`₹8.80 Cr` -> `₹10.41 Cr`, margin improving `7.82%` -> `8.80%`). Note that `FY21-22` (3m) and `FY24-25` (9m YTD) are partial windows. Across all years, **Oct–Dec festive months** generate **34.50%** (₹10.28 Cr) of total revenue. Hold-out 6-month forecast achieves **13.47% MAPE**, projecting **₹2.92 Cr** total for Q1-2025 (Jan ₹88.8 L, Feb ₹90.4 L, Mar ₹1.13 Cr).
6. **Broad-Based Customer Base & Win-Back Pool:** Top 20% of active buyers generate **42.54%** of revenue (not an extreme 80/20 skew). However, **272 "At Risk (Win-Back Priority)"** customers represent **₹6.83 Cr** in historical net revenue.

---

## 8. Actionable Business Recommendations
1. **Enforce a 10% Standard Discount Guardrail (with Approval Workflow):**
   - Capping discounts at 10% lifts simulated net profit from **₹2.47 Cr** to **₹3.91 Cr (+58.64%)** at constant volume, and still delivers **₹3.86 Cr (+56.37%)** even under a conservative **-10% volume elasticity drop** on previously >10% discounted lines. Even a softer **15% cap** yields **+41.74%** profit uplift (₹3.49 Cr). Pilot via a regional A/B test in Bengaluru and Delhi (lowest-margin metros) before national rollout.
2. **Launch a "Laptop + Accessory" High-Margin Bundle:**
   - Lifting accessory attach rate on laptop orders from **11.47% to 25%** via bundled pricing (discounting the 31%-margin accessory rather than the 5%-margin laptop) protects order margin while boosting accessory contribution.
3. **Target the 272 At-Risk Customers Before Festive Peak:**
   - Deploy non-discount retention incentives (free Same-Day/Express shipping, priority support, early festive catalog access) to the **272 At-Risk** accounts (₹6.83 Cr historical value), reserving discounts strictly for <=10% thresholds.
4. **Align Working Capital & Inventory to Oct–Dec Festive Peak & Q1-2025 Forecast:**
   - Pre-position inventory ahead of October (34.5% of annual revenue in Q4) and staff Q1-2025 procurement around the **₹2.92 Cr** seasonal baseline.

---

## 9. Tools & Technologies Used
- **SQL (SQLite 3):** Star-schema DDL, data quality auditing, CTEs, window functions (`ROW_NUMBER`, `DENSE_RANK`, `LAG`, `NTILE`, running `SUM`), SQL views.
- **Python 3.14:** `pandas`, `numpy`, `scipy.stats` (Spearman, Kruskal-Wallis, Mann-Whitney U, Chi-Square), `scikit-learn` (`LinearRegression` seasonal-trend forecasting), `matplotlib`, `openpyxl`, `nbformat`.
- **BI Readiness (Power BI Desktop & Tableau):** Clean Excel/CSV star-schema export, Data Dictionary, DAX measures (`_Measures` + What-If parameter), custom JSON theme, and Tableau LOD calculated fields. *(Note: Static dashboard PNGs are rendered directly from the cleaned model; `.pbix` / `.twbx` files are not claimed as deployed.)*

---
