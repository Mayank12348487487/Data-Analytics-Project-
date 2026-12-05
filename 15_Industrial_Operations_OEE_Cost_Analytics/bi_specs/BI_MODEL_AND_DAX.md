# Industrial Operations — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `production_log_clean` `*:1` `lines_clean` (`line_id`); `monthly_costs_clean` `*:1` `lines_clean` (`line_id`).
- **DAX:** `Availability % = DIVIDE(SUMX(production_log_clean, production_log_clean[planned_minutes]-production_log_clean[downtime_minutes]), SUM(production_log_clean[planned_minutes]))`, `Quality % = DIVIDE(SUMX(production_log_clean, production_log_clean[units_produced]-production_log_clean[units_defective]), SUM(production_log_clean[units_produced]))`, `Cost Per Unit = DIVIDE(SUM(monthly_costs_clean[amount]), SUM(production_log_clean[units_produced]))`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
