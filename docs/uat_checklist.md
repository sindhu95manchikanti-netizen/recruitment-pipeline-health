# User acceptance checks

| Check | Expected result | Supplied verification |
|---|---|---|
| Rebuild pipeline | Same manifest for seed 73 and fixed snapshot | Executed |
| Raw row reconciliation | 2,434 = 2,400 + 34 | Automated pass |
| Hire population | 567; hired date and duration present | Automated pass |
| Stage population | 4,678; no orphan application references | Automated pass |
| Interview scenario at zero | Baseline unchanged | Automated arithmetic test |
| High scenario assumption | No negative total or stage duration | Automated arithmetic test |
| Stage targets | Breach only when elapsed strictly exceeds target | Automated pass |
| Dashboard initial state | Counts agree with manifest | Visual/browser review to record separately |
| Browser filters and slider | All cards/queues update; empty population handled | UI review to record separately |
| Power BI open/refresh | All six tables import without errors | Pending Desktop |
| Power BI KPI reconciliation | 2,400 apps; 567 hires; 23.63%; 20.02 days | Pending Desktop |
| Power BI scenario | Default/3-day totals match SQL export | Pending Desktop |

Before external publication, review the Desktop checks and capture screenshots. Automated checks do not replace business sign-off or visual QA.
