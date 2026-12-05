-- =====================================================================
-- custom_analysis.sql | Project 07: Marketing Campaign ROI (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Flags clicks > impressions and end_date < start_date anomalies.
-- =====================================================================

-- name: dq_audit_summary
SELECT 'total_campaigns' AS check_name, COUNT(*) AS row_count, 'Total campaign records' AS notes FROM campaigns
UNION ALL
SELECT 'clicks_gt_impressions', SUM(CASE WHEN clicks > impressions THEN 1 ELSE 0 END), 'Synthetic funnel impossibility' FROM campaigns
UNION ALL
SELECT 'end_before_start_date', SUM(CASE WHEN end_date < start_date THEN 1 ELSE 0 END), 'Synthetic date inversion anomaly' FROM campaigns;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_campaigns,
       ROUND(SUM(spend), 2) AS total_spend_usd,
       ROUND(SUM(revenue_generated), 2) AS total_revenue_usd,
       ROUND(SUM(revenue_generated) / NULLIF(SUM(spend), 0), 2) AS blended_roas,
       ROUND(100.0 * (SUM(revenue_generated) - SUM(spend)) / NULLIF(SUM(spend), 0), 2) AS net_roi_pct,
       SUM(conversions) AS total_conversions,
       ROUND(SUM(spend) / NULLIF(SUM(conversions), 0), 2) AS blended_cpa_usd
FROM campaigns;

-- name: channel_roi_performance
SELECT channel,
       COUNT(*) AS campaigns,
       ROUND(SUM(spend), 2) AS spend_usd,
       ROUND(SUM(revenue_generated), 2) AS revenue_usd,
       ROUND(SUM(revenue_generated) / NULLIF(SUM(spend), 0), 2) AS roas,
       ROUND(SUM(spend) / NULLIF(SUM(conversions), 0), 2) AS cpa_usd
FROM campaigns
GROUP BY channel
ORDER BY roas DESC;
