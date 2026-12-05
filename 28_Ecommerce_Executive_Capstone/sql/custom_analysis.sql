-- =====================================================================
-- custom_analysis.sql | Project 10: E-Commerce Capstone (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Restores missing SQL/Python/BI deliverables & isolates date anomalies.
-- =====================================================================

-- name: dq_audit_summary
SELECT 'customers_rows' AS check_name, COUNT(*) AS row_count, 'Registered customers' AS notes FROM customers
UNION ALL
SELECT 'products_rows', COUNT(*), 'Catalog SKUs' FROM products
UNION ALL
SELECT 'orders_rows', COUNT(*), 'Total orders' FROM orders
UNION ALL
SELECT 'order_items_rows', COUNT(*), 'Order line items' FROM order_items
UNION ALL
SELECT 'ship_before_order_anomalies', SUM(CASE WHEN ship_before_order_flag = 1 THEN 1 ELSE 0 END), 'Synthetic anomaly: ship_date < order_date' FROM orders;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       COUNT(DISTINCT o.customer_id) AS ordering_customers,
       ROUND(SUM(o.total), 2) AS total_order_total_usd,
       ROUND(AVG(o.total), 2) AS avg_order_total_usd,
       ROUND(100.0 * AVG(CASE WHEN o.status = 'Delivered' THEN 1.0 ELSE 0.0 END), 2) AS delivered_pct,
       (SELECT ROUND(SUM(oi.line_total), 2) FROM order_items oi) AS total_line_items_usd
FROM orders o;

-- name: category_revenue_and_margin
SELECT p.category,
       COUNT(*) AS line_items,
       SUM(oi.quantity) AS units_sold,
       ROUND(SUM(oi.line_total), 2) AS line_revenue_usd,
       ROUND(SUM(oi.quantity * p.cost), 2) AS total_cost_usd,
       ROUND(SUM(oi.line_total - oi.quantity * p.cost), 2) AS est_profit_usd
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
GROUP BY p.category
ORDER BY line_revenue_usd DESC;

-- name: channel_ltv_performance
SELECT c.acquisition_channel,
       COUNT(DISTINCT c.customer_id) AS customers,
       ROUND(SUM(o.total), 2) AS total_revenue_usd,
       COUNT(DISTINCT o.order_id) AS orders
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
GROUP BY c.acquisition_channel
ORDER BY total_revenue_usd DESC;
