# Explain the project in an interview

## One-minute explanation

This AI-assisted portfolio connects my recruitment operations background with analytical methods. It uses 2,400 synthetic applications and 4,678 stage events. A Python pipeline creates and validates the data, quarantines 34 planted defects, loads SQLite, and exports 12 analyses. I separate completed stage durations from pending queue ages, compare sources with counts and uncertainty, and model a bounded interview-delay scenario. There is an offline interactive dashboard and Power BI source definitions. I would only claim Power BI Desktop verification after completing its separate refresh checks.

## Questions to practise

1. Why separate application and stage grains? Joining them can multiply application counts and sourcing costs.
2. Why not call the metric time-to-fill? No vacancy closure/headcount model; it is application-to-hire time among hires.
3. Why exclude pending rows from average completed duration? Their stage is unfinished; report their age separately rather than treating it as final duration.
4. Is a source's higher hire rate proof it is better? No; roles, cohort maturity and designed synthetic probabilities influence it.
5. Does the scenario prove a three-day improvement? No; it subtracts a bounded assumption while holding outcomes constant.
6. Which SQL techniques are shown? Joins, conditional aggregation, NULLIF, CTEs, DENSE_RANK, LAG and rolling windows.
7. What is a Wilson interval? An interval for a binomial proportion; it communicates sampling uncertainty, not confounding or generator bias.
8. What would production need? Requirements workshops, authorised data access, source contracts, operational targets, monitored refresh, privacy controls and pilot evaluation.

## Before putting it forward

Run the pipeline, explain three SQL queries line by line, change a target and trace its effect, exercise dashboard filters, then open and reconcile the Power BI project. Keep a note of your own edits and explain the AI assistance honestly.
