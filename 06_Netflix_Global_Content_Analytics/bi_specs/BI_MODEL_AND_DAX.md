# Netflix Catalog — BI Data Dictionary, Star Schema, DAX & Tableau Specs
- **Star Schema:** `titles_clean[show_id]` `1:*` `genres_clean[show_id]` and `1:*` `countries_clean[show_id]` (or bidirectional bridge filter).
- **Power BI DAX:** `Total Titles = DISTINCTCOUNT(titles_clean[show_id])`, `Movies = CALCULATE([Total Titles], titles_clean[type]="Movie")`, `TV Shows = CALCULATE([Total Titles], titles_clean[type]="TV Show")`, `Avg Movie Duration = CALCULATE(AVERAGE(titles_clean[duration_value]), titles_clean[type]="Movie")`.
- **Tableau Fields:** `Movie Share = COUNTD(IF [type]="Movie" THEN [show_id] END) / COUNTD([show_id])`, `Content Lag Years = [year_added] - [release_year]`.
- **Watermark:** `MY DATA ANALYTICS PORTFOLIO`.
