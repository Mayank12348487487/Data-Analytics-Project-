# FNP Sales — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `orders_clean` `*:1` `customers_clean` (`Customer_ID`), `*:1` `products_clean` (`Product_ID`).
- **DAX:** `Total Revenue INR = SUMX(orders_clean, orders_clean[Quantity] * RELATED(products_clean[price_inr]))`, `Avg Delivery Days = AVERAGE(orders_clean[delivery_days])`, `AOV INR = DIVIDE([Total Revenue INR], COUNTROWS(orders_clean), 0)`.
- **Tableau:** `Order Revenue = [Quantity] * [price_inr]`, `Delivery Days = DATEDIFF('day', [Order_Date], [Delivery_Date])`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
