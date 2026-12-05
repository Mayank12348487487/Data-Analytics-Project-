-- =====================================================================
-- custom_analysis.sql | Project 04: Monthly Sales Dashboard (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT month) AS months_covered,
       ROUND(SUM(total_revenue), 2) AS total_revenue_usd,
       SUM(total_orders) AS total_orders,
       SUM(total_units) AS total_units,
       ROUND(SUM(total_revenue) / SUM(total_orders), 2) AS blended_aov_usd,
       SUM(new_customers) AS new_customers_acquired,
       SUM(returns) AS total_returns
FROM monthly_sales;

-- name: region_performance
SELECT region,
       ROUND(SUM(total_revenue), 2) AS revenue_usd,
       SUM(total_orders) AS orders,
       SUM(returns) AS returns,
       ROUND(100.0 * SUM(returns) / SUM(total_orders), 2) AS return_rate_pct
FROM monthly_sales
GROUP BY region
ORDER BY revenue_usd DESC;
