-- =====================================================================
-- custom_analysis.sql | Industrial Operations & OEE Cost (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'production_log_rows' AS check_name, COUNT(*) AS row_count, 'Cleaned daily production logs' AS notes FROM production_log
UNION ALL
SELECT 'monthly_cost_rows', COUNT(*), 'Cleaned monthly cost rows' FROM monthly_costs
UNION ALL
SELECT 'null_cost_amounts', SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END), 'Preserved as NULL (no fabrication)' FROM monthly_costs;

-- name: kpi_oee_by_line
SELECT l.line_id,
       l.line_name,
       l.area,
       l.target_units_per_hour,
       SUM(p.units_produced) AS total_units,
       SUM(p.units_defective) AS total_defects,
       SUM(p.units_produced) - SUM(p.units_defective) AS good_units,
       ROUND(100.0 * SUM(p.planned_minutes - p.downtime_minutes) / SUM(p.planned_minutes), 2) AS availability_pct,
       ROUND(100.0 * SUM(p.units_produced) / SUM(((p.planned_minutes - p.downtime_minutes) / 60.0) * l.target_units_per_hour), 2) AS performance_pct,
       ROUND(100.0 * SUM(p.units_produced - p.units_defective) / SUM(p.units_produced), 2) AS quality_pct,
       ROUND(100.0 * (1.0 * SUM(p.planned_minutes - p.downtime_minutes) / SUM(p.planned_minutes))
                   * (1.0 * SUM(p.units_produced) / SUM(((p.planned_minutes - p.downtime_minutes) / 60.0) * l.target_units_per_hour))
                   * (1.0 * SUM(p.units_produced - p.units_defective) / SUM(p.units_produced)), 2) AS oee_pct
FROM production_log p
JOIN lines l ON l.line_id = p.line_id
GROUP BY l.line_id, l.line_name, l.area, l.target_units_per_hour
ORDER BY oee_pct ASC;

-- name: downtime_by_reason
SELECT downtime_reason,
       COUNT(*) AS occurrences,
       SUM(downtime_minutes) AS total_downtime_mins,
       ROUND(100.0 * SUM(downtime_minutes) / (SELECT SUM(downtime_minutes) FROM production_log), 2) AS downtime_share_pct
FROM production_log
GROUP BY downtime_reason
ORDER BY total_downtime_mins DESC;

-- name: cost_by_category_and_unit
SELECT mc.cost_type,
       ROUND(SUM(mc.amount), 2) AS total_cost_usd,
       ROUND(100.0 * SUM(mc.amount) / (SELECT SUM(amount) FROM monthly_costs WHERE amount IS NOT NULL), 2) AS cost_share_pct
FROM monthly_costs mc
WHERE mc.amount IS NOT NULL
GROUP BY mc.cost_type
ORDER BY total_cost_usd DESC;
