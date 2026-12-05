-- =====================================================================
-- custom_analysis.sql | Project 05: Order Fulfillment (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Audits & isolates synthetic ship_date < order_date anomalies.
-- =====================================================================

-- name: dq_audit_summary
SELECT 'orders_rows' AS check_name, COUNT(*) AS row_count, 'Total orders' AS notes FROM orders
UNION ALL
SELECT 'order_details_rows', COUNT(*), 'Total line items' FROM order_details
UNION ALL
SELECT 'ship_before_order_anomalies', SUM(CASE WHEN ship_before_order_flag = 1 THEN 1 ELSE 0 END), 'Synthetic anomaly: ship_date < order_date' FROM orders;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       ROUND(SUM(od.line_total), 2) AS gross_line_revenue_usd,
       ROUND(100.0 * AVG(CASE WHEN o.status = 'Delivered' THEN 1.0 ELSE 0.0 END), 2) AS delivered_rate_pct,
       ROUND(AVG(CASE WHEN o.ship_before_order_flag = 0 THEN o.delivery_days END), 2) AS valid_avg_ship_days,
       SUM(o.ship_before_order_flag) AS invalid_date_orders
FROM orders o
JOIN order_details od ON od.order_id = o.order_id;

-- name: fulfillment_by_status
SELECT status,
       COUNT(*) AS orders,
       ROUND(SUM(total_amount), 2) AS total_amount_usd
FROM orders
GROUP BY status
ORDER BY orders DESC;

-- name: ship_mode_breakdown
SELECT ship_mode,
       COUNT(*) AS orders,
       ROUND(AVG(CASE WHEN ship_before_order_flag = 0 THEN delivery_days END), 2) AS valid_avg_ship_days
FROM orders
GROUP BY ship_mode
ORDER BY orders DESC;
