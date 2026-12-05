# Supply Chain — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `inventory_snapshots_clean` `*:1` `products_clean` (`product_id`); `purchase_orders_clean` `*:1` `products_clean` (`product_id`) & `*:1` `suppliers_clean` (`supplier_id`, includes `-1` Unknown).
- **DAX:** `Stockout Rate % = AVERAGE(inventory_snapshots_clean[stockout])`, `On-Time Delivery % = DIVIDE(CALCULATE(COUNTROWS(purchase_orders_clean), purchase_orders_clean[has_unknown_supplier]=0, purchase_orders_clean[is_on_time]=1), CALCULATE(COUNTROWS(purchase_orders_clean), purchase_orders_clean[has_unknown_supplier]=0), 0)`.
- **Tableau:** `Lead Time Variance = [actual_lead_days] - [nominal_lead_time_days]`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
