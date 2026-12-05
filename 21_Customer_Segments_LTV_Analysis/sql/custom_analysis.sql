-- =====================================================================
-- custom_analysis.sql | Project 03: Customer Analysis (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_customers,
       ROUND(SUM(total_spent), 2) AS total_spent_usd,
       ROUND(AVG(total_spent), 2) AS avg_ltv_usd,
       SUM(total_orders) AS total_orders,
       ROUND(AVG(loyalty_points), 0) AS avg_loyalty_points,
       COUNT(DISTINCT country) AS countries
FROM customers;

-- name: segment_summary
SELECT segment,
       COUNT(*) AS customers,
       ROUND(SUM(total_spent), 2) AS total_spent_usd,
       ROUND(AVG(total_spent), 2) AS avg_ltv_usd,
       ROUND(AVG(total_orders), 1) AS avg_orders
FROM customers
GROUP BY segment
ORDER BY total_spent_usd DESC;

-- name: country_summary
SELECT country,
       COUNT(*) AS customers,
       ROUND(SUM(total_spent), 2) AS total_spent_usd
FROM customers
GROUP BY country
ORDER BY total_spent_usd DESC;
