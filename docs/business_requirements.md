# Business requirements and acceptance criteria

## Objective and scope

Provide a recruitment operations lead with trustworthy pipeline visibility and a way to explore interview turnaround assumptions. Scope covers a synthetic application cohort, stage histories, sourcing costs and data exceptions. It excludes candidate selection, prediction, protected attributes, headcount forecasting and actual financial savings.

## Stakeholders

| Stakeholder | Decision or need |
|---|---|
| Recruitment operations lead | Prioritise overdue queues and process pilots |
| Recruiter | Identify pending stages that need follow-up |
| Hiring manager | Understand interview turnaround and feedback ownership |
| HR data owner | Reconcile accepted, rejected and raw records |
| Analyst | Reproduce metrics and explain uncertainty |

## Requirements and traceability

| ID | Requirement | Acceptance criterion | Evidence |
|---|---|---|---|
| R01 | Reconcile incoming application records | Raw = accepted + quarantined, with reason codes | run_manifest, quality CSV, reconciliation test |
| R02 | Report application-to-hire conversion | Hires / all accepted applications; handle zero denominator | executive_kpis SQL, Hire Rate DAX |
| R03 | Separate completed durations from pending ages | Closed averages exclude pending; pending age uses fixed snapshot | stage_bottlenecks SQL, elapsed-date test |
| R04 | Compare sources transparently | Show counts, rates and sourcing-only cost per hire | source_performance SQL, dashboard |
| R05 | Explore bounded interview changes | 0 days leaves baseline unchanged; duration never negative | scenario SQL, scenario tests, browser slider |
| R06 | Permit department/source analysis | Filters propagate from dimensions to both fact tables | model relationships, browser filter implementation |
| R07 | Preserve reproducibility | Fixed seed/snapshot, one-command pipeline, portable paths | pipeline.py and GitHub Actions |
| R08 | Avoid candidate personal data | Synthetic IDs only; no real CVs, emails or demographics | raw/processed data dictionaries |

## User stories

- As an operations lead, I want to compare completed stage durations so I can choose a process pilot.
- As a recruiter, I want pending applications sorted by days over target so I can prioritise follow-up.
- As a data owner, I want invalid rows quarantined rather than silently repaired so I can audit exclusions.
- As a hiring manager, I want to change an interview-delay assumption so I can understand the arithmetic effect without confusing it with a forecast.

## Proposed process

Current-state hypothesis: applications tracked across separate files, no common stage target and inconsistent feedback ownership. This is a proposed scenario, not a researched employer process.

```mermaid
flowchart TD
 A[Raw extracts] --> B[Validate and reconcile]
 B --> C[Accepted applications and stages]
 B --> D[Exception queue]
 C --> E[SQL metrics and dashboards]
 E --> F[Prioritise overdue stages]
 F --> G[Assign feedback owner]
 G --> H[Monitor pilot outcomes]
 D --> I[Review source corrections]
 I --> A
```

## Nonfunctional requirements

No credentials or external API calls for core execution. Standard-library Python. Offline dashboard. Explicit snapshot and definitions. Results auditable to CSV and SQL. Browser controls labelled and keyboard accessible; full accessibility certification has not been performed.

## Change control

Any definition change must update the KPI catalogue, SQL, DAX, browser calculation and tests together. Do not compare a new seed/snapshot with old results without labelling the changed population.
