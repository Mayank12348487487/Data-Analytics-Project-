-- =====================================================================
-- custom_analysis.sql | FNP India Gifting Sales (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'orders_rows' AS check_name, COUNT(*) AS row_count, 'Total FNP orders' AS notes FROM orders
UNION ALL
SELECT 'customers_rows', COUNT(*), 'Unique FNP customers' FROM customers
UNION ALL
SELECT 'products_rows', COUNT(*), 'Unique FNP SKUs' FROM products
UNION ALL
SELECT 'negative_delivery_days', SUM(CASE WHEN delivery_days < 0 THEN 1 ELSE 0 END), 'Delivery date earlier than order date anomaly' FROM orders;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT o.Order_ID) AS total_orders,
       COUNT(DISTINCT o.Customer_ID) AS active_customers,
       ROUND(SUM(o.Quantity * p.price_inr), 2) AS total_revenue_inr,
       ROUND(SUM(o.Quantity * p.price_inr) / COUNT(DISTINCT o.Order_ID), 2) AS avg_order_value_inr,
       ROUND(AVG(o.delivery_days), 2) AS avg_delivery_days,
       SUM(o.Quantity) AS total_units_sold
FROM orders o
JOIN products p ON p.Product_ID = o.Product_ID;

-- name: revenue_by_occasion
SELECT o.Occasion,
       COUNT(*) AS orders,
       SUM(o.Quantity) AS units,
       ROUND(SUM(o.Quantity * p.price_inr), 2) AS revenue_inr,
       ROUND(100.0 * SUM(o.Quantity * p.price_inr) / (SELECT SUM(o2.Quantity * p2.price_inr) FROM orders o2 JOIN products p2 ON p2.Product_ID = o2.Product_ID), 2) AS revenue_share_pct
FROM orders o
JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY o.Occasion
ORDER BY revenue_inr DESC;

-- name: revenue_by_category
SELECT p.Category,
       COUNT(*) AS orders,
       SUM(o.Quantity) AS units,
       ROUND(SUM(o.Quantity * p.price_inr), 2) AS revenue_inr,
       ROUND(AVG(p.price_inr), 2) AS avg_sku_price_inr
FROM orders o
JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY p.Category
ORDER BY revenue_inr DESC;

-- name: top_cities
SELECT c.City,
       COUNT(DISTINCT o.Order_ID) AS orders,
       ROUND(SUM(o.Quantity * p.price_inr), 2) AS revenue_inr,
       ROUND(AVG(o.delivery_days), 2) AS avg_delivery_days
FROM orders o
JOIN customers c ON c.Customer_ID = o.Customer_ID
JOIN products p ON p.Product_ID = o.Product_ID
GROUP BY c.City
ORDER BY revenue_inr DESC
LIMIT 10;
