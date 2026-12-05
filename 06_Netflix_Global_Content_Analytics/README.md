# Netflix Global Content Catalog Analytics — Custom Portfolio Rebuild

> **Portfolio Watermark:** `MY DATA ANALYTICS PORTFOLIO`  

## 1. Business Problem & Audit Findings
- **Problem:** Analyze Netflix's content library (**8,807 titles**) across formats, genres, countries, ratings, and release/addition trends.
- **Audit Fixes:** Original repo lacked SQL queries and `Screenshots/`, raw `netflix_titles.csv` was gitignored, and `unique_countries` (excluding `Unknown`) is **126** (original README stated `121`). Added `month_added` and `content_lag_years` features.

## 2. Verified Insights & Recommendations
- **Format Mix:** **69.62%** Movies (`6,131`, avg **99.56 min**) vs **30.38%** TV Shows (`2,676`, avg **1.76 seasons**).
- **Geography:** **United States** (`3,689` titles), **India** (`1,046` titles — 92% Movies!), and **United Kingdom** (`804` titles) lead production. **Japan** (`199` TV vs `119` Movies) and **South Korea** (`170` TV vs `61` Movies) skew strongly toward series.
- **Genres & Ratings:** `International Movies` (`2,752`), `Dramas` (`2,427`), and `Comedies` (`1,674`) dominate; `TV-MA` (**36.4%**) and `TV-14` (**24.5%**) make up >60% of the catalog.

## 3. Artifacts & Dashboard
- SQL: [custom_analysis.sql](sql/custom_analysis.sql) | Python: [rebuild_and_analyze.py](python/rebuild_and_analyze.py) | Notebook: [Netflix_Analysis_Custom.ipynb](python/Netflix_Analysis_Custom.ipynb) | Excel: [Netflix_Clean_Model.xlsx](data/powerbi_tableau_import/Netflix_Clean_Model.xlsx) | BI Specs: [BI_MODEL_AND_DAX.md](bi_specs/BI_MODEL_AND_DAX.md)

![Netflix Catalog Dashboard](dashboards/Netflix_Catalog_Dashboard_Custom.png)
