-- =====================================================================
-- custom_analysis.sql | Amazon India Sales Analytics (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'raw_rows' AS check_name, COUNT(*) AS row_count, 'Cleaned Amazon India rows' AS notes FROM amazon_sales
UNION ALL
SELECT 'cancelled_orders', SUM(CASE WHEN Status LIKE '%Cancel%' THEN 1 ELSE 0 END), 'Cancellation volume check' FROM amazon_sales
UNION ALL
SELECT 'zero_or_null_amount', SUM(CASE WHEN Amount IS NULL OR Amount <= 0 THEN 1 ELSE 0 END), 'Non-revenue / free replacement rows' FROM amazon_sales;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_lines,
       COUNT(DISTINCT "Order ID") AS unique_orders,
       ROUND(SUM(CASE WHEN Status NOT LIKE '%Cancel%' THEN Amount ELSE 0 END), 2) AS fulfilled_revenue_inr,
       ROUND(SUM(Amount), 2) AS gross_listed_amount_inr,
       ROUND(100.0 * AVG(CASE WHEN Status LIKE '%Cancel%' THEN 1.0 ELSE 0.0 END), 2) AS cancellation_rate_pct,
       ROUND(100.0 * AVG(CASE WHEN B2B = 1 THEN 1.0 ELSE 0.0 END), 2) AS b2b_share_pct,
       SUM(Qty) AS total_units
FROM amazon_sales;

-- name: category_performance
SELECT Category,
       COUNT(*) AS orders,
       SUM(Qty) AS units,
       ROUND(SUM(CASE WHEN Status NOT LIKE '%Cancel%' THEN Amount ELSE 0 END), 2) AS net_revenue_inr,
       ROUND(100.0 * AVG(CASE WHEN Status LIKE '%Cancel%' THEN 1.0 ELSE 0.0 END), 2) AS cancel_rate_pct
FROM amazon_sales
GROUP BY Category
ORDER BY net_revenue_inr DESC;

-- name: top_10_states
SELECT ship_state,
       COUNT(*) AS orders,
       ROUND(SUM(CASE WHEN Status NOT LIKE '%Cancel%' THEN Amount ELSE 0 END), 2) AS net_revenue_inr,
       ROUND(100.0 * AVG(CASE WHEN Status LIKE '%Cancel%' THEN 1.0 ELSE 0.0 END), 2) AS cancel_rate_pct
FROM amazon_sales
WHERE ship_state IS NOT NULL AND ship_state <> 'Unknown'
GROUP BY ship_state
ORDER BY net_revenue_inr DESC
LIMIT 10;

-- name: fulfilment_and_channel
SELECT Fulfilment,
       COUNT(*) AS orders,
       ROUND(SUM(CASE WHEN Status NOT LIKE '%Cancel%' THEN Amount ELSE 0 END), 2) AS net_revenue_inr,
       ROUND(100.0 * AVG(CASE WHEN Status LIKE '%Cancel%' THEN 1.0 ELSE 0.0 END), 2) AS cancel_rate_pct
FROM amazon_sales
GROUP BY Fulfilment;
