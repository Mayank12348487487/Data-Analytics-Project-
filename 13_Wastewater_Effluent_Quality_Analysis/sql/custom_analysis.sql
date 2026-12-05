-- =====================================================================
-- custom_analysis.sql | Wastewater Effluent Quality (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'total_plant_days' AS check_name, COUNT(*) AS row_count, '165 daily UCI sensor rows' AS notes FROM plant_readings
UNION ALL
SELECT 'missing_influent_bod', SUM(CASE WHEN influent_bod_mgl IS NULL THEN 1 ELSE 0 END), 'Sensor gaps preserved as NULL (no fabrication)' FROM plant_readings
UNION ALL
SELECT 'missing_effluent_bod', SUM(CASE WHEN effluent_bod_mgl IS NULL THEN 1 ELSE 0 END), 'Sensor gaps preserved as NULL (no fabrication)' FROM plant_readings;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_days,
       ROUND(AVG(effluent_bod_mgl), 2) AS avg_effluent_bod_mgl,
       ROUND(AVG(effluent_cod_mgl), 2) AS avg_effluent_cod_mgl,
       ROUND(AVG(effluent_ss_mgl), 2) AS avg_effluent_ss_mgl,
       ROUND(AVG(removal_bod_global_pct), 2) AS avg_bod_removal_pct,
       ROUND(AVG(removal_bod_secondary_pct), 2) AS avg_bio_stage_bod_removal_pct,
       ROUND(AVG(removal_bod_primary_pct), 2) AS avg_primary_bod_removal_pct,
       ROUND(100.0 * AVG(CASE WHEN effluent_bod_mgl <= 40 AND effluent_cod_mgl <= 160 AND effluent_ss_mgl <= 60 THEN 1.0 ELSE 0.0 END), 2) AS compliance_rate_pct
FROM plant_readings
WHERE effluent_bod_mgl IS NOT NULL AND effluent_cod_mgl IS NOT NULL AND effluent_ss_mgl IS NOT NULL;

-- name: performance_by_plant_status
SELECT plant_status,
       COUNT(*) AS days,
       ROUND(AVG(influent_bod_mgl), 1) AS avg_influent_bod,
       ROUND(AVG(effluent_bod_mgl), 1) AS avg_effluent_bod,
       ROUND(AVG(removal_bod_global_pct), 2) AS avg_bod_removal_pct,
       ROUND(AVG(removal_ss_global_pct), 2) AS avg_ss_removal_pct
FROM plant_readings
GROUP BY plant_status
ORDER BY days DESC;
