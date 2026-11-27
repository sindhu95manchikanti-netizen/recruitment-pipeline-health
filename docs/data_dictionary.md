# Data dictionary

All identifiers and records are synthetic. Blank CSV cells become SQL NULL or Power Query null. Dates use ISO YYYY-MM-DD. Date differences use elapsed calendar days with no +1. Snapshot is 2026-10-31.

| File/table | Grain | Key and important fields |
|---|---|---|
| vacancies | One vacancy campaign | vacancy_id PK; department, role_title, location, opened_date |
| sources | One sourcing channel | source_id PK; source_name |
| applications | One application to a vacancy | application_id PK; vacancy_id/source_id FK; applied_date, application_month, status, hired_date, days_to_hire, sourcing_cost_gbp |
| stages | One entered stage per application | event_id PK; application_id FK; stage, stage_order, start_date, end_date, elapsed_days, target_days, outcome, is_closed, is_breached |
| quality_issues | One quarantined raw application row | raw_row CSV line number, application_id, semicolon-separated reason codes |
| scenario | One selectable assumption | days_removed integer 0 through 10; disconnected table |

## Field semantics

- `status`: Hired, Rejected, Withdrawn or Active. Applications are not candidate-level decisions made by the tool.
- `hired_date`, `days_to_hire`: populated only for Hired.
- `sourcing_cost_gbp`: simulated acquisition spend per application, fixed by source; not a full cost model.
- `stage_order`: Screening=1, Interview=2, Offer=3.
- `outcome`: Pass, Reject, Withdraw or Pending. Offer Pass produces Hired status.
- `elapsed_days`: end minus start when closed; snapshot minus start when pending.
- `is_closed`: 1 if stage has an end date, otherwise 0.
- `is_breached`: 1 when elapsed_days strictly exceeds target_days.
- `target_days`: Screening=5, Interview=10, Offer=5, set as illustrative targets.

## Quality rules and reconciliation

34 added defect copies: 10 duplicate IDs, 8 missing sources, 6 future application dates, 5 orphan vacancies and 5 invalid statuses. A record may have more than one reason. Original valid applications are preserved. The quarantine audit records copies rejected, not original applications removed. Stage rows are restricted to accepted application IDs.

Further checks cover foreign keys, lifecycle consistency, stage chronology, pending status, nonnegative duration and hire-date arithmetic. The pipeline does not claim a production-grade arbitrary-extract ingestion engine; the input generator and schema define a bounded demonstration.

## Relationships

```mermaid
erDiagram
 VACANCIES ||--o{ APPLICATIONS : receives
 SOURCES ||--o{ APPLICATIONS : supplies
 APPLICATIONS ||--|{ STAGES : enters
```

Location is fixed per department in the generator and cannot support an independent location-effect analysis. Vacancies represent campaigns which can have multiple openings. No vacancy-closure date is available, so time-to-fill is not reported.
