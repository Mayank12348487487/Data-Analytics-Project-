# Customer Retention — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `transactions_clean` `*:1` `customers_clean` (`customer_id`).
- **DAX:** `Total Revenue = SUM(transactions_clean[amount])`, `AOV = AVERAGE(transactions_clean[amount])`, `60D Active Customers = CALCULATE(DISTINCTCOUNT(transactions_clean[customer_id]), DATESINPERIOD(dim_date[date], DATE(2024,12,31), -60, DAY))`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
