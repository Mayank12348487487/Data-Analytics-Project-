-- =====================================================================
-- custom_analysis.sql | Blinkit Quick-Commerce Analytics (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
--   rebuilt independently for educational/portfolio study with attribution)
-- Dialect: SQLite 3
-- =====================================================================

-- name: dq_audit_summary
SELECT 'orders_rows' AS check_name, COUNT(*) AS row_count, 'Verified order grain' AS notes FROM orders
UNION ALL
SELECT 'duplicate_orders', COUNT(*) - COUNT(DISTINCT order_id), 'Primary key uniqueness check' FROM orders
UNION ALL
SELECT 'null_reasons_if_delayed', SUM(CASE WHEN reasons_if_delayed IS NULL OR TRIM(reasons_if_delayed) = '' THEN 1 ELSE 0 END), 'Delivery delay reason completeness' FROM delivery
UNION ALL
SELECT 'orphan_order_items', COUNT(*), 'OrderItems without matching Order' FROM order_items oi LEFT JOIN orders o ON o.order_id = oi.order_id WHERE o.order_id IS NULL
UNION ALL
SELECT 'damaged_stock_rows', SUM(CASE WHEN damaged_stock > 0 THEN 1 ELSE 0 END), 'Inventory shrinkage events' FROM inventory;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       COUNT(DISTINCT o.customer_id) AS ordering_customers,
       (SELECT COUNT(*) FROM customers) AS registered_customers,
       ROUND(SUM(o.order_total), 2) AS total_revenue_inr,
       ROUND(AVG(o.order_total), 2) AS avg_order_value_inr,
       ROUND(100.0 * AVG(CASE WHEN d.delivery_status = 'On Time' THEN 1.0 ELSE 0.0 END), 2) AS on_time_delivery_pct,
       ROUND(AVG(d.delivery_time_minutes), 2) AS avg_delivery_minutes,
       ROUND(AVG(f.rating), 2) AS avg_csat_rating,
       (SELECT ROUND(SUM(spend), 2) FROM marketing) AS total_marketing_spend_inr,
       (SELECT ROUND(SUM(revenue_generated), 2) FROM marketing) AS marketing_attributed_rev_inr,
       (SELECT ROUND(SUM(revenue_generated) / NULLIF(SUM(spend), 0), 2) FROM marketing) AS blended_roas
FROM orders o
LEFT JOIN delivery d ON d.order_id = o.order_id
LEFT JOIN feedback f ON f.order_id = o.order_id;

-- name: category_profitability
SELECT p.category,
       COUNT(DISTINCT oi.order_id) AS orders_with_category,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS item_revenue_inr,
       ROUND(AVG(p.margin_percentage), 2) AS avg_margin_pct,
       ROUND(SUM(oi.quantity * oi.unit_price * p.margin_percentage / 100.0), 2) AS est_gross_profit_inr
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY item_revenue_inr DESC;

-- name: delivery_sla_and_csat
SELECT d.delivery_status,
       COALESCE(NULLIF(TRIM(d.reasons_if_delayed), ''), 'On Time') AS delay_reason,
       COUNT(*) AS orders,
       ROUND(AVG(d.delivery_time_minutes), 2) AS avg_delivery_mins,
       ROUND(AVG(d.distance_km), 2) AS avg_distance_km,
       ROUND(AVG(f.rating), 2) AS avg_csat
FROM delivery d
LEFT JOIN feedback f ON f.order_id = d.order_id
GROUP BY d.delivery_status, delay_reason
ORDER BY orders DESC;

-- name: marketing_channel_roi
SELECT channel,
       COUNT(*) AS campaign_days,
       SUM(impressions) AS impressions,
       SUM(clicks) AS clicks,
       SUM(conversions) AS conversions,
       ROUND(100.0 * SUM(clicks) / NULLIF(SUM(impressions), 0), 2) AS ctr_pct,
       ROUND(100.0 * SUM(conversions) / NULLIF(SUM(clicks), 0), 2) AS cvr_pct,
       ROUND(SUM(spend), 2) AS total_spend_inr,
       ROUND(SUM(revenue_generated), 2) AS total_rev_inr,
       ROUND(SUM(revenue_generated) / NULLIF(SUM(spend), 0), 2) AS channel_roas,
       ROUND(SUM(spend) / NULLIF(SUM(conversions), 0), 2) AS cac_inr
FROM marketing
GROUP BY channel
ORDER BY channel_roas DESC;

-- name: inventory_damage_by_category
SELECT p.category,
       SUM(i.stock_received) AS total_stock_received,
       SUM(i.damaged_stock) AS total_damaged_units,
       ROUND(100.0 * SUM(i.damaged_stock) / NULLIF(SUM(i.stock_received), 0), 2) AS damage_rate_pct
FROM inventory i
JOIN products p ON p.product_id = i.product_id
GROUP BY p.category
ORDER BY damage_rate_pct DESC;
