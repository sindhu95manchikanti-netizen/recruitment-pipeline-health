# KPI definitions

| Metric | Definition and denominator | Exclusions and interpretation |
|---|---|---|
| Applications | Count of accepted application IDs | Not unique people; no real candidate identity |
| Hires | Applications with status Hired | Offer stage passed and completed |
| Snapshot hire rate | Hires / accepted applications | Includes Active in denominator; not a final cohort conversion rate |
| Mean days to hire | Mean hired_date minus applied_date among Hired | Calendar days, hires only; not vacancy time-to-fill |
| Median days to hire | Median of the same hired population | Supplied as DAX; not used to claim validation of the DAX engine |
| Sourcing cost per hire | Sum sourcing_cost_gbp at application grain / hires | No payroll, success fees or overheads; blank when no hires |
| Stage entrants | Count of stage event IDs per stage | One event per application and stage; re-entry is not simulated |
| Mean closed stage days | Mean elapsed_days where is_closed=1 | Pending/censored stages excluded |
| Closed breach rate | Closed rows with elapsed > target / closed rows | Equal-to-target is not a breach |
| Pending overdue | Pending rows with elapsed > target | Ages computed at fixed snapshot, not today |
| Scenario days | Hired days_to_hire minus min(selected days, completed Interview days) | Holds outcomes and other durations fixed; no causality claim |
| Quality rejection rate | Quarantined raw copies / raw application rows | Raw-row rate, not unique-candidate rate |

Monthly metrics use application-month cohorts. Hire counts attributed to application month must not be called hires made in that calendar month. Filtering stages to one stage can change stage measures; it should not multiply application-level cost measures. Quality totals remain disconnected from business filters.
