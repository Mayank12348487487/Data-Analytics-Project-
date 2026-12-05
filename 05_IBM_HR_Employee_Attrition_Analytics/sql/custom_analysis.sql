-- =====================================================================
-- custom_analysis.sql | HR Attrition Analytics (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: IBM HR Attrition dataset is USD monthly income (corrected from ₹).
-- =====================================================================

-- name: dq_audit_summary
SELECT 'total_employee_rows' AS check_name, COUNT(*) AS row_count, 'Verified 1,470 records' AS notes FROM hr_employees
UNION ALL
SELECT 'null_monthly_income', SUM(CASE WHEN MonthlyIncome IS NULL THEN 1 ELSE 0 END), 'Numeric completeness check' FROM hr_employees
UNION ALL
SELECT 'attrition_yes_count', SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END), 'Target class count' FROM hr_employees;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_employees,
       SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS attrited_employees,
       SUM(CASE WHEN Attrition = 'No' THEN 1 ELSE 0 END) AS active_employees,
       ROUND(100.0 * AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS attrition_rate_pct,
       ROUND(AVG(Age), 2) AS avg_age,
       ROUND(AVG(MonthlyIncome), 2) AS avg_monthly_income_usd,
       ROUND(AVG(YearsAtCompany), 2) AS avg_tenure_years,
       ROUND(100.0 * AVG(CASE WHEN OverTime = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS overtime_pct
FROM hr_employees;

-- name: attrition_by_overtime_and_dept
SELECT Department,
       OverTime,
       COUNT(*) AS employees,
       SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS attritions,
       ROUND(100.0 * AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS attrition_rate_pct,
       ROUND(AVG(MonthlyIncome), 0) AS avg_income_usd
FROM hr_employees
GROUP BY Department, OverTime
ORDER BY attrition_rate_pct DESC;

-- name: attrition_by_job_role
SELECT JobRole,
       COUNT(*) AS employees,
       SUM(CASE WHEN Attrition = 'Yes' THEN 1 ELSE 0 END) AS attritions,
       ROUND(100.0 * AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS attrition_rate_pct,
       ROUND(AVG(MonthlyIncome), 0) AS avg_income_usd,
       ROUND(AVG(JobSatisfaction), 2) AS avg_job_satisfaction
FROM hr_employees
GROUP BY JobRole
ORDER BY attrition_rate_pct DESC;

-- name: attrition_by_salary_and_age_band
SELECT "Salary Band" AS salary_band,
       "Age Bracket" AS age_bracket,
       COUNT(*) AS employees,
       ROUND(100.0 * AVG(CASE WHEN Attrition = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS attrition_rate_pct
FROM hr_employees
GROUP BY salary_band, age_bracket
ORDER BY attrition_rate_pct DESC;
