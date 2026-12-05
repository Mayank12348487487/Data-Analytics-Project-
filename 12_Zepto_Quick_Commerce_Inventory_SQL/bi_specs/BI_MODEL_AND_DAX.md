# Zepto Inventory — BI Data Dictionary, Schema, DAX & Tableau Specs
- **Table:** `zepto_inventory_clean` (`3,731` rows; `mrp_inr`, `discounted_price_inr`, `out_of_stock` 0/1, `weight_tier`).
- **DAX:** `Est Inventory Value = SUMX(zepto_inventory_clean, zepto_inventory_clean[discounted_price_inr] * zepto_inventory_clean[availableQuantity])`, `Stockout Rate % = AVERAGE(zepto_inventory_clean[out_of_stock])`.
- **Tableau:** `Price Per Gram = [discounted_price_inr] / NULLIF([weightInGms], 0)`, `High MRP Stockout = IIF([out_of_stock]=1 AND [mrp_inr]>300, 1, 0)`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
