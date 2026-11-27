# Open and verify the Power BI project

## What is included

`Recruitment.pbip` points to `Recruitment.Report`, which points relatively to `Recruitment.SemanticModel`. The report uses documented PBIR files; the model uses TMDL, CSV imports, Power Query M and 16 DAX measures. Source-controlled files are supplied instead of a binary PBIX.

## Desktop setup

1. Install current Microsoft Power BI Desktop from Microsoft's official website or Microsoft Store. This package contains no installer and requires no paid licence for local Desktop authoring.
2. Extract the project fully. Run `python src/pipeline.py` then `python scripts/build_powerbi.py` from the root if regenerating.
3. Open `powerbi/Recruitment.pbip` in Power BI Desktop. If your release requires it, enable the supported project/TMDL options under File > Options; restart when prompted. Do not use the Report Server edition.
4. Choose Transform data > Edit parameters. Change **RootFolder** from `C:\portfolio\recruitment-pipeline-health\data\processed` to the absolute local folder containing the processed CSVs. Do not include a final slash. It must point to `data/processed`, not the ZIP or `powerbi` directory.
5. Apply and refresh. If the parameter cannot be reached before first load, edit only the quoted path in `Recruitment.SemanticModel/definition/expressions.tmdl`, then reopen. Preserve escaping and the rest of the expression. Do not rerun the builder after changing the path unless you intend to reset it.
6. Verify the Relationships view: Vacancies 1 -> * Applications; Sources 1 -> * Applications; Applications 1 -> * Stages. Use single-direction filtering. Quality and Scenario have no relationship.
7. Reconcile the cards to `outputs/executive_kpis.csv`: applications 2,400; hires 567; hire rate approximately 23.63%; mean days to hire approximately 20.02.
8. On the Scenario page choose **one** days_removed value. No selection or multiple selection defaults to 3 days by the DAX measure. At 0, scenario and baseline must agree. At 3, compare `outputs/scenario_hired_interview.csv`.
9. Check all four pages, test department slicers, check blank/zero cases and ensure percentages are formatted as percentages.
10. Save as PBIX if desired. Take screenshots only after a successful refresh. Update `docs/validation_status.md` with your Desktop version, refresh date, reconciled totals and any fixes.

## Pages

- Overview: KPI cards, department selector, source rates, cohort trend, department results and status.
- Bottlenecks: completed-stage days, overdue pending count, stage SLA detail and department selector.
- Interview Scenario: disconnected days-removed selector, baseline/scenario cards and department comparison.
- Data Quality: quarantined raw-row count and exception table; intentionally independent of department filters.

## Scope of checks

All JSON parses, visual bounds and table references were checked offline. The metadata has not been run through Microsoft's JSON-schema validator, a TMDL parser, an M engine or a DAX engine. It has not been rendered in Desktop. If Desktop reports a version or formatting error, preserve the error and correct the source before publishing. The report is a source draft until these checks pass.

## Why CSV imports rather than a live SQLite connection

SQL is executed reproducibly in SQLite, and results are exported as CSV. The model imports validated fact/dimension CSVs so that a recruiter does not need an SQLite ODBC driver or database credentials. DAX recalculates metrics under filters. CSVs are an explicit handoff between the pipeline and Power BI; this is not a claim of live SQL DirectQuery.

## Source format references

PBIR follows Microsoft's report schema family `https://developer.microsoft.com/json-schemas/fabric/item/report/definition/`. The builder uses versioned public schema declarations for report, pages, visuals and project files. A schema declaration is not evidence that schema validation has run.
