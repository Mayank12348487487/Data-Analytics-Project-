-- =====================================================================
-- custom_analysis.sql | Project 06: Regional Sales (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Adapted to actual CSV schema (year,month,region,revenue,profit_margin).
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT region) AS regions,
       ROUND(SUM(revenue), 2) AS total_revenue_usd,
       ROUND(SUM(revenue * profit_margin), 2) AS est_total_profit_usd,
       ROUND(100.0 * SUM(revenue * profit_margin) / SUM(revenue), 2) AS weighted_margin_pct,
       SUM(orders) AS total_orders,
       SUM(units_sold) AS total_units,
       SUM(returns) AS total_returns
FROM regional_sales;

-- name: region_breakdown
SELECT region,
       ROUND(SUM(revenue), 2) AS revenue_usd,
       ROUND(SUM(revenue * profit_margin), 2) AS est_profit_usd,
       ROUND(100.0 * SUM(revenue * profit_margin) / SUM(revenue), 2) AS weighted_margin_pct,
       SUM(orders) AS orders,
       ROUND(100.0 * SUM(returns) / SUM(orders), 2) AS return_rate_pct
FROM regional_sales
GROUP BY region
ORDER BY revenue_usd DESC;
