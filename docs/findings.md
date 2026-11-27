# Findings and decision brief

All results below describe seeded synthetic data, not an employer's performance.
Snapshot: 2026-10-31. Seed: 73. Grain: one application per vacancy; stage events are a separate fact table.

## Executive findings

- 2,400 accepted applications across 80 vacancies; 4,678 stage events.
- 567 hires, a snapshot application-to-hire rate of 23.63%.
- Mean application-to-hire time among hired applicants: 20.02 calendar days.
- 265 applications remain active; these are not counted as completed durations.
- Interview is the slowest completed stage, averaging 11.27 days.
- 34 raw rows quarantined; all 34 planted defect rows identified. Existing valid originals are retained when duplicate copies are rejected.
- Sourcing cost per hire: GBP 84.96; this excludes salaries, agency success fees and overheads.

## Scenario, not a forecast

Remove up to three days from each hired applicant's completed Interview stage, never below zero.
Hold hires, other stages and all selection outcomes constant. Average application-to-hire time changes from
20.02 to 17.02 days, a modelled reduction of
3.0 days. This is arithmetic sensitivity analysis, not evidence that an intervention will cause that improvement.

## Source uncertainty

Hire rates use applications as denominator and include active cases. The following 95% Wilson intervals reflect binomial sampling uncertainty only;
they do not address synthetic design bias, different roles, or immature cohorts.

| Source | Applications | Hires | Hire rate | 95% interval |
|---|---:|---:|---:|---:|
| Referral | 469 | 144 | 30.7% | 26.7% to 35.02% |
| Careers site | 477 | 116 | 24.32% | 20.68% to 28.36% |
| Agency | 507 | 114 | 22.49% | 19.07% to 26.32% |
| Job board | 483 | 102 | 21.12% | 17.71% to 24.98% |
| LinkedIn | 464 | 91 | 19.61% | 16.25% to 23.47% |

## Recommended pilot

1. Trial a clear interview-feedback owner and turnaround target for one department.
2. Compare completed Interview durations and pending queue age before and after; monitor withdrawals and quality alongside speed.
3. Stratify source comparisons by department and cohort maturity before reallocating sourcing spend.
4. Keep rejected raw records in a visible exception queue with reason codes and reconciliation totals.

## Limits

The data generator intentionally makes Engineering interviews slower and referrals more likely to pass. Discovering those patterns validates the analysis, not a real labour-market claim.
Location and department are confounded in this generator: do not interpret location effects. Vacancies may have multiple openings; there is no requisition closure date or single-headcount constraint.
No candidate demographics, protected attributes, names, CVs or employer records are used. No automated candidate ranking is performed.
Recent cohorts are less mature. Mean time-to-hire includes only hires and is subject to selection bias. Pending stage ages are censored and reported separately.
