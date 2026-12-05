-- =====================================================================
-- custom_analysis.sql | Netflix Content Catalog Analytics (Custom Rebuild)
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: dq_audit_summary
SELECT 'titles_count' AS check_name, COUNT(*) AS row_count, 'Unique show_id titles' AS notes FROM titles
UNION ALL
SELECT 'unknown_director', SUM(CASE WHEN director = 'Unknown' THEN 1 ELSE 0 END), 'Missing director metadata' FROM titles
UNION ALL
SELECT 'unknown_country', SUM(CASE WHEN country = 'Unknown' THEN 1 ELSE 0 END), 'Missing country metadata' FROM titles
UNION ALL
SELECT 'genre_bridge_rows', COUNT(*), 'Exploded title-genre bridge rows' FROM genres
UNION ALL
SELECT 'country_bridge_rows', COUNT(*), 'Exploded title-country bridge rows' FROM countries;

-- name: kpi_executive_summary
SELECT COUNT(*) AS total_titles,
       SUM(CASE WHEN type = 'Movie' THEN 1 ELSE 0 END) AS total_movies,
       SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END) AS total_tv_shows,
       ROUND(100.0 * AVG(CASE WHEN type = 'Movie' THEN 1.0 ELSE 0.0 END), 2) AS movie_share_pct,
       (SELECT COUNT(DISTINCT genre) FROM genres) AS unique_genres,
       (SELECT COUNT(DISTINCT country) FROM countries WHERE country <> 'Unknown') AS unique_countries,
       ROUND(AVG(CASE WHEN type = 'Movie' THEN duration_value END), 2) AS avg_movie_duration_min,
       ROUND(AVG(CASE WHEN type = 'TV Show' THEN duration_value END), 2) AS avg_tv_seasons
FROM titles;

-- name: top_genres_by_type
SELECT g.genre,
       COUNT(*) AS total_titles,
       SUM(CASE WHEN t.type = 'Movie' THEN 1 ELSE 0 END) AS movies,
       SUM(CASE WHEN t.type = 'TV Show' THEN 1 ELSE 0 END) AS tv_shows
FROM genres g
JOIN titles t ON t.show_id = g.show_id
GROUP BY g.genre
ORDER BY total_titles DESC
LIMIT 12;

-- name: top_countries
SELECT c.country,
       COUNT(DISTINCT c.show_id) AS titles,
       SUM(CASE WHEN t.type = 'Movie' THEN 1 ELSE 0 END) AS movies,
       SUM(CASE WHEN t.type = 'TV Show' THEN 1 ELSE 0 END) AS tv_shows
FROM countries c
JOIN titles t ON t.show_id = c.show_id
WHERE c.country <> 'Unknown'
GROUP BY c.country
ORDER BY titles DESC
LIMIT 10;

-- name: rating_mix
SELECT rating,
       COUNT(*) AS titles,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM titles), 2) AS share_pct
FROM titles
GROUP BY rating
ORDER BY titles DESC;

-- name: additions_by_year
SELECT CAST(year_added AS INTEGER) AS year_added,
       SUM(CASE WHEN type = 'Movie' THEN 1 ELSE 0 END) AS movies_added,
       SUM(CASE WHEN type = 'TV Show' THEN 1 ELSE 0 END) AS tv_shows_added,
       COUNT(*) AS total_added
FROM titles
WHERE year_added IS NOT NULL
GROUP BY CAST(year_added AS INTEGER)
ORDER BY year_added;
