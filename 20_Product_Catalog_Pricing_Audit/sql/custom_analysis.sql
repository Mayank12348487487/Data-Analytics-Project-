-- =====================================================================
-- custom_analysis.sql | Project 02: Product Catalog Audit (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_skus,
       SUM(CASE WHEN is_active = 1 THEN 1 ELSE 0 END) AS active_skus,
       ROUND(AVG(unit_price), 2) AS avg_unit_price_usd,
       ROUND(AVG(margin_pct), 2) AS avg_gross_margin_pct,
       SUM(stock_quantity) AS total_stock_units,
       ROUND(SUM(unit_price * stock_quantity), 2) AS stock_retail_value_usd,
       SUM(CASE WHEN unit_price <= cost_price THEN 1 ELSE 0 END) AS negative_margin_skus,
       SUM(CASE WHEN stock_quantity = 0 THEN 1 ELSE 0 END) AS zero_stock_skus
FROM products;

-- name: category_margin_audit
SELECT category,
       COUNT(*) AS skus,
       ROUND(AVG(unit_price), 2) AS avg_price_usd,
       ROUND(AVG(margin_pct), 2) AS avg_margin_pct,
       SUM(stock_quantity) AS stock_units,
       ROUND(AVG(rating), 2) AS avg_rating
FROM products
GROUP BY category
ORDER BY avg_margin_pct DESC;
