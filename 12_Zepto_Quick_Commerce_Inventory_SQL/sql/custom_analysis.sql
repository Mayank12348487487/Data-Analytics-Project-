-- =====================================================================
-- custom_analysis.sql | Zepto India Quick-Commerce Inventory & Pricing
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'raw_rows' AS check_name, COUNT(*) AS row_count, 'Cleaned Zepto SKUs (mrp>0)' AS notes FROM zepto_clean
UNION ALL
SELECT 'out_of_stock_skus', SUM(CASE WHEN out_of_stock = 1 THEN 1 ELSE 0 END), 'SKUs currently out of stock' FROM zepto_clean
UNION ALL
SELECT 'duplicate_product_names', COUNT(*) - COUNT(DISTINCT name), 'Same product across different pack weights' FROM zepto_clean;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_skus,
       COUNT(DISTINCT Category) AS total_categories,
       ROUND(SUM(discounted_price_inr * availableQuantity), 2) AS est_inventory_value_inr,
       ROUND(SUM(mrp_inr * availableQuantity), 2) AS est_mrp_value_inr,
       ROUND(AVG(discountPercent), 2) AS avg_discount_pct,
       ROUND(100.0 * AVG(out_of_stock), 2) AS stockout_sku_pct,
       SUM(CASE WHEN out_of_stock = 1 AND mrp_inr > 300 THEN 1 ELSE 0 END) AS high_mrp_stockouts
FROM zepto_clean;

-- name: category_inventory_and_discount
SELECT Category,
       COUNT(*) AS sku_count,
       SUM(availableQuantity) AS total_units_available,
       ROUND(SUM(discounted_price_inr * availableQuantity), 2) AS est_inventory_value_inr,
       ROUND(AVG(discountPercent), 2) AS avg_discount_pct,
       ROUND(100.0 * AVG(out_of_stock), 2) AS stockout_pct,
       ROUND(SUM(weightInGms * availableQuantity) / 1000.0, 1) AS total_weight_kg
FROM zepto_clean
GROUP BY Category
ORDER BY est_inventory_value_inr DESC;

-- name: high_mrp_stockout_alerts
SELECT Category,
       name,
       mrp_inr,
       discounted_price_inr,
       discountPercent,
       weightInGms
FROM zepto_clean
WHERE out_of_stock = 1 AND mrp_inr > 300
ORDER BY mrp_inr DESC
LIMIT 15;

-- name: value_per_gram_leaders
SELECT Category,
       name,
       weightInGms,
       discounted_price_inr,
       ROUND(discounted_price_inr / NULLIF(weightInGms, 0), 4) AS price_per_gram_inr
FROM zepto_clean
WHERE weightInGms >= 100
ORDER BY price_per_gram_inr ASC
LIMIT 15;
