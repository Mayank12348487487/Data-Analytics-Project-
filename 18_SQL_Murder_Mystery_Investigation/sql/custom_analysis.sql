-- =====================================================================
-- custom_analysis.sql | SQL Murder Mystery & SQL City Crime Profile
-- Portfolio: MY DATA ANALYTICS PORTFOLIO
-- =====================================================================

-- name: crime_types_city_summary
SELECT type, COUNT(*) AS incidents
FROM crime_scene_report
GROUP BY type
ORDER BY incidents DESC;

-- name: murder_mystery_culprit_chain
SELECT 'Hitman' AS role, p.id AS person_id, p.name, dl.plate_number, m.id AS gym_member_id, i.transcript
FROM person p
JOIN drivers_license dl ON dl.id = p.license_id
JOIN get_fit_now_member m ON m.person_id = p.id
JOIN interview i ON i.person_id = p.id
WHERE m.id LIKE '48Z%' AND m.membership_status = 'gold' AND dl.plate_number LIKE '%H42W%'
UNION ALL
SELECT 'Mastermind' AS role, p.id AS person_id, p.name, dl.plate_number, NULL AS gym_member_id,
       'Attended SQL Symphony Concert 3x in Dec 2017; Tesla Model S; Income $' || inc.annual_income AS transcript
FROM person p
JOIN drivers_license dl ON dl.id = p.license_id
JOIN income inc ON inc.ssn = p.ssn
JOIN facebook_event_checkin fb ON fb.person_id = p.id
WHERE dl.gender = 'female'
  AND dl.hair_color = 'red'
  AND dl.car_make = 'Tesla'
  AND dl.car_model = 'Model S'
  AND fb.event_name = 'SQL Symphony Concert'
  AND fb.date BETWEEN 20171201 AND 20171231
GROUP BY p.id, p.name, dl.plate_number, inc.annual_income
HAVING COUNT(*) = 3;
