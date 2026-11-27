"""Reproducible synthetic recruitment analytics. Python 3.10+, standard library only."""
from __future__ import annotations
import csv, json, random, sqlite3, re, statistics, math
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 10, 31)
SEED = 73
STAGES = [('Screening', 5), ('Interview', 10), ('Offer', 5)]

def write_csv(path, rows, fields=None):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None: fields = list(rows[0]) if rows else []
    with path.open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)

def read_csv(path):
    with Path(path).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def generate():
    rng = random.Random(SEED)
    departments = {'Engineering':'IT Support Analyst','Finance':'Finance Assistant',
        'HR':'Recruitment Coordinator','Operations':'Operations Administrator'}
    vacancies=[]
    for i in range(80):
        dept=list(departments)[i%4]
        vacancies.append(dict(vacancy_id=f'V{i+1:03}',department=dept,role_title=departments[dept],
            location=['Belfast','Newtownabbey','Manchester','Leeds'][i%4],
            opened_date=(date(2026,1,1)+timedelta(days=rng.randrange(245))).isoformat()))
    source_names=['LinkedIn','Job board','Referral','Careers site','Agency']
    sources=[dict(source_id=f'S{i+1}',source_name=s) for i,s in enumerate(source_names)]
    apps=[]; events=[]
    for i in range(2400):
        v=vacancies[i%80]; sid=rng.randrange(5)
        applied=date.fromisoformat(v['opened_date'])+timedelta(days=rng.randrange(1,45))
        a=dict(application_id=f'A{i+1:05}',vacancy_id=v['vacancy_id'],source_id=f'S{sid+1}',
            applied_date=applied.isoformat(),application_month=applied.strftime('%Y-%m'),status='Active',
            hired_date='',days_to_hire='',sourcing_cost_gbp=[18,12,8,5,55][sid])
        cursor=applied
        for j,(stage,target) in enumerate(STAGES):
            duration=rng.randint(1,8) if j!=1 else rng.randint(4,15)+(7 if v['department']=='Engineering' else 0)
            end=cursor+timedelta(days=duration)
            pending=(rng.random()<0.06 or end>AS_OF)
            outcome='Pending' if pending else ('Withdraw' if rng.random()<0.05 else ('Pass' if rng.random()<([0.68,0.57,0.80][j]+(0.08 if sid==2 else 0)) else 'Reject'))
            elapsed=(AS_OF-cursor).days if pending else duration
            events.append(dict(event_id=f'E{len(events)+1:05}',application_id=a['application_id'],stage=stage,
                stage_order=j+1,start_date=cursor.isoformat(),end_date='' if pending else end.isoformat(),
                elapsed_days=elapsed,target_days=target,outcome=outcome,is_closed=int(not pending),is_breached=int(elapsed>target)))
            if pending: break
            cursor=end
            if outcome in ('Reject','Withdraw'):
                a['status']='Rejected' if outcome=='Reject' else 'Withdrawn'; break
            if j==2:
                a.update(status='Hired',hired_date=cursor.isoformat(),days_to_hire=(cursor-applied).days)
        apps.append(a)
    raw=list(apps)
    for i in range(34):
        row=dict(apps[i])
        if i<10: pass # Duplicate copies; original records remain valid.
        else:
            row['application_id']=f'X{i:05}'
            if i<18: row['source_id']=''
            elif i<24: row['applied_date']='2027-01-01'
            elif i<29: row['vacancy_id']='V999'
            else: row['status']='Unknown'
        raw.append(row)
    write_csv(ROOT/'data/raw/applications.csv',raw)
    write_csv(ROOT/'data/raw/stages.csv',events)
    write_csv(ROOT/'data/raw/vacancies.csv',vacancies)
    write_csv(ROOT/'data/raw/sources.csv',sources)
    return raw,events,vacancies,sources

def clean(raw, events, vacancies, sources):
    seen=set(); accepted=[]; issues=[]
    vids={x['vacancy_id'] for x in vacancies}; sids={x['source_id'] for x in sources}
    for n,row in enumerate(raw,2):
        reasons=[]; aid=row['application_id']
        if aid in seen: reasons.append('duplicate_application_id')
        if row['vacancy_id'] not in vids: reasons.append('invalid_vacancy_id')
        if row['source_id'] not in sids: reasons.append('missing_or_invalid_source')
        if row['status'] not in ('Hired','Rejected','Withdrawn','Active'): reasons.append('invalid_status')
        try:
            applied=date.fromisoformat(row['applied_date'])
            if applied>AS_OF: reasons.append('future_application_date')
            if row.get('hired_date') and date.fromisoformat(row['hired_date'])<applied: reasons.append('hire_before_application')
        except (ValueError,TypeError): reasons.append('invalid_date')
        if reasons:
            issues.append(dict(raw_row=n,application_id=aid,reason=';'.join(reasons))); continue
        seen.add(aid); accepted.append(row)
    valid_events=[e for e in events if e['application_id'] in seen]
    return accepted,valid_events,issues

def load_database(apps,events,vacancies,sources):
    db=ROOT/'data/processed/recruitment.sqlite'
    if db.exists(): db.unlink() # Only this generated database is rebuilt.
    con=sqlite3.connect(db); con.row_factory=sqlite3.Row
    con.executescript((ROOT/'sql/schema.sql').read_text())
    for table,rows in [('vacancies',vacancies),('sources',sources),('applications',apps),('stages',events)]:
        keys=list(rows[0]); placeholders=','.join('?' for _ in keys)
        values=[tuple(None if r[k]=='' else r[k] for k in keys) for r in rows]
        con.executemany(f"INSERT INTO {table} ({','.join(keys)}) VALUES ({placeholders})",values)
    con.commit(); return con

def analyse(con):
    sql=(ROOT/'sql/analysis.sql').read_text(); outputs={}
    for name,query in re.findall(r'-- name: (\w+)\n(.*?)(?=-- name: |\Z)',sql,re.S):
        rows=[dict(x) for x in con.execute(query)]
        outputs[name]=rows; write_csv(ROOT/f'outputs/{name}.csv',rows)
    return outputs

def wilson(h,n):
    z=1.96; p=h/n; den=1+z*z/n
    centre=(p+z*z/(2*n))/den
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return round(100*(centre-half),2),round(100*(centre+half),2)

def make_findings(outputs,issues,event_count):
    k=outputs['executive_kpis'][0]; slow=max(outputs['stage_bottlenecks'],key=lambda r:r['avg_completed_days'])
    scenario=outputs['scenario_hired_interview'][0]
    text=f'''# Findings and decision brief

All results below describe seeded synthetic data, not an employer's performance.
Snapshot: {AS_OF}. Seed: {SEED}. Grain: one application per vacancy; stage events are a separate fact table.

## Executive findings

- {k['applications']:,} accepted applications across 80 vacancies; {event_count:,} stage events.
- {k['hires']} hires, a snapshot application-to-hire rate of {k['hire_rate_pct']}%.
- Mean application-to-hire time among hired applicants: {k['avg_days_to_hire']} calendar days.
- {k['active_applications']} applications remain active; these are not counted as completed durations.
- {slow['stage']} is the slowest completed stage, averaging {slow['avg_completed_days']} days.
- {len(issues)} raw rows quarantined; all 34 planted defect rows identified. Existing valid originals are retained when duplicate copies are rejected.
- Sourcing cost per hire: GBP {k['sourcing_cost_per_hire_gbp']}; this excludes salaries, agency success fees and overheads.

## Scenario, not a forecast

Remove up to three days from each hired applicant's completed Interview stage, never below zero.
Hold hires, other stages and all selection outcomes constant. Average application-to-hire time changes from
{scenario['baseline_avg_days']} to {scenario['scenario_avg_days']} days, a modelled reduction of
{scenario['avg_days_removed']} days. This is arithmetic sensitivity analysis, not evidence that an intervention will cause that improvement.

## Source uncertainty

Hire rates use applications as denominator and include active cases. The following 95% Wilson intervals reflect binomial sampling uncertainty only;
they do not address synthetic design bias, different roles, or immature cohorts.

| Source | Applications | Hires | Hire rate | 95% interval |
|---|---:|---:|---:|---:|
'''
    for s in outputs['source_performance']:
        lo,hi=wilson(s['hires'],s['applications'])
        text+=f"| {s['source_name']} | {s['applications']} | {s['hires']} | {s['hire_rate_pct']}% | {lo}% to {hi}% |\n"
    text+='''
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
'''
    (ROOT/'docs/findings.md').write_text(text,encoding='utf-8')

def run():
    for folder in ['data/raw','data/processed','outputs','docs','dashboard','notebooks']: (ROOT/folder).mkdir(parents=True,exist_ok=True)
    raw,events,vacancies,sources=generate(); apps,events,issues=clean(raw,events,vacancies,sources)
    for filename,rows in [('applications',apps),('stages',events),('vacancies',vacancies),('sources',sources),('quality_issues',issues)]:
        write_csv(ROOT/f'data/processed/{filename}.csv',rows)
    con=load_database(apps,events,vacancies,sources); outputs=analyse(con)
    make_findings(outputs,issues,len(events))
    manifest={'snapshot':str(AS_OF),'seed':SEED,'raw_rows':len(raw),'accepted_rows':len(apps),'rejected_rows':len(issues),'stage_events':len(events),'kpis':outputs['executive_kpis'][0]}
    (ROOT/'outputs/run_manifest.json').write_text(json.dumps(manifest,indent=2))
    payload={'manifest':manifest,'applications':apps,'stages':events,'vacancies':vacancies,'sources':sources,'quality':issues,'results':outputs}
    (ROOT/'dashboard/data.js').write_text('window.PORTFOLIO_DATA = '+json.dumps(payload)+';',encoding='utf-8')
    con.close(); print(json.dumps(manifest,indent=2)); return manifest

if __name__=='__main__': run()
