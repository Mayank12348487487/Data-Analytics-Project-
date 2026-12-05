# IBM HR Workforce & Attrition Analytics — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Business Problem & Audit Findings
- **Problem:** Identify key drivers of employee attrition (**16.12%**, 237/1,470 employees) across job roles, overtime, compensation, and tenure.
- **Audit Fixes:** Original repo lacked SQL queries, `Screenshots/`, and had a broken hardcoded Windows path (`c:\Users\parag\Music\...`) in `process_hr_data.py`, plus displayed IBM US `MonthlyIncome` in `₹` (`₹6.50K`). Corrected to **USD (`$6,502.93` avg)** and added statistical hypothesis tests.

## 2. Verified Insights & Recommendations
- **OverTime Is the Strongest Operational Trigger:** Chi-Square $\chi^2 = 87.56$ ($p = 8.16 \times 10^{-21}$). Sales with OverTime experiences **37.50%** attrition vs **13.84%** without; R&D OverTime **27.31%** vs **8.55%**.
- **Compensation Gap:** Mann-Whitney $U$ test confirms significant pay gap ($p = 2.95 \times 10^{-14}$): median income for retained staff is **$5,204/mo** vs **$3,202/mo** for attrited staff; Low salary band (<$5K) turns over at **21.8%**.
- **High-Risk Roles & Early Tenure:** `Sales Representative` (**39.76%**), `Laboratory Technician` (**23.94%**), and `Human Resources` (**23.08%**) lead attrition; `0–2 years` tenure churns at **29.8%**.
- **Recommendations:** Cap overtime in Sales & Lab Tech, benchmark base pay for <$5K roles, and introduce 90/180-day onboarding mentorship.

## 3. Artifacts & Dashboard
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [HR_Attrition_Analysis_Custom.ipynb](python/HR_Attrition_Analysis_Custom.ipynb) | Excel: [HR_Attrition_Clean_Model.xlsx](data/powerbi_tableau_import/HR_Attrition_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![HR Attrition Dashboard](dashboards/HR_Attrition_Dashboard_Custom.png)
