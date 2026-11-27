# Browser dashboard verification

The actual dashboard JavaScript was executed in a lightweight Node test environment with supplied data. Checks covered initial totals (2,400 applications and 567 hires), default scenario (20.02 -> 17.02 days), zero-day scenario, department filtering, department/source intersection, empty populations, reset and global quality reconciliation. No NaN/Infinity was found in the empty-state KPI output.

This is a calculation/control-logic smoke test, not a browser screenshot or visual/accessibility test. Browser rendering, keyboard behaviour, actual file downloads and responsive layouts remain to be reviewed in a browser. Run `node tests/dashboard_logic.cjs` if Node is installed; Node is optional for the Python/SQL pipeline.
