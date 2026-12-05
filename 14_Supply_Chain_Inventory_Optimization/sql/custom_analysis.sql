-- =====================================================================
-- custom_analysis.sql | Supply Chain & Inventory (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- Note: Fixes the .abs() negative-stock bug in original Python ETL!
-- =====================================================================

-- name: dq_audit_summary
SELECT 'raw_negative_stock_readings' AS check_name, COUNT(*) AS row_count, 'Converted to NULL (not abs()) so stockout=1 implies zero/null stock' AS notes FROM raw_snapshots WHERE stock_on_hand < 0
UNION ALL
SELECT 'null_supplier_pos', SUM(CASE WHEN has_unknown_supplier = 1 THEN 1 ELSE 0 END), 'Mapped to supplier_id = -1 (No supplier on record)' FROM clean_purchase_orders
UNION ALL
SELECT 'deduplicated_po_count', COUNT(*), 'Unique PO rows after deduplication' FROM clean_purchase_orders;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT product_id) AS total_skus,
       (SELECT COUNT(*) FROM clean_suppliers WHERE supplier_id <> -1) AS total_suppliers,
       ROUND(100.0 * AVG(stockout), 2) AS overall_stockout_rate_pct,
       (SELECT ROUND(SUM(s.stock_on_hand * p.unit_cost), 2)
        FROM clean_snapshots s JOIN clean_products p ON p.product_id = s.product_id
        WHERE s.snapshot_date = (SELECT MAX(snapshot_date) FROM clean_snapshots) AND s.stock_on_hand IS NOT NULL) AS latest_inventory_value_usd,
       (SELECT ROUND(100.0 * AVG(is_on_time), 2) FROM clean_purchase_orders WHERE has_unknown_supplier = 0) AS supplier_on_time_pct,
       (SELECT COUNT(*) FROM clean_purchase_orders WHERE has_unknown_supplier = 1) AS unknown_supplier_pos
FROM clean_snapshots;

-- name: top_stockout_products
SELECT p.product_id,
       p.product_name,
       p.category,
       COUNT(*) AS weeks_tracked,
       SUM(s.stockout) AS stockout_weeks,
       ROUND(100.0 * AVG(s.stockout), 2) AS stockout_rate_pct
FROM clean_snapshots s
JOIN clean_products p ON p.product_id = s.product_id
GROUP BY p.product_id, p.product_name, p.category
ORDER BY stockout_rate_pct DESC
LIMIT 12;

-- name: supplier_scorecard
SELECT sup.supplier_id,
       sup.supplier_name,
       sup.region,
       COUNT(*) AS total_pos,
       ROUND(100.0 * AVG(po.is_on_time), 2) AS on_time_pct,
       ROUND(AVG(po.actual_lead_days), 1) AS avg_lead_days
FROM clean_purchase_orders po
JOIN clean_suppliers sup ON sup.supplier_id = po.supplier_id
WHERE po.has_unknown_supplier = 0
GROUP BY sup.supplier_id, sup.supplier_name, sup.region
ORDER BY on_time_pct ASC;
