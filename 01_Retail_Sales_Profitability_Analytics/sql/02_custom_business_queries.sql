-- =====================================================================
-- 02_custom_business_queries.sql | Custom Retail Sales & Profitability
-- Author: MY DATA ANALYTICS PORTFOLIO
-- Description: Original business queries covering Executive KPIs,
--   Indian Fiscal Year seasonality, Discount Leakage Waterfall,
--   SKU ABC/Pareto classification, Basket Attach Rates, and RFM/CLV.
-- =====================================================================

-- name: cq01_executive_kpis
SELECT ROUND(SUM(gross_revenue), 2)                                          AS gross_revenue_inr,
       ROUND(SUM(discount_amount), 2)                                        AS total_discount_given_inr,
       ROUND(100.0 * SUM(discount_amount) / SUM(gross_revenue), 2)           AS effective_discount_pct,
       ROUND(SUM(net_revenue), 2)                                            AS net_revenue_inr,
       ROUND(SUM(total_cost), 2)                                             AS total_cost_inr,
       ROUND(SUM(net_profit), 2)                                             AS net_profit_inr,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2)                  AS net_margin_pct,
       COUNT(DISTINCT order_id)                                              AS total_orders,
       COUNT(*)                                                              AS total_line_items,
       SUM(quantity)                                                         AS total_units_sold,
       ROUND(1.0 * SUM(quantity) / COUNT(DISTINCT order_id), 2)              AS avg_units_per_order,
       ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 2)                 AS avg_order_value_inr,
       COUNT(DISTINCT customer_id)                                           AS active_customers,
       (SELECT COUNT(*) FROM dim_customer WHERE is_active_buyer = 0)         AS zero_order_customers,
       SUM(is_loss_making)                                                   AS loss_making_lines,
       ROUND(100.0 * SUM(is_loss_making) / COUNT(*), 2)                      AS loss_making_line_pct,
       ROUND(ABS(SUM(CASE WHEN is_loss_making = 1 THEN net_profit ELSE 0 END)), 2) AS profit_eroded_on_losses_inr
FROM vw_retail_analytics;

-- name: cq02_indian_fiscal_year_performance
WITH fy_summary AS (
    SELECT fy_india,
           COUNT(DISTINCT order_id)                          AS orders,
           COUNT(DISTINCT customer_id)                       AS customers,
           ROUND(SUM(gross_revenue), 0)                      AS gross_revenue,
           ROUND(SUM(discount_amount), 0)                    AS discount_given,
           ROUND(SUM(net_revenue), 0)                        AS net_revenue,
           ROUND(SUM(net_profit), 0)                         AS net_profit,
           ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2) AS net_margin_pct
    FROM vw_retail_analytics
    GROUP BY fy_india
)
SELECT fy_india,
       orders,
       customers,
       gross_revenue,
       discount_given,
       net_revenue,
       net_profit,
       net_margin_pct,
       ROUND(100.0 * (net_revenue - LAG(net_revenue) OVER (ORDER BY fy_india))
             / NULLIF(LAG(net_revenue) OVER (ORDER BY fy_india), 0), 2) AS yoy_revenue_growth_pct
FROM fy_summary
ORDER BY fy_india;

-- name: cq03_festive_vs_nonfestive
SELECT CASE WHEN is_festive_q4 = 1 THEN 'Oct-Dec (Festive Peak)' ELSE 'Jan-Sep (Regular)' END AS season_period,
       COUNT(DISTINCT order_id)                             AS orders,
       ROUND(SUM(net_revenue), 0)                           AS net_revenue,
       ROUND(100.0 * SUM(net_revenue) / (SELECT SUM(net_revenue) FROM vw_retail_analytics), 2) AS revenue_share_pct,
       ROUND(SUM(net_profit), 0)                            AS net_profit,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2) AS net_margin_pct,
       ROUND(100.0 * SUM(discount_amount) / SUM(gross_revenue), 2) AS effective_discount_pct
FROM vw_retail_analytics
GROUP BY is_festive_q4
ORDER BY is_festive_q4 DESC;

-- name: cq04_discount_leakage_waterfall
SELECT discount_band,
       COUNT(*)                                                         AS line_items,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM vw_retail_analytics), 2) AS line_share_pct,
       ROUND(SUM(gross_revenue), 0)                                     AS gross_revenue,
       ROUND(SUM(discount_amount), 0)                                   AS discount_given,
       ROUND(SUM(net_revenue), 0)                                       AS net_revenue,
       ROUND(SUM(total_cost), 0)                                        AS total_cost,
       ROUND(SUM(net_profit), 0)                                        AS net_profit,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2)             AS net_margin_pct,
       SUM(is_loss_making)                                              AS loss_lines,
       ROUND(100.0 * SUM(is_loss_making) / COUNT(*), 2)                 AS pct_lines_at_loss
FROM vw_retail_analytics
GROUP BY discount_band
ORDER BY MIN(discount_rate);

-- name: cq05_category_subcategory_leakage
SELECT category,
       sub_category,
       COUNT(DISTINCT product_id)                                     AS sku_count,
       SUM(quantity)                                                  AS units_sold,
       ROUND(SUM(gross_revenue), 0)                                   AS gross_revenue,
       ROUND(SUM(discount_amount), 0)                                 AS discount_given,
       ROUND(SUM(net_revenue), 0)                                     AS net_revenue,
       ROUND(100.0 * SUM(net_revenue) / (SELECT SUM(net_revenue) FROM vw_retail_analytics), 2) AS revenue_share_pct,
       ROUND(SUM(net_profit), 0)                                      AS net_profit,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2)           AS net_margin_pct,
       ROUND(100.0 * SUM(CASE WHEN discount_rate > 0.10 THEN net_revenue ELSE 0 END) / SUM(net_revenue), 2) AS pct_rev_above_10pct_disc,
       DENSE_RANK() OVER (ORDER BY SUM(net_profit) DESC)              AS profit_rank
FROM vw_retail_analytics
GROUP BY category, sub_category
ORDER BY net_profit DESC;

-- name: cq06_sku_abc_profit_pareto
WITH sku_stats AS (
    SELECT product_id,
           product_name,
           category,
           sub_category,
           SUM(quantity) AS units_sold,
           ROUND(SUM(net_revenue), 0) AS net_revenue,
           ROUND(SUM(net_profit), 0) AS net_profit,
           ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2) AS net_margin_pct
    FROM vw_retail_analytics
    GROUP BY product_id, product_name, category, sub_category
),
ranked AS (
    SELECT *,
           SUM(net_profit) OVER (ORDER BY net_profit DESC) AS running_profit,
           SUM(net_profit) OVER () AS total_profit
    FROM sku_stats
)
SELECT product_id,
       product_name,
       category,
       sub_category,
       units_sold,
       net_revenue,
       net_profit,
       net_margin_pct,
       ROUND(100.0 * running_profit / total_profit, 2) AS cumulative_profit_pct,
       CASE
           WHEN net_profit < 0 THEN 'D (Loss-Making SKU)'
           WHEN 100.0 * (running_profit - net_profit) / total_profit < 80 THEN 'A (Top 80% Profit)'
           WHEN 100.0 * (running_profit - net_profit) / total_profit < 95 THEN 'B (Next 15% Profit)'
           ELSE 'C (Long Tail 5%)'
       END AS abc_profit_class
FROM ranked
ORDER BY net_profit DESC;

-- name: cq07_city_region_efficiency
SELECT region,
       city,
       COUNT(DISTINCT customer_id)                           AS active_customers,
       COUNT(DISTINCT order_id)                              AS orders,
       ROUND(SUM(net_revenue), 0)                            AS net_revenue,
       ROUND(100.0 * SUM(net_revenue) / (SELECT SUM(net_revenue) FROM vw_retail_analytics), 2) AS revenue_share_pct,
       ROUND(SUM(net_profit), 0)                             AS net_profit,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2)  AS net_margin_pct,
       ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 0) AS aov_inr,
       ROUND(100.0 * SUM(discount_amount) / SUM(gross_revenue), 2) AS effective_discount_pct,
       DENSE_RANK() OVER (ORDER BY SUM(net_revenue) DESC)    AS city_revenue_rank
FROM vw_retail_analytics
GROUP BY region, city
ORDER BY city_revenue_rank;

-- name: cq08_customer_rfm_clv
WITH ref AS (
    SELECT MAX(order_date) AS max_date FROM fact_orders
),
cust_agg AS (
    SELECT dc.customer_id,
           dc.customer_name,
           dc.segment,
           dc.region,
           dc.city,
           dc.is_active_buyer,
           dc.pre_signup_order_flag,
           CAST(julianday((SELECT max_date FROM ref)) - julianday(MAX(v.order_date)) AS INTEGER) AS recency_days,
           CAST(julianday(MAX(v.order_date)) - julianday(MIN(v.order_date)) AS INTEGER) AS lifespan_days,
           COUNT(DISTINCT v.order_id) AS frequency,
           ROUND(COALESCE(SUM(v.net_revenue), 0), 2) AS monetary_revenue,
           ROUND(COALESCE(SUM(v.net_profit), 0), 2)  AS lifetime_profit,
           ROUND(COALESCE(AVG(v.discount_rate) * 100, 0), 2) AS avg_discount_pct
    FROM dim_customer dc
    LEFT JOIN vw_retail_analytics v ON v.customer_id = dc.customer_id
    GROUP BY dc.customer_id, dc.customer_name, dc.segment, dc.region, dc.city, dc.is_active_buyer, dc.pre_signup_order_flag
),
scored AS (
    SELECT *,
           NTILE(5) OVER (ORDER BY recency_days DESC) AS r_score,
           NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
           NTILE(5) OVER (ORDER BY monetary_revenue ASC) AS m_score
    FROM cust_agg
    WHERE is_active_buyer = 1
    UNION ALL
    SELECT *,
           0 AS r_score,
           0 AS f_score,
           0 AS m_score
    FROM cust_agg
    WHERE is_active_buyer = 0
)
SELECT customer_id,
       customer_name,
       segment,
       region,
       city,
       is_active_buyer,
       pre_signup_order_flag,
       recency_days,
       lifespan_days,
       frequency,
       monetary_revenue,
       lifetime_profit,
       avg_discount_pct,
       r_score,
       f_score,
       m_score,
       (r_score + f_score + m_score) AS rfm_total_score,
       CASE
           WHEN is_active_buyer = 0 THEN 'Inactive (0 Orders)'
           WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
           WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyalists'
           WHEN r_score >= 4 AND f_score <= 2 THEN 'Recent / Promising'
           WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk (Win-Back Priority)'
           WHEN r_score <= 2 AND f_score <= 2 THEN 'Dormant / Hibernating'
           ELSE 'Need Attention'
       END AS rfm_segment
FROM scored
ORDER BY monetary_revenue DESC;

-- name: cq09_laptop_accessory_attach_rate
WITH order_flags AS (
    SELECT order_id,
           MAX(CASE WHEN sub_category = 'Laptops' THEN 1 ELSE 0 END) AS has_laptop,
           MAX(CASE WHEN sub_category = 'Accessories' THEN 1 ELSE 0 END) AS has_accessory,
           SUM(net_revenue) AS order_revenue,
           SUM(net_profit)  AS order_profit
    FROM vw_retail_analytics
    GROUP BY order_id
)
SELECT CASE
           WHEN has_laptop = 1 AND has_accessory = 1 THEN 'Laptop + Accessory Bundle'
           WHEN has_laptop = 1 AND has_accessory = 0 THEN 'Laptop Only (No Accessory)'
           ELSE 'Non-Laptop Orders'
       END AS basket_type,
       COUNT(*)                                                AS orders,
       ROUND(AVG(order_revenue), 0)                            AS avg_order_revenue,
       ROUND(AVG(order_profit), 0)                             AS avg_order_profit,
       ROUND(100.0 * SUM(order_profit) / SUM(order_revenue), 2) AS margin_pct
FROM order_flags
GROUP BY basket_type
ORDER BY orders DESC;

-- name: cq10_ship_mode_and_margin
SELECT ship_mode,
       COUNT(DISTINCT order_id)                              AS orders,
       ROUND(100.0 * COUNT(DISTINCT order_id) / (SELECT COUNT(DISTINCT order_id) FROM fact_orders), 2) AS order_share_pct,
       ROUND(SUM(net_revenue), 0)                            AS net_revenue,
       ROUND(SUM(net_profit), 0)                             AS net_profit,
       ROUND(100.0 * SUM(net_profit) / SUM(net_revenue), 2)  AS net_margin_pct,
       ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 0) AS aov_inr
FROM vw_retail_analytics
GROUP BY ship_mode
ORDER BY orders DESC;
