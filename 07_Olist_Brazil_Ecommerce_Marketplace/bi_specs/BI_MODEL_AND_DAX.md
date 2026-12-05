# Olist Brazilian E-Commerce — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `order_items` (`*:1` `orders`, `*:1` `products`, `*:1` `sellers`); `orders` (`*:1` `customers`, `1:*` `payments`, `1:*` `reviews`).
- **Power BI DAX:** `Total GMV = SUM(cleaned_order_items[total_item_value])`, `Freight Ratio % = DIVIDE(SUM(cleaned_order_items[freight_value]), SUM(cleaned_order_items[price]), 0)`, `On-Time Delivery % = DIVIDE(CALCULATE(COUNTROWS(cleaned_orders), cleaned_orders[on_time_delivery]="On Time"), COUNTROWS(cleaned_orders), 0)`, `Avg Review = AVERAGE(cleaned_reviews[review_score])`.
- **Tableau Fields:** `On-Time Flag = IIF([on_time_delivery] = "On Time", 1, 0)`, `Freight Share = SUM([freight_value]) / SUM([total_item_value])`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
