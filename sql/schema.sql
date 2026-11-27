PRAGMA foreign_keys = ON;
CREATE TABLE vacancies (vacancy_id TEXT PRIMARY KEY, department TEXT NOT NULL, role_title TEXT NOT NULL, location TEXT NOT NULL, opened_date TEXT NOT NULL);
CREATE TABLE sources (source_id TEXT PRIMARY KEY, source_name TEXT NOT NULL);
CREATE TABLE applications (application_id TEXT PRIMARY KEY, vacancy_id TEXT NOT NULL REFERENCES vacancies(vacancy_id), source_id TEXT NOT NULL REFERENCES sources(source_id), applied_date TEXT NOT NULL, application_month TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('Hired','Rejected','Withdrawn','Active')), hired_date TEXT, days_to_hire INTEGER, sourcing_cost_gbp REAL NOT NULL CHECK(sourcing_cost_gbp >= 0));
CREATE TABLE stages (event_id TEXT PRIMARY KEY, application_id TEXT NOT NULL REFERENCES applications(application_id), stage TEXT NOT NULL, stage_order INTEGER NOT NULL, start_date TEXT NOT NULL, end_date TEXT, elapsed_days INTEGER NOT NULL CHECK(elapsed_days >= 0), target_days INTEGER NOT NULL, outcome TEXT NOT NULL CHECK(outcome IN ('Pass','Reject','Withdraw','Pending')), is_closed INTEGER NOT NULL CHECK(is_closed IN (0,1)), is_breached INTEGER NOT NULL CHECK(is_breached IN (0,1)));
CREATE INDEX ix_apps_vacancy ON applications(vacancy_id);
CREATE INDEX ix_stages_app ON stages(application_id);
CREATE INDEX ix_stages_stage ON stages(stage);
