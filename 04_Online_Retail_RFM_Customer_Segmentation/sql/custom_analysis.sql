-- =====================================================================
-- custom_analysis.sql | Online Retail II Customer Segmentation & RFM
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'cleaned_transactions_rows' AS check_name, COUNT(*) AS row_count, 'Line items in cleaned_transactions.csv' AS notes FROM transactions
UNION ALL
SELECT 'null_customer_id_in_tx', SUM(CASE WHEN CustomerID IS NULL THEN 1 ELSE 0 END), 'Guest/unidentified checkouts vs customer_segments' FROM transactions
UNION ALL
SELECT 'distinct_customers_in_tx', COUNT(DISTINCT CustomerID), 'Unique non-null CustomerIDs in transactions' FROM transactions
UNION ALL
SELECT 'customer_segments_rows', COUNT(*), 'Rows in customer_segments.csv' FROM customer_segments
UNION ALL
SELECT 'negative_qty_or_price', SUM(CASE WHEN Quantity <= 0 OR UnitPrice <= 0 THEN 1 ELSE 0 END), 'Returns/adjustments check' FROM transactions;

-- name: kpi_executive_summary
SELECT COUNT(DISTINCT InvoiceNo) AS total_invoices,
       COUNT(DISTINCT CustomerID) AS unique_identified_customers,
       ROUND(SUM(TotalPrice), 2) AS total_revenue_gbp,
       ROUND(SUM(TotalPrice) / COUNT(DISTINCT InvoiceNo), 2) AS avg_invoice_value_gbp,
       ROUND(AVG(TotalPrice), 2) AS avg_line_value_gbp,
       SUM(Quantity) AS total_units_sold,
       COUNT(DISTINCT StockCode) AS unique_skus,
       COUNT(DISTINCT Country) AS countries_served
FROM transactions;

-- name: rfm_segment_summary
SELECT Segment,
       Segment_Tier,
       COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customer_segments), 2) AS customer_share_pct,
       ROUND(SUM(Monetary), 2) AS total_revenue_gbp,
       ROUND(100.0 * SUM(Monetary) / (SELECT SUM(Monetary) FROM customer_segments), 2) AS revenue_share_pct,
       ROUND(AVG(Recency), 1) AS avg_recency_days,
       ROUND(AVG(Frequency), 1) AS avg_frequency,
       ROUND(AVG(Monetary), 2) AS avg_monetary_gbp
FROM customer_segments
GROUP BY Segment, Segment_Tier
ORDER BY total_revenue_gbp DESC;

-- name: top_10_countries
SELECT Country,
       COUNT(DISTINCT CustomerID) AS customers,
       COUNT(DISTINCT InvoiceNo) AS invoices,
       ROUND(SUM(TotalPrice), 2) AS revenue_gbp,
       ROUND(100.0 * SUM(TotalPrice) / (SELECT SUM(TotalPrice) FROM transactions), 2) AS revenue_share_pct
FROM transactions
GROUP BY Country
ORDER BY revenue_gbp DESC
LIMIT 10;

-- name: monthly_revenue_trend
SELECT SUBSTR(InvoiceDate, 1, 7) AS year_month,
       COUNT(DISTINCT InvoiceNo) AS invoices,
       COUNT(DISTINCT CustomerID) AS active_customers,
       ROUND(SUM(TotalPrice), 2) AS revenue_gbp
FROM transactions
GROUP BY year_month
ORDER BY year_month;
