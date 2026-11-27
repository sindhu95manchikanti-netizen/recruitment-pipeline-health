"""Offline structural checks, NOT a Microsoft schema validator or DAX engine."""
import json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def main():
    files=list((ROOT/'powerbi').rglob('*.json'))+list((ROOT/'powerbi').rglob('*.pbip'))+list((ROOT/'powerbi').rglob('*.pbir'))+list((ROOT/'powerbi').rglob('*.pbism'))
    for p in files:json.loads(p.read_text())
    for p in (ROOT/'powerbi/Recruitment.Report/definition/pages').glob('*/page.json'):
        j=json.loads(p.read_text());assert j['name']==p.parent.name
        for v in (p.parent/'visuals').glob('*/visual.json'):
            x=json.loads(v.read_text());pos=x['position'];assert pos['x']+pos['width']<=j['width'];assert pos['y']+pos['height']<=j['height']
    for name in ['README.md','docs/findings.md','docs/business_requirements.md','docs/data_dictionary.md','dashboard/index.html','outputs/run_manifest.json']:
        assert (ROOT/name).is_file(),name
    assert len(list((ROOT/'outputs').glob('*.csv')))==12
    print(f'PASS: {len(files)} Power BI JSON/project files parsed; visual bounds and required deliverables checked.')
    print('NOT VALIDATED: Microsoft JSON schemas, TMDL engine, M refresh, DAX evaluation, or Power BI Desktop rendering.')
if __name__=='__main__':main()
