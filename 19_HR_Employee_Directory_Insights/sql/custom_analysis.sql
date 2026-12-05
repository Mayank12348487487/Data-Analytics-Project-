-- =====================================================================
-- custom_analysis.sql | Project 01: HR Employee Directory (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Original repo omitted solution.sql, dashboard.pbit, analysis.ipynb.
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_employees,
       SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_employees,
       SUM(CASE WHEN is_active = 0 THEN 1 ELSE 0 END) AS inactive_employees,
       ROUND(100.0 * AVG(is_active), 2) AS active_rate_pct,
       ROUND(AVG(salary), 2) AS avg_salary_usd,
       ROUND(MIN(salary), 2) AS min_salary_usd,
       ROUND(MAX(salary), 2) AS max_salary_usd,
       COUNT(DISTINCT department) AS departments,
       COUNT(DISTINCT city) AS cities
FROM employees;

-- name: department_headcount_and_pay
SELECT department,
       COUNT(*) AS headcount,
       SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_count,
       ROUND(AVG(salary), 2) AS avg_salary_usd,
       ROUND(SUM(CASE WHEN is_active = 1 THEN salary ELSE 0 END), 2) AS active_payroll_usd
FROM employees
GROUP BY department
ORDER BY headcount DESC;

-- name: city_headcount
SELECT city,
       COUNT(*) AS headcount,
       ROUND(AVG(salary), 2) AS avg_salary_usd
FROM employees
GROUP BY city
ORDER BY headcount DESC;
