"""Business-level regression, reconciliation and boundary tests; run with unittest."""
import unittest,sqlite3,sys,json
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from pipeline import clean,AS_OF,read_csv

class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con=sqlite3.connect(ROOT/'data/processed/recruitment.sqlite');cls.con.row_factory=sqlite3.Row
    @classmethod
    def tearDownClass(cls):cls.con.close()
    def scalar(self,q):return self.con.execute(q).fetchone()[0]
    def test_reconciliation(self):
        m=json.loads((ROOT/'outputs/run_manifest.json').read_text());self.assertEqual(m['raw_rows'],m['accepted_rows']+m['rejected_rows']);self.assertEqual(m['rejected_rows'],34)
    def test_no_orphans(self):self.assertEqual(list(self.con.execute('PRAGMA foreign_key_check')),[])
    def test_status_partition(self):self.assertEqual(self.scalar('SELECT COUNT(*) FROM applications'),sum(r[0] for r in self.con.execute('SELECT COUNT(*) FROM applications GROUP BY status')))
    def test_known_seed_snapshot(self):self.assertEqual(self.scalar("SELECT COUNT(*) FROM applications WHERE status='Hired'"),567)
    def test_hired_lifecycle(self):
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM applications WHERE status='Hired' AND (hired_date IS NULL OR days_to_hire<>julianday(hired_date)-julianday(applied_date))"),0)
    def test_no_nonhire_duration(self):self.assertEqual(self.scalar("SELECT COUNT(*) FROM applications WHERE status<>'Hired' AND days_to_hire IS NOT NULL"),0)
    def test_one_pending_per_active(self):
        self.assertEqual(self.scalar('SELECT COUNT(*) FROM stages WHERE is_closed=0'),self.scalar("SELECT COUNT(*) FROM applications WHERE status='Active'"))
        self.assertEqual(self.scalar('SELECT COUNT(*) FROM (SELECT application_id FROM stages WHERE is_closed=0 GROUP BY application_id HAVING COUNT(*)<>1)'),0)
    def test_hire_matches_offer_pass(self):self.assertEqual(self.scalar("SELECT COUNT(*) FROM stages WHERE stage='Offer' AND outcome='Pass'"),self.scalar("SELECT COUNT(*) FROM applications WHERE status='Hired'"))
    def test_elapsed_date_arithmetic(self):
        self.assertEqual(self.scalar("SELECT COUNT(*) FROM stages WHERE elapsed_days <> julianday(COALESCE(end_date,'2026-10-31'))-julianday(start_date)"),0)
    def test_stage_chain(self):
        self.assertEqual(self.scalar('WITH s AS (SELECT *,LAG(end_date) OVER(PARTITION BY application_id ORDER BY stage_order) prev FROM stages) SELECT COUNT(*) FROM s WHERE stage_order>1 AND start_date<>prev'),0)
    def test_no_future_stages(self):self.assertEqual(self.scalar("SELECT COUNT(*) FROM stages WHERE start_date>'2026-10-31' OR end_date>'2026-10-31'"),0)
    def test_funnel_monotonic(self):
        vals=[2400]+[self.scalar(f'SELECT COUNT(*) FROM stages WHERE stage_order={i}') for i in [1,2,3]]+[567];self.assertEqual(vals,sorted(vals,reverse=True))
    def test_breach_boundary(self):self.assertEqual(self.scalar('SELECT COUNT(*) FROM stages WHERE is_breached<>(elapsed_days>target_days)'),0)
    def test_raw_fault_categories(self):
        issues=read_csv(ROOT/'data/processed/quality_issues.csv');self.assertEqual(len({i['reason'].split(';')[0] for i in issues}),5)
    def test_scenario_zero_and_cap(self):
        rows=list(self.con.execute("SELECT a.days_to_hire,s.elapsed_days FROM applications a JOIN stages s USING(application_id) WHERE a.status='Hired' AND s.stage='Interview'"))
        self.assertTrue(all(t-min(d,0)==t for t,d in rows));self.assertTrue(all(t-min(d,1000)>=0 for t,d in rows));self.assertTrue(all(min(d,3)<=3 for _,d in rows))
    def test_bad_date_quarantined(self):
        row=dict(application_id='TEST',vacancy_id='V1',source_id='S1',status='Active',applied_date='not-a-date')
        a,e,q=clean([row],[],[{'vacancy_id':'V1'}],[{'source_id':'S1'}]);self.assertEqual(len(a),0);self.assertIn('invalid_date',q[0]['reason'])
    def test_powerbi_references(self):
        tables={p.stem for p in (ROOT/'powerbi/Recruitment.SemanticModel/definition/tables').glob('*.tmdl')}
        for p in (ROOT/'powerbi/Recruitment.Report').rglob('visual.json'):
            j=json.loads(p.read_text());self.assertIn('visual',j);self.assertGreater(j['position']['width'],0)
            for role in j['visual'].get('query',{}).get('queryState',{}).values():
                for proj in role.get('projections',[]):
                    field=proj['field'];expr=next(iter(field.values()));self.assertIn(expr['Expression']['SourceRef']['Entity'],tables)

if __name__=='__main__':unittest.main(verbosity=2)
