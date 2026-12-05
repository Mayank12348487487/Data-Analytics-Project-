-- =====================================================================
-- custom_analysis.sql | Customer Retention & Behavior (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT c.customer_id) AS total_customers,
       COUNT(t.transaction_id) AS total_transactions,
       ROUND(SUM(t.amount), 2) AS total_revenue_usd,
       ROUND(AVG(t.amount), 2) AS avg_order_value_usd,
       COUNT(DISTINCT CASE WHEN julianday('2024-12-31') - julianday(t.transaction_date) <= 60 THEN c.customer_id END) AS active_60d_customers
FROM customers c
LEFT JOIN transactions t ON t.customer_id = c.customer_id;

-- name: rfm_segment_summary
WITH cust AS (
    SELECT c.customer_id,
           COUNT(t.transaction_id) AS frequency,
           ROUND(COALESCE(SUM(t.amount), 0), 2) AS monetary,
           CAST(julianday('2024-12-31') - julianday(MAX(t.transaction_date)) AS INT) AS recency_days
    FROM customers c
    LEFT JOIN transactions t ON t.customer_id = c.customer_id
    GROUP BY c.customer_id
)
SELECT CASE
           WHEN frequency = 0 THEN 'No Purchase'
           WHEN recency_days <= 60 AND frequency >= 5 THEN 'Loyal'
           WHEN recency_days <= 60 THEN 'Active'
           WHEN recency_days BETWEEN 61 AND 180 THEN 'At Risk'
           ELSE 'Churned'
       END AS segment,
       COUNT(*) AS customers,
       ROUND(AVG(frequency), 1) AS avg_frequency,
       ROUND(AVG(monetary), 2) AS avg_monetary_usd,
       ROUND(SUM(monetary), 2) AS total_revenue_usd
FROM cust
GROUP BY segment
ORDER BY total_revenue_usd DESC;

-- name: channel_ltv_performance
SELECT c.acquisition_channel,
       COUNT(DISTINCT c.customer_id) AS customers,
       ROUND(SUM(t.amount), 2) AS total_revenue_usd,
       ROUND(SUM(t.amount) / COUNT(DISTINCT c.customer_id), 2) AS revenue_per_customer_usd
FROM customers c
JOIN transactions t ON t.customer_id = c.customer_id
GROUP BY c.acquisition_channel
ORDER BY total_revenue_usd DESC;
