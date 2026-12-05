-- =====================================================================
-- custom_analysis.sql | Sales & Customer Analytics Pipeline (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT order_id) AS total_orders,
       SUM(CASE WHEN order_status = 'Completed' THEN 1 ELSE 0 END) AS completed_orders,
       ROUND(100.0 * AVG(CASE WHEN order_status IN ('Cancelled', 'Returned') THEN 1.0 ELSE 0.0 END), 2) AS lost_order_pct,
       ROUND(SUM(CASE WHEN order_status = 'Completed' THEN net_revenue ELSE 0 END), 2) AS net_revenue_usd,
       ROUND(SUM(CASE WHEN order_status = 'Completed' THEN quantity * p.unit_cost ELSE 0 END), 2) AS total_cost_usd,
       ROUND(SUM(CASE WHEN order_status = 'Completed' THEN net_revenue - quantity * p.unit_cost ELSE 0 END), 2) AS net_profit_usd
FROM orders o
JOIN products p ON p.product_id = o.product_id;

-- name: category_profitability
SELECT p.category,
       COUNT(*) AS completed_orders,
       ROUND(SUM(o.net_revenue), 2) AS revenue_usd,
       ROUND(SUM(o.net_revenue - o.quantity * p.unit_cost), 2) AS profit_usd,
       ROUND(100.0 * SUM(o.net_revenue - o.quantity * p.unit_cost) / NULLIF(SUM(o.net_revenue), 0), 2) AS margin_pct
FROM orders o
JOIN products p ON p.product_id = o.product_id
WHERE o.order_status = 'Completed'
GROUP BY p.category
ORDER BY revenue_usd DESC;

-- name: order_quality_by_category
SELECT p.category,
       COUNT(*) AS total_orders,
       SUM(CASE WHEN o.order_status IN ('Cancelled', 'Returned') THEN 1 ELSE 0 END) AS lost_orders,
       ROUND(100.0 * AVG(CASE WHEN o.order_status IN ('Cancelled', 'Returned') THEN 1.0 ELSE 0.0 END), 2) AS lost_rate_pct
FROM orders o
JOIN products p ON p.product_id = o.product_id
GROUP BY p.category
ORDER BY lost_rate_pct DESC;
