# Sales Pipeline — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `orders_clean` `*:1` `customers_clean` (`customer_id`), `*:1` `products_clean` (`product_id`).
- **DAX:** `Completed Revenue = CALCULATE(SUM(orders_clean[net_revenue]), orders_clean[order_status]="Completed")`, `Lost Order % = DIVIDE(CALCULATE(COUNTROWS(orders_clean), orders_clean[order_status] IN {"Cancelled","Returned"}), COUNTROWS(orders_clean), 0)`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
