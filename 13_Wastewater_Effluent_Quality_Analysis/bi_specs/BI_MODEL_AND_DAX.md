# Wastewater Quality — BI Data Dictionary, DAX & Tableau Specs
- **Table:** `water_treatment_clean` (`165` daily sensor records, `NULL`s preserved).
- **DAX:** `Compliance Rate % = DIVIDE(CALCULATE(COUNTROWS(water_treatment_clean), water_treatment_clean[effluent_bod_mgl]<=40, water_treatment_clean[effluent_cod_mgl]<=160, water_treatment_clean[effluent_ss_mgl]<=60, NOT(ISBLANK(water_treatment_clean[effluent_bod_mgl]))), CALCULATE(COUNTROWS(water_treatment_clean), NOT(ISBLANK(water_treatment_clean[effluent_bod_mgl]))), 0)`.
- **Tableau:** `Compliant Flag = IF [effluent_bod_mgl]<=40 AND [effluent_cod_mgl]<=160 AND [effluent_ss_mgl]<=60 THEN 1 ELSE 0 END`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
