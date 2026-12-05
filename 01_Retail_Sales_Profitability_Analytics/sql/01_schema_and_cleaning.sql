-- =====================================================================
-- 01_schema_and_cleaning.sql | Custom Retail Sales & Profitability Rebuild
-- Author: MY DATA ANALYTICS PORTFOLIO
-- Dialect: SQLite 3 (portability notes included in README.md)
-- =====================================================================

-- 1. Expanded Data Quality Audit (executed against raw staging tables)
-- name: dq_audit_summary
SELECT 'duplicate_order_ids' AS check_name,
       COUNT(*) - COUNT(DISTINCT order_id) AS affected_rows,
       'Deduplicated using ROW_NUMBER() OVER (PARTITION BY order_id)' AS resolution
FROM stg_orders
UNION ALL
SELECT 'messy_region_formatting',
       COUNT(*),
       'Standardized via TRIM() and Title Case normalization'
FROM stg_customers
WHERE region <> TRIM(region)
   OR region <> UPPER(SUBSTR(TRIM(region), 1, 1)) || LOWER(SUBSTR(TRIM(region), 2))
UNION ALL
SELECT 'null_discounts_in_order_items',
       COUNT(*),
       'Imputed to 0.0 (documented conservative assumption)'
FROM stg_order_items
WHERE discount IS NULL
UNION ALL
SELECT 'orders_dated_before_customer_signup',
       COUNT(DISTINCT o.order_id),
       'Retained for revenue accuracy; flagged and reconciled via effective_signup_date'
FROM (SELECT DISTINCT order_id, order_date, customer_id FROM stg_orders) o
JOIN stg_customers c ON c.customer_id = o.customer_id
WHERE o.order_date < c.signup_date
UNION ALL
SELECT 'customers_with_zero_orders',
       COUNT(*),
       'Retained in dim_customer with is_active_buyer = 0'
FROM stg_customers c
LEFT JOIN stg_orders o ON o.customer_id = c.customer_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'orphan_order_items_without_order',
       COUNT(*),
       'Verified referential integrity'
FROM stg_order_items oi
LEFT JOIN stg_orders o ON o.order_id = oi.order_id
WHERE o.order_id IS NULL
UNION ALL
SELECT 'orphan_orders_without_customer',
       COUNT(*),
       'Verified referential integrity'
FROM stg_orders o
LEFT JOIN stg_customers c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;

-- 2. Clean Star-Schema Tables
DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_customer (
    customer_id           TEXT PRIMARY KEY,
    customer_name         TEXT NOT NULL,
    segment               TEXT NOT NULL,
    region                TEXT NOT NULL,
    city                  TEXT NOT NULL,
    raw_signup_date       DATE NOT NULL,
    first_order_date      DATE,
    effective_signup_date DATE NOT NULL,
    pre_signup_order_flag INTEGER NOT NULL CHECK (pre_signup_order_flag IN (0, 1)),
    is_active_buyer       INTEGER NOT NULL CHECK (is_active_buyer IN (0, 1))
);

CREATE TABLE dim_product (
    product_id      TEXT PRIMARY KEY,
    product_name    TEXT NOT NULL,
    category        TEXT NOT NULL,
    sub_category    TEXT NOT NULL,
    unit_cost       REAL NOT NULL CHECK (unit_cost >= 0),
    unit_price      REAL NOT NULL CHECK (unit_price >= 0),
    unit_margin     REAL NOT NULL,
    gross_margin_pct REAL NOT NULL,
    price_tier      TEXT NOT NULL
);

CREATE TABLE dim_date (
    date_key      DATE PRIMARY KEY,
    calendar_year INTEGER NOT NULL,
    quarter_label TEXT NOT NULL,
    month_num     INTEGER NOT NULL,
    month_name    TEXT NOT NULL,
    year_month    TEXT NOT NULL,
    weekday_name  TEXT NOT NULL,
    fy_india      TEXT NOT NULL,
    fy_quarter    TEXT NOT NULL,
    is_festive_q4 INTEGER NOT NULL CHECK (is_festive_q4 IN (0, 1))
);

CREATE TABLE fact_orders (
    order_id              TEXT PRIMARY KEY,
    order_date            DATE NOT NULL,
    customer_id           TEXT NOT NULL REFERENCES dim_customer(customer_id),
    ship_mode             TEXT NOT NULL,
    pre_signup_anomaly    INTEGER NOT NULL CHECK (pre_signup_anomaly IN (0, 1))
);

CREATE TABLE fact_sales (
    order_item_id        INTEGER PRIMARY KEY,
    order_id             TEXT NOT NULL REFERENCES fact_orders(order_id),
    order_date           DATE NOT NULL REFERENCES dim_date(date_key),
    customer_id          TEXT NOT NULL REFERENCES dim_customer(customer_id),
    product_id           TEXT NOT NULL REFERENCES dim_product(product_id),
    ship_mode            TEXT NOT NULL,
    quantity             INTEGER NOT NULL CHECK (quantity > 0),
    discount_rate        REAL NOT NULL CHECK (discount_rate BETWEEN 0 AND 1),
    discount_imputed_flag INTEGER NOT NULL CHECK (discount_imputed_flag IN (0, 1)),
    discount_band        TEXT NOT NULL,
    gross_revenue        REAL NOT NULL,
    discount_amount      REAL NOT NULL,
    net_revenue          REAL NOT NULL,
    total_cost           REAL NOT NULL,
    net_profit           REAL NOT NULL,
    line_margin_pct      REAL NOT NULL,
    is_loss_making       INTEGER NOT NULL CHECK (is_loss_making IN (0, 1)),
    pre_signup_anomaly   INTEGER NOT NULL CHECK (pre_signup_anomaly IN (0, 1))
);

-- 3. Populate Clean Tables
WITH dedup_orders AS (
    SELECT order_id, order_date, customer_id, ship_mode,
           ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) AS rn
    FROM stg_orders
),
clean_orders AS (
    SELECT order_id, order_date, customer_id, ship_mode
    FROM dedup_orders
    WHERE rn = 1
),
cust_first_order AS (
    SELECT customer_id, MIN(order_date) AS first_order_date
    FROM clean_orders
    GROUP BY customer_id
)
INSERT INTO dim_customer
SELECT c.customer_id,
       TRIM(c.customer_name) AS customer_name,
       TRIM(c.segment)       AS segment,
       UPPER(SUBSTR(TRIM(c.region), 1, 1)) || LOWER(SUBSTR(TRIM(c.region), 2)) AS region,
       TRIM(c.city)          AS city,
       c.signup_date         AS raw_signup_date,
       f.first_order_date,
       CASE
           WHEN f.first_order_date IS NOT NULL AND f.first_order_date < c.signup_date
           THEN f.first_order_date
           ELSE c.signup_date
       END AS effective_signup_date,
       CASE
           WHEN f.first_order_date IS NOT NULL AND f.first_order_date < c.signup_date THEN 1
           ELSE 0
       END AS pre_signup_order_flag,
       CASE WHEN f.first_order_date IS NOT NULL THEN 1 ELSE 0 END AS is_active_buyer
FROM stg_customers c
LEFT JOIN cust_first_order f ON f.customer_id = c.customer_id;

INSERT INTO dim_product
SELECT product_id,
       TRIM(product_name) AS product_name,
       TRIM(category)     AS category,
       TRIM(sub_category) AS sub_category,
       unit_cost,
       unit_price,
       ROUND(unit_price - unit_cost, 2) AS unit_margin,
       ROUND(100.0 * (unit_price - unit_cost) / NULLIF(unit_price, 0), 2) AS gross_margin_pct,
       CASE
           WHEN unit_price < 1500 THEN 'Budget (<1.5K)'
           WHEN unit_price < 15000 THEN 'Mid-Range (1.5K-15K)'
           ELSE 'Premium (15K+)'
       END AS price_tier
FROM stg_products;

WITH dedup_orders AS (
    SELECT order_id, order_date, customer_id, ship_mode,
           ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY order_date) AS rn
    FROM stg_orders
)
INSERT INTO fact_orders
SELECT o.order_id,
       o.order_date,
       o.customer_id,
       TRIM(o.ship_mode) AS ship_mode,
       CASE WHEN o.order_date < c.raw_signup_date THEN 1 ELSE 0 END AS pre_signup_anomaly
FROM dedup_orders o
JOIN dim_customer c ON c.customer_id = o.customer_id
WHERE o.rn = 1;

INSERT INTO fact_sales
SELECT oi.order_item_id,
       oi.order_id,
       o.order_date,
       o.customer_id,
       oi.product_id,
       o.ship_mode,
       oi.quantity,
       COALESCE(oi.discount, 0.0) AS discount_rate,
       CASE WHEN oi.discount IS NULL THEN 1 ELSE 0 END AS discount_imputed_flag,
       CASE
           WHEN COALESCE(oi.discount, 0.0) = 0     THEN '0% (No Discount)'
           WHEN COALESCE(oi.discount, 0.0) <= 0.10 THEN '1-10% (Safe)'
           WHEN COALESCE(oi.discount, 0.0) <= 0.20 THEN '11-20% (Erosive)'
           ELSE '21%+ (Severe Loss)'
       END AS discount_band,
       ROUND(oi.quantity * p.unit_price, 2) AS gross_revenue,
       ROUND(oi.quantity * p.unit_price * COALESCE(oi.discount, 0.0), 2) AS discount_amount,
       ROUND(oi.quantity * p.unit_price * (1.0 - COALESCE(oi.discount, 0.0)), 2) AS net_revenue,
       ROUND(oi.quantity * p.unit_cost, 2) AS total_cost,
       ROUND(oi.quantity * p.unit_price * (1.0 - COALESCE(oi.discount, 0.0)) - oi.quantity * p.unit_cost, 2) AS net_profit,
       ROUND(100.0 * (oi.quantity * p.unit_price * (1.0 - COALESCE(oi.discount, 0.0)) - oi.quantity * p.unit_cost)
             / NULLIF(oi.quantity * p.unit_price * (1.0 - COALESCE(oi.discount, 0.0)), 0), 2) AS line_margin_pct,
       CASE
           WHEN (oi.quantity * p.unit_price * (1.0 - COALESCE(oi.discount, 0.0)) - oi.quantity * p.unit_cost) < 0
           THEN 1 ELSE 0
       END AS is_loss_making,
       o.pre_signup_anomaly
FROM stg_order_items oi
JOIN fact_orders o ON o.order_id = oi.order_id
JOIN dim_product p ON p.product_id = oi.product_id;

-- Indexes for analytical query performance
CREATE INDEX idx_fact_sales_date     ON fact_sales(order_date);
CREATE INDEX idx_fact_sales_customer ON fact_sales(customer_id);
CREATE INDEX idx_fact_sales_product  ON fact_sales(product_id);
CREATE INDEX idx_fact_sales_order    ON fact_sales(order_id);

-- 4. Unified Analytical View (dim_date populated by Python ETL before view consumption)
DROP VIEW IF EXISTS vw_retail_analytics;
CREATE VIEW vw_retail_analytics AS
SELECT fs.order_item_id,
       fs.order_id,
       fs.order_date,
       dd.calendar_year,
       dd.quarter_label,
       dd.year_month,
       dd.fy_india,
       dd.fy_quarter,
       dd.is_festive_q4,
       fs.ship_mode,
       dc.customer_id,
       dc.segment,
       dc.region,
       dc.city,
       dp.product_id,
       dp.product_name,
       dp.category,
       dp.sub_category,
       dp.price_tier,
       dp.unit_cost,
       dp.unit_price,
       fs.quantity,
       fs.discount_rate,
       fs.discount_band,
       fs.gross_revenue,
       fs.discount_amount,
       fs.net_revenue,
       fs.total_cost,
       fs.net_profit,
       fs.line_margin_pct,
       fs.is_loss_making,
       fs.pre_signup_anomaly
FROM fact_sales fs
JOIN dim_date dd     ON dd.date_key    = fs.order_date
JOIN dim_customer dc ON dc.customer_id = fs.customer_id
JOIN dim_product dp  ON dp.product_id  = fs.product_id;
