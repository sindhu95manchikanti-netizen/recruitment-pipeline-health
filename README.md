# Recruitment Pipeline Health

[![Validate recruitment analytics](https://github.com/sindhu95manchikanti-netizen/recruitment-pipeline-health/actions/workflows/validate.yml/badge.svg)](https://github.com/sindhu95manchikanti-netizen/recruitment-pipeline-health/actions/workflows/validate.yml)

**A reproducible analyst portfolio combining Python, SQL, Power BI source files, data-quality controls and business analysis.**

Prepared for Sindhu Manchikanti with AI assistance. All data is synthetic. This project is independent of Randstad, Google, Amazon and any other employer.

## Business problem

A recruitment operations team needs to understand where applications wait, which queues need attention, and how sourcing spend relates to hiring outcomes. This project translates that problem into a documented data model, analytical SQL, an interactive dashboard and a bounded interview-feedback scenario.

## Verified results

- 2,434 raw application rows reconcile to **2,400 accepted and 34 quarantined**.
- 80 vacancies, five sources and **4,678 stage events**.
- 567 hires; snapshot application-to-hire rate **23.63%**.
- Mean application-to-hire time among hires: **20.02 calendar days**.
- 12 analytical SQL exports; 17 automated business/data tests passed locally and in GitHub Actions.

See [findings](docs/findings.md) for caveats and [validation status](docs/validation_status.md) for the exact scope of verification.

## Try it immediately

1. Download and extract the full project; keep all folders together.
2. Open **`dashboard/index.html`** in a browser. It works offline, with no installation and no server.
3. Filter department/source, inspect stage delays, change the scenario slider or export filtered applications.

This browser dashboard is a separate implementation, **not an embedded Power BI report**.

## Reproduce the analysis

Python 3.10 or newer; no third-party packages required for the core project.

```bash
python src/pipeline.py
python scripts/build_powerbi.py
python -m unittest discover -s tests -v
python scripts/validate_project.py
```

The pipeline regenerates the synthetic raw/processed data, rebuilds only its generated SQLite database, runs all SQL analyses, and updates dashboard data and findings. Fixed seed 73; fixed snapshot 31 October 2026. Run commands from the project root. On Windows, `py` can replace `python` where appropriate.

## Power BI

The repository includes a **PBIP/PBIR/TMDL source project**, with six tables, three relationships, 16 DAX measures, and 20 visual definitions across four pages. It is not a PBIX export.

Open `powerbi/Recruitment.pbip` in current Microsoft Power BI Desktop, update the `RootFolder` parameter to your local `data/processed` folder, and refresh. Full instructions, metric reconciliation targets and limitations are in [Power BI setup](powerbi/SETUP.md).

**Power BI Desktop is not installed in the authoring environment.** Source files have offline structural checks only; Microsoft-schema validation, TMDL/M execution, DAX evaluation and Power BI rendering remain unverified. Do not describe the Power BI dashboard as tested or publish screenshots until you have opened, refreshed and checked it. The runnable SQL analysis and browser dashboard are available independently.

## Repository guide

| Folder | Contents |
|---|---|
| `src/` | Seeded generator, cleaning, SQLite loading, analysis and dashboard export |
| `sql/` | Constrained schema, joins, CTEs, rankings and window-function analysis |
| `data/raw/` | Generated applications, stages, vacancies and sources |
| `data/processed/` | Validated CSVs, exception queue and queryable SQLite database |
| `outputs/` | 12 query exports and run manifest |
| `dashboard/` | Offline interactive dashboard with filters and scenario slider |
| `powerbi/` | PBIP entry point, PBIR visuals, TMDL model, DAX and setup |
| `notebooks/` | Executed SQL walkthrough with captured results |
| `docs/` | Requirements, dictionary, KPI rules, process maps, UAT, findings and interview guide |
| `tests/` | Reconciliation, lifecycle, boundary and reference tests |
| `.github/workflows/` | Rebuild and validate on push or pull request |

## Analysis choices

The application fact has one row per application, not one row per person. Stage events have a separate grain. Dimensions filter applications, which filter stages in one direction. Quality and scenario tables are deliberately disconnected. Joining stage rows to applications can multiply sourcing costs: aggregate at the correct grain.

Pending stage ages are censored; they are not included in completed-duration averages. Monthly results are application cohorts, not monthly hiring volumes. Sourcing costs exclude salaries, overheads and agency success fees. The interview scenario is arithmetic sensitivity analysis and holds outcomes constant.

The generator intentionally makes Engineering interviews slower and referrals more likely to pass. Findings demonstrate analytical methods, not real employer or labour-market performance. There is no candidate scoring or protected-attribute analysis.

## Publish to GitHub

See [publishing guide](docs/github_publish.md). Publish the extracted project contents rather than just uploading the ZIP. Keep private CVs, email addresses, credentials and personal documents out of the repository. Add the repository URL to your CV and LinkedIn only after publishing.

## Attribution and learning

This project was generated with ChatGPT assistance. Review and run the code, reproduce the figures and explain the business choices before presenting it as your portfolio work. Interview preparation is included. Do not claim real business savings or independent authorship of generated code.

## References

- [Microsoft Power BI projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [Microsoft PBIR report structure](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)
- [Microsoft TMDL](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)
- [SQLite window functions](https://www.sqlite.org/windowfunctions.html)
- [Python sqlite3](https://docs.python.org/3/library/sqlite3.html)

Code: MIT licence. Synthetic data: CC0 dedication; see DATA_LICENSE.md. No claim of uniqueness relative to all existing portfolio projects.
