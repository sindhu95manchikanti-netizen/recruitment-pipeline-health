# Verification status

## Executed

Python 3.12 core pipeline ran against seed 73 and snapshot 2026-10-31. SQLite schema and all 12 analyses executed. Seventeen automated tests passed, covering reconciliation, foreign keys, dates, stage continuity, hire lifecycle, pending state, funnel, breach boundaries, scenario bounds and Power BI table references. All Power BI JSON/project files parse and visuals fit page bounds. The Jupyter walkthrough has captured executed outputs.

## Pending or limited

Power BI Desktop is not installed in the authoring environment. The supplied PBIP/PBIR/TMDL is an editable source draft. Microsoft JSON-schema validation, TMDL parsing, M refresh, DAX engine evaluation and Desktop rendering have not been performed. No PBIX or genuine Power BI screenshot is supplied.

Browser UI verification, if performed, is recorded in `browser_review.md`. Static HTML/source checks are not the same as browser interaction testing. GitHub Actions validation passed on 27 November 2026 for commit `56583b32919678a48380eb737ca12bbb70b1e15e`. The hosted run rebuilt the Python/SQL pipeline, passed all 17 tests, checked Power BI file structure, and passed the dashboard calculation/control-logic smoke tests. [View the successful run](https://github.com/sindhu95manchikanti-netizen/recruitment-pipeline-health/actions/runs/46073999959).

The project is published at https://github.com/sindhu95manchikanti-netizen/recruitment-pipeline-health . Private CV and profile drafts are excluded from the repository. LinkedIn changes are tracked separately from this code project. Synthetic figures are not employment achievements. The project is AI-assisted and should be understood and personalised before being represented in an interview.
