-- =====================================================================
-- custom_analysis.sql | Project 08: Customer RFM Segmentation (Custom)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_customers,
       ROUND(SUM(total_spent), 2) AS total_revenue_usd,
       ROUND(AVG(total_spent), 2) AS avg_ltv_usd,
       ROUND(AVG(days_since_last_order), 1) AS avg_recency_days,
       ROUND(AVG(total_orders), 1) AS avg_frequency
FROM customers_rfm;

-- name: rfm_segment_summary
SELECT rfm_segment,
       COUNT(*) AS customers,
       ROUND(SUM(total_spent), 2) AS revenue_usd,
       ROUND(AVG(days_since_last_order), 1) AS avg_recency,
       ROUND(AVG(total_orders), 1) AS avg_orders
FROM customers_rfm
GROUP BY rfm_segment
ORDER BY revenue_usd DESC;
