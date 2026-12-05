-- =====================================================================
-- custom_analysis.sql | Olist E-Commerce Marketplace (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'orders_rows' AS check_name, COUNT(*) AS row_count, 'Cleaned orders' AS notes FROM orders
UNION ALL
SELECT 'order_items_rows', COUNT(*), 'Cleaned order items' FROM order_items
UNION ALL
SELECT 'customers_rows', COUNT(*), 'Cleaned customer records' FROM customers
UNION ALL
SELECT 'reviews_rows', COUNT(*), 'Cleaned review records' FROM reviews
UNION ALL
SELECT 'missing_category_english', SUM(CASE WHEN product_category_name_english IS NULL OR TRIM(product_category_name_english) = '' THEN 1 ELSE 0 END), 'Products missing English category' FROM products;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT o.order_id) AS total_orders,
       COUNT(DISTINCT c.customer_unique_id) AS unique_buyers,
       ROUND(SUM(oi.total_item_value), 2) AS total_gmv_brl,
       ROUND(SUM(oi.price), 2) AS total_product_sales_brl,
       ROUND(SUM(oi.freight_value), 2) AS total_freight_brl,
       ROUND(100.0 * AVG(CASE WHEN o.on_time_delivery = 'On Time' THEN 1.0 ELSE 0.0 END), 2) AS on_time_delivery_pct,
       ROUND(AVG(o.actual_delivery_days), 2) AS avg_delivery_days,
       (SELECT ROUND(AVG(review_score), 2) FROM reviews) AS avg_review_score,
       (SELECT COUNT(DISTINCT seller_id) FROM sellers) AS active_sellers
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id;

-- name: top_categories_by_gmv
SELECT COALESCE(NULLIF(TRIM(p.product_category_name_english), ''), 'uncategorized') AS category,
       COUNT(DISTINCT oi.order_id) AS orders,
       COUNT(*) AS items_sold,
       ROUND(SUM(oi.total_item_value), 2) AS gmv_brl,
       ROUND(AVG(oi.freight_value / NULLIF(oi.price, 0)) * 100, 2) AS avg_freight_to_price_pct
FROM order_items oi
JOIN products p ON p.product_id = oi.product_id
GROUP BY category
ORDER BY gmv_brl DESC
LIMIT 12;

-- name: state_performance_and_logistics
SELECT c.customer_state,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.total_item_value), 2) AS gmv_brl,
       ROUND(100.0 * AVG(CASE WHEN o.on_time_delivery = 'On Time' THEN 1.0 ELSE 0.0 END), 2) AS on_time_pct,
       ROUND(AVG(o.actual_delivery_days), 1) AS avg_delivery_days
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY c.customer_state
ORDER BY gmv_brl DESC
LIMIT 10;

-- name: payment_method_mix
SELECT payment_type,
       COUNT(*) AS payment_rows,
       ROUND(AVG(payment_installments), 2) AS avg_installments,
       ROUND(SUM(payment_value), 2) AS total_payment_brl,
       ROUND(100.0 * SUM(payment_value) / (SELECT SUM(payment_value) FROM payments), 2) AS share_pct
FROM payments
GROUP BY payment_type
ORDER BY total_payment_brl DESC;

-- name: delivery_delay_vs_review_score
SELECT CASE
           WHEN o.delivery_delay_days <= 0 THEN 'On-Time / Early'
           WHEN o.delivery_delay_days <= 7 THEN '1-7 Days Late'
           ELSE '8+ Days Late'
       END AS delay_bucket,
       COUNT(*) AS reviewed_orders,
       ROUND(AVG(r.review_score), 2) AS avg_review_score
FROM orders o
JOIN reviews r ON r.order_id = o.order_id
WHERE o.actual_delivery_days IS NOT NULL
GROUP BY delay_bucket
ORDER BY avg_review_score DESC;
