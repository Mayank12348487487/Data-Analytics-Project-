# Wastewater Effluent Quality — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Audit & Rebuild Summary
- **Dataset:** Real UCI urban wastewater treatment plant sensor data (`165` daily rows, `147` complete compliance days). Preserves sensor gaps as `NULL` without synthetic imputation. Note: `water_treatment_clean.csv` was gitignored in original repo and is restored in `CUSTOM_VERSION/data/clean/`.
- **Verified KPIs:** **95.92%** regulatory compliance (`BOD <= 40`, `COD <= 160`, `SS <= 60` mg/L); **88.77%** global BOD removal (**83.62%** in biological secondary stage vs **37.64%** in primary settler); avg effluent **19.81 mg/L BOD**, **87.82 mg/L COD**, **23.63 mg/L SS**.
- **Artifacts:** [custom_analysis.sql](sql/custom_analysis.sql) | [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | [Wastewater_Clean_Model.xlsx](data/powerbi_tableau_import/Wastewater_Clean_Model.xlsx) | [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Wastewater Quality Dashboard](dashboards/Wastewater_Quality_Dashboard_Custom.png)
