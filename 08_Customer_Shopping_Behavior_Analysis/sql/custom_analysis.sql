-- =====================================================================
-- custom_analysis.sql | Customer Behavior Trend Analysis (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'total_rows' AS check_name, COUNT(*) AS row_count, '3,900 customer shopping rows' AS notes FROM customer_shopping
UNION ALL
SELECT 'null_review_rating_raw', SUM(CASE WHEN review_rating_missing = 1 THEN 1 ELSE 0 END), 'Imputed with category median in Python ETL' FROM customer_shopping
UNION ALL
SELECT 'duplicate_customer_id', COUNT(*) - COUNT(DISTINCT customer_id), 'Primary key uniqueness' FROM customer_shopping;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_customers,
       ROUND(SUM(purchase_amount), 2) AS total_revenue_usd,
       ROUND(AVG(purchase_amount), 2) AS avg_purchase_usd,
       ROUND(AVG(review_rating), 2) AS avg_review_rating,
       ROUND(100.0 * AVG(CASE WHEN subscription_status = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS subscription_rate_pct,
       ROUND(100.0 * AVG(CASE WHEN discount_applied = 'Yes' THEN 1.0 ELSE 0.0 END), 2) AS discount_usage_pct
FROM customer_shopping;

-- name: category_and_season_performance
SELECT category,
       season,
       COUNT(*) AS orders,
       ROUND(SUM(purchase_amount), 2) AS revenue_usd,
       ROUND(AVG(purchase_amount), 2) AS avg_spend_usd,
       ROUND(AVG(review_rating), 2) AS avg_rating
FROM customer_shopping
GROUP BY category, season
ORDER BY revenue_usd DESC;

-- name: loyalty_segment_and_subscription
WITH seg AS (
    SELECT *,
           CASE
               WHEN previous_purchases = 1 THEN 'New (1)'
               WHEN previous_purchases <= 10 THEN 'Returning (2-10)'
               ELSE 'Loyal (11+)'
           END AS loyalty_segment
    FROM customer_shopping
)
SELECT loyalty_segment,
       subscription_status,
       COUNT(*) AS customers,
       ROUND(SUM(purchase_amount), 2) AS revenue_usd,
       ROUND(AVG(purchase_amount), 2) AS avg_spend_usd
FROM seg
GROUP BY loyalty_segment, subscription_status
ORDER BY revenue_usd DESC;

-- name: shipping_and_discount_impact
SELECT shipping_type,
       discount_applied,
       COUNT(*) AS orders,
       ROUND(AVG(purchase_amount), 2) AS avg_spend_usd,
       ROUND(SUM(purchase_amount), 2) AS revenue_usd
FROM customer_shopping
GROUP BY shipping_type, discount_applied
ORDER BY avg_spend_usd DESC;
