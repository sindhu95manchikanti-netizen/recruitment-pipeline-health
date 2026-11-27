-- Each named section is executed independently and exported by the pipeline.
-- Calendar-day durations. The snapshot is fixed at 2026-10-31.
-- name: executive_kpis
SELECT COUNT(*) applications, SUM(status='Hired') hires,
 ROUND(100.0*SUM(status='Hired')/NULLIF(COUNT(*),0),2) hire_rate_pct,
 ROUND(AVG(days_to_hire),2) avg_days_to_hire,
 SUM(status='Active') active_applications,
 ROUND(SUM(sourcing_cost_gbp)/NULLIF(SUM(status='Hired'),0),2) sourcing_cost_per_hire_gbp
FROM applications;
-- name: source_performance
SELECT s.source_name, COUNT(*) applications, SUM(a.status='Hired') hires,
 ROUND(100.0*SUM(a.status='Hired')/COUNT(*),2) hire_rate_pct,
 ROUND(AVG(a.days_to_hire),2) avg_days_to_hire,
 ROUND(SUM(a.sourcing_cost_gbp)/NULLIF(SUM(a.status='Hired'),0),2) sourcing_cost_per_hire_gbp
FROM applications a JOIN sources s USING(source_id)
GROUP BY s.source_name ORDER BY hire_rate_pct DESC;
-- name: department_performance
SELECT v.department, COUNT(*) applications, SUM(a.status='Hired') hires,
 ROUND(AVG(a.days_to_hire),2) avg_days_to_hire, SUM(a.status='Active') active_applications
FROM applications a JOIN vacancies v USING(vacancy_id)
GROUP BY v.department ORDER BY avg_days_to_hire DESC;
-- name: stage_bottlenecks
SELECT stage, MIN(stage_order) stage_order, COUNT(*) entered,
 SUM(is_closed) completed, SUM(1-is_closed) pending,
 ROUND(AVG(CASE WHEN is_closed=1 THEN elapsed_days END),2) avg_completed_days,
 ROUND(100.0*SUM(CASE WHEN is_closed=1 THEN is_breached ELSE 0 END)/NULLIF(SUM(is_closed),0),2) closed_breach_pct,
 SUM(CASE WHEN is_closed=0 THEN is_breached ELSE 0 END) pending_overdue
FROM stages GROUP BY stage ORDER BY stage_order;
-- name: monthly_cohorts
SELECT application_month, COUNT(*) applications, SUM(status='Hired') hires,
 SUM(status='Active') active_applications,
 ROUND(100.0*SUM(status='Hired')/COUNT(*),2) snapshot_hire_rate_pct
FROM applications GROUP BY application_month ORDER BY application_month;
-- name: application_status
SELECT status, COUNT(*) applications FROM applications GROUP BY status;
-- name: ageing_queue
SELECT a.application_id, v.department, s.stage, s.elapsed_days,
 s.target_days, s.elapsed_days-s.target_days days_over_target
FROM stages s JOIN applications a USING(application_id) JOIN vacancies v USING(vacancy_id)
WHERE s.is_closed=0 AND s.is_breached=1 ORDER BY days_over_target DESC, a.application_id;
-- name: funnel
SELECT 'Applications' stage, 0 stage_order, COUNT(*) entrants FROM applications
UNION ALL SELECT stage, MIN(stage_order), COUNT(*) FROM stages GROUP BY stage
UNION ALL SELECT 'Hired',4,COUNT(*) FROM applications WHERE status='Hired' ORDER BY stage_order;
-- name: ranked_sources_by_department
WITH grouped AS (
 SELECT v.department,s.source_name,COUNT(*) applications,SUM(a.status='Hired') hires
 FROM applications a JOIN vacancies v USING(vacancy_id) JOIN sources s USING(source_id)
 GROUP BY v.department,s.source_name
), rates AS (
 SELECT *,1.0*hires/applications hire_rate FROM grouped WHERE applications>=30
)
SELECT *,DENSE_RANK() OVER(PARTITION BY department ORDER BY hire_rate DESC) source_rank
FROM rates ORDER BY department,source_rank;
-- name: monthly_trend
WITH m AS (SELECT application_month,COUNT(*) applications FROM applications GROUP BY application_month)
SELECT *,LAG(applications) OVER(ORDER BY application_month) previous_month,
 ROUND(AVG(applications) OVER(ORDER BY application_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW),2) rolling_3month_applications
FROM m ORDER BY application_month;
-- name: interview_delay_by_department
SELECT v.department,COUNT(*) completed_interviews,ROUND(AVG(s.elapsed_days),2) avg_days,
 ROUND(100.0*SUM(s.is_breached)/COUNT(*),2) breach_pct
FROM stages s JOIN applications a USING(application_id) JOIN vacancies v USING(vacancy_id)
WHERE s.stage='Interview' AND s.is_closed=1 GROUP BY v.department ORDER BY avg_days DESC;
-- name: scenario_hired_interview
-- Hypothetical removal of up to 3 calendar days from completed interviews of hired applicants.
-- Holds all outcomes and other stage durations constant; NOT a causal forecast.
WITH h AS (
 SELECT a.application_id,a.days_to_hire,MIN(s.elapsed_days,3) days_removed
 FROM applications a JOIN stages s USING(application_id)
 WHERE a.status='Hired' AND s.stage='Interview' AND s.is_closed=1
)
SELECT COUNT(*) hired_applications,ROUND(AVG(days_to_hire),2) baseline_avg_days,
 ROUND(AVG(days_to_hire-days_removed),2) scenario_avg_days,
 ROUND(AVG(days_removed),2) avg_days_removed FROM h;
