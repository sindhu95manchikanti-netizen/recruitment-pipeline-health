"""Generate source-controlled PBIP/PBIR/TMDL assets. Desktop verification remains separate."""
import csv,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
PBI=ROOT/'powerbi';MODEL=PBI/'Recruitment.SemanticModel';REPORT=PBI/'Recruitment.Report'
BASE='https://developer.microsoft.com/json-schemas/fabric/'
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,indent=2),encoding='utf-8')
def text(path,value):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(value,encoding='utf-8')
def csv_columns(name):
    with (ROOT/f'data/processed/{name}.csv').open() as f:return next(csv.reader(f))

def build():
    scenario=ROOT/'data/processed/scenario.csv'
    scenario.write_text('days_removed\n'+'\n'.join(str(i) for i in range(11))+'\n')
    tables={'Vacancies':'vacancies','Sources':'sources','Applications':'applications','Stages':'stages','Quality':'quality_issues','Scenario':'scenario'}
    integers={'days_to_hire','sourcing_cost_gbp','stage_order','elapsed_days','target_days','is_closed','is_breached','raw_row','days_removed'}
    dates={'opened_date','applied_date','hired_date','start_date','end_date'}
    measures={
      'Applications':'COUNTROWS(Applications)',
      'Hires':'CALCULATE(COUNTROWS(Applications), Applications[status] = "Hired")',
      'Hire Rate':'DIVIDE([Hires], [Applications])',
      'Active Applications':'CALCULATE(COUNTROWS(Applications), Applications[status] = "Active")',
      'Mean Days to Hire':'AVERAGE(Applications[days_to_hire])',
      'Median Days to Hire':'MEDIAN(Applications[days_to_hire])',
      'Sourcing Cost per Hire':'DIVIDE(SUM(Applications[sourcing_cost_gbp]), [Hires])',
      'Stage Entrants':'COUNTROWS(Stages)',
      'Completed Stages':'CALCULATE(COUNTROWS(Stages), Stages[is_closed] = 1)',
      'Mean Completed Stage Days':'CALCULATE(AVERAGE(Stages[elapsed_days]), Stages[is_closed] = 1)',
      'Closed Stage Breach Rate':'DIVIDE(CALCULATE(COUNTROWS(Stages), Stages[is_closed] = 1, Stages[is_breached] = 1), [Completed Stages])',
      'Pending Overdue':'CALCULATE(COUNTROWS(Stages), Stages[is_closed] = 0, Stages[is_breached] = 1)',
      'Quarantined Rows':'COUNTROWS(Quality)',
      'Selected Days Removed':'SELECTEDVALUE(Scenario[days_removed], 3)',
      'Scenario Mean Days to Hire':'''VAR DaysRemoved = [Selected Days Removed]
RETURN AVERAGEX(
    FILTER(Applications, Applications[status] = "Hired"),
    VAR InterviewDays = CALCULATE(MAX(Stages[elapsed_days]), REMOVEFILTERS(Stages[stage]), Stages[stage] = "Interview", Stages[is_closed] = 1)
    RETURN Applications[days_to_hire] - MIN(DaysRemoved, COALESCE(InterviewDays, 0))
)''',
      'Modelled Days Removed':'[Mean Days to Hire] - [Scenario Mean Days to Hire]'
    }
    save(PBI/'Recruitment.pbip',{'$schema':BASE+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Recruitment.Report'}}],'settings':{'enableAutoRecovery':True}})
    save(MODEL/'definition.pbism',{'$schema':BASE+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'4.0','settings':{}})
    text(MODEL/'definition/database.tmdl','database\n\tcompatibilityLevel: 1601\n')
    model='model Model\n\tculture: en-GB\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tsourceQueryCulture: en-GB\n'
    for t in tables:model+=f'\nref table {t}\n'
    model+='\nref expression RootFolder\n'
    text(MODEL/'definition/model.tmdl',model)
    text(MODEL/'definition/expressions.tmdl','expression RootFolder = "C:\\portfolio\\recruitment-pipeline-health\\data\\processed" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n')
    for table,filename in tables.items():
        cols=csv_columns(filename);s=f'table {table}\n'
        for col in cols:
            kind='dateTime' if col in dates else ('int64' if col in integers else 'string')
            s+=f'\n\tcolumn {col}\n\t\tdataType: {kind}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {col}\n'
            if col in dates:s+='\t\tformatString: dd mmm yyyy\n'
        if table=='Stages':s+='\n\tannotation PBI_ResultType = Table\n'
        if table=='Applications':
            for name,dax in measures.items():
                s+=f"\n\tmeasure '{name}' =\n"+'\n'.join('\t\t'+line for line in dax.splitlines())+'\n'
                fmt='0.0%' if name in ('Hire Rate','Closed Stage Breach Rate') else ('0.00' if any(x in name for x in ['Days','Cost']) else '#,0')
                s+=f'\t\tformatString: {fmt}\n'
        types=', '.join('{"'+c+'", '+('type date' if c in dates else 'Int64.Type' if c in integers else 'type text')+'}' for c in cols)
        s+=f'''\n\tpartition {table} = m
\t\tmode: import
\t\tsource =
\t\t\tlet
\t\t\t    Source = Csv.Document(File.Contents(RootFolder & "/{filename}.csv"), [Delimiter=",", Columns={len(cols)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
\t\t\t    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, Table.ColumnNames(Headers)),
\t\t\t    Types = Table.TransformColumnTypes(Nulls, {{{types}}}, "en-GB")
\t\t\tin
\t\t\t    Types
'''
        text(MODEL/f'definition/tables/{table}.tmdl',s)
    rels=''
    for n,f,t in [('apps_vacancies','Applications.vacancy_id','Vacancies.vacancy_id'),('apps_sources','Applications.source_id','Sources.source_id'),('stages_apps','Stages.application_id','Applications.application_id')]:
        rels+=f'relationship {n}\n\tfromColumn: {f}\n\ttoColumn: {t}\n\tcrossFilteringBehavior: oneDirection\n\n'
    text(MODEL/'definition/relationships.tmdl',rels)
    save(REPORT/'definition.pbir',{'$schema':BASE+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Recruitment.SemanticModel'}}})
    save(REPORT/'definition/version.json',{'$schema':BASE+'item/report/definition/versionMetadata/1.0.0/schema.json','version':'4.0.0'})
    save(REPORT/'definition/report.json',{'$schema':BASE+'item/report/definition/report/1.0.0/schema.json','themeCollection':{'baseTheme':{'name':'CY24SU06','reportVersionAtImport':'5.55','type':'SharedResources'}},'layoutOptimization':'None','annotations':[{'name':'portfolioStatus','value':'Synthetic data. Desktop refresh and visual validation pending.'}]})
    pages=[('Overview','01 Overview'),('Bottlenecks','02 Bottlenecks'),('Scenario','03 Interview Scenario'),('Quality','04 Data Quality')]
    save(REPORT/'definition/pages/pages.json',{'$schema':BASE+'item/report/definition/pagesMetadata/1.0.0/schema.json','pageOrder':[p[0] for p in pages],'activePageName':'Overview'})
    for page,title in pages:
        save(REPORT/f'definition/pages/{page}/page.json',{'$schema':BASE+'item/report/definition/page/1.0.0/schema.json','name':page,'displayName':title,'displayOption':'FitToPage','height':720,'width':1280})
    def field(table,col,measure=False):return {('Measure' if measure else 'Column'):{'Expression':{'SourceRef':{'Entity':table}},'Property':col}}
    def visual(page,name,kind,x,y,w,h,roles,title):
        state={}
        for role,items in roles.items():
            state[role]={'projections':[{'field':field(t,c,m),'queryRef':t+'.'+c,'nativeQueryRef':c} for t,c,m in items]}
        lit=lambda v:{'expr':{'Literal':{'Value':v}}}
        obj={'$schema':BASE+'item/report/definition/visualContainer/1.0.0/schema.json','name':name,'position':{'x':x,'y':y,'z':0,'width':w,'height':h,'tabOrder':0},'visual':{'visualType':kind,'query':{'queryState':state},'visualContainerObjects':{'title':[{'properties':{'show':lit('true'),'text':lit("'"+title.replace("'","''")+"'")}}]}}}
        save(REPORT/f'definition/pages/{page}/visuals/{name}/visual.json',obj)
    M=lambda n:('Applications',n,True)
    C=lambda t,n:(t,n,False)
    for i,n in enumerate(['Applications','Hires','Hire Rate','Mean Days to Hire']):visual('Overview','kpi'+str(i),'card',20+i*260,20,250,120,{'Values':[M(n)]},n)
    visual('Overview','dept_filter','slicer',1070,20,190,120,{'Values':[C('Vacancies','department')]},'Department')
    visual('Overview','source_rates','clusteredBarChart',20,160,600,250,{'Category':[C('Sources','source_name')],'Y':[M('Hire Rate')]},'Snapshot hire rate by source')
    visual('Overview','monthly','lineChart',640,160,620,250,{'Category':[C('Applications','application_month')],'Y':[M('Applications')]},'Applications by cohort month')
    visual('Overview','dept_table','tableEx',20,430,800,260,{'Values':[C('Vacancies','department'),M('Applications'),M('Hires'),M('Mean Days to Hire')]},'Department results')
    visual('Overview','status','donutChart',840,430,420,260,{'Category':[C('Applications','status')],'Y':[M('Applications')]},'Application status')
    visual('Bottlenecks','stage_days','clusteredBarChart',20,20,800,310,{'Category':[C('Stages','stage')],'Y':[M('Mean Completed Stage Days')]},'Mean closed stage days; pending excluded')
    visual('Bottlenecks','overdue','card',850,20,400,140,{'Values':[M('Pending Overdue')]},'Pending stages over target')
    visual('Bottlenecks','stage_quality','tableEx',20,360,1230,320,{'Values':[C('Stages','stage'),M('Stage Entrants'),M('Completed Stages'),M('Mean Completed Stage Days'),M('Closed Stage Breach Rate'),M('Pending Overdue')]},'Stage duration and SLA detail')
    visual('Bottlenecks','dept_filter2','slicer',850,180,400,150,{'Values':[C('Vacancies','department')]},'Department')
    visual('Scenario','days_filter','slicer',20,20,300,220,{'Values':[C('Scenario','days_removed')]},'Select ONE value; no selection defaults to 3 days')
    for i,n in enumerate(['Mean Days to Hire','Scenario Mean Days to Hire','Modelled Days Removed']):visual('Scenario','scenario'+str(i),'card',340+i*300,20,280,180,{'Values':[M(n)]},n)
    visual('Scenario','scenario_table','tableEx',20,280,1230,360,{'Values':[C('Vacancies','department'),M('Hires'),M('Mean Days to Hire'),M('Scenario Mean Days to Hire'),M('Modelled Days Removed')]},'Hypothetical interview reduction; outcomes held constant')
    visual('Quality','quality_count','card',20,20,350,160,{'Values':[M('Quarantined Rows')]},'Raw rows quarantined; full dataset')
    visual('Quality','quality_table','tableEx',20,220,1230,440,{'Values':[C('Quality','raw_row'),C('Quality','application_id'),C('Quality','reason')]},'Exception queue: rejected raw copies and invalid records')
    text(PBI/'measures.dax','\n\n'.join(f'-- {name}\n{name} = {dax}' for name,dax in measures.items()))
    print(f'Generated {len(list(REPORT.rglob("visual.json")))} visuals, {len(tables)} tables, {len(measures)} measures.')
if __name__=='__main__':build()
