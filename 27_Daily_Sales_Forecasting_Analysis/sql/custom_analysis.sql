-- =====================================================================
-- custom_analysis.sql | Project 09: Sales Forecasting (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_days,
       ROUND(SUM(daily_sales), 2) AS total_sales_usd,
       ROUND(AVG(daily_sales), 2) AS avg_daily_sales_usd,
       ROUND(AVG(CASE WHEN promo_active = 1 THEN daily_sales END), 2) AS avg_promo_sales_usd,
       ROUND(AVG(CASE WHEN promo_active = 0 THEN daily_sales END), 2) AS avg_nonpromo_sales_usd,
       ROUND(AVG(CASE WHEN is_weekend = 1 THEN daily_sales END), 2) AS avg_weekend_sales_usd,
       ROUND(AVG(CASE WHEN is_weekend = 0 THEN daily_sales END), 2) AS avg_weekday_sales_usd
FROM daily_sales;
