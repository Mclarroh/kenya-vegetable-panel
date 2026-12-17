"""Build portable Power BI project from the 27-row indicator matrix."""
from pathlib import Path
import json,base64,csv

root=Path(__file__).resolve().parents[1]
folder=root/'powerbi'
report=folder/'Vegetables.Report'
model=folder/'Vegetables.SemanticModel'
fabric='https://developer.microsoft.com/json-schemas/fabric/'
prefix='item/report/definition/'
def save(path,obj,schema=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if schema:
        obj={'$schema':fabric+schema+'/schema.json',**obj}
    path.write_text(json.dumps(obj,indent=2)+'\n',encoding='utf8')

save(folder/'Vegetables.pbip',dict(version='1.0',artifacts=[dict(report=dict(path=report.name))],
     settings=dict(enableAutoRecovery=True)),'pbip/pbipProperties/1.0.0')
save(report/'definition.pbir',dict(version='4.0',datasetReference=dict(byPath=dict(path='../'+model.name))),
     'item/report/definitionProperties/2.0.0')
save(model/'definition.pbism',dict(version='1.0',settings={}), 'item/semanticModel/definitionProperties/1.0.0')
rd=report/'definition'
save(rd/'version.json',dict(version='2.0.0'),prefix+'versionMetadata/1.0.0')
save(rd/'report.json',dict(themeCollection={}),prefix+'report/2.1.0')
source=root/'outputs/indicators.csv'
cols=list(csv.reader(source.read_text().splitlines()))[0]
blob=base64.b64encode(source.read_bytes()).decode()
types={k:'string' if k in ['cohort','metric'] else 'int64' if k in
       ['wave','interviews','retained','replacements','returned'] else 'double' for k in cols}
mtypes={'int64':'Int64.Type','string':'type text','double':'type number'}
pairs=', '.join('{"'+k+'", '+mtypes[t]+'}' for k,t in types.items())
query=['let',f'    Source = Csv.Document(Binary.FromText("{blob}", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001]),',
       '    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
       '    Typed = Table.TransformColumnTypes(Headers, {'+pairs+'}, "en-US"),',
       '    Round = Table.AddColumn(Typed, "Round", each if [wave]=0 then "0  Baseline" else "Follow-up " & Text.From([wave]), type text)',
       'in','    Round']
types['Round']='string'
measures=[]
table=dict(name='Indicators',columns=[dict(name=c,dataType=t,sourceColumn=c,summarizeBy='none') for c,t in types.items()],
           measures=measures,partitions=[dict(name='Indicators',mode='import',source=dict(type='m',expression=query))])
groups={'Household':[('veg_days','Vegetable days per week'),('purchases','Purchase trips per week'),('spend_kes','Weekly spending (KES)')],
        'Vendor':[('sales_kes','Weekly sales (KES)'),('sources','Monthly suppliers'),('loss_pct','Stock lost (%)')],
        'Intermediary':[('volume_kg','Weekly volume (kg)'),('outlets','Outlets per week'),('delay_hours','Delay per delivery (hours)')]}
def measure(name,col,metric,fmt='#,0.00'):
    expression=f'CALCULATE(SELECTEDVALUE(Indicators[{col}]), Indicators[metric] = "{metric}")'
    measures.append(dict(name=name,expression=expression,formatString=fmt))
    return name

def proj(name,kind='Measure'):
    field={kind:dict(Expression=dict(SourceRef=dict(Entity='Indicators')),Property=name)}
    return dict(field=field,queryRef='Indicators.'+name,nativeQueryRef=name)

def plot(page,i,title,names,kind):
    name=f'{page}{i:02d}'
    fields={'Category':dict(projections=[proj('Round','Column')]),
            'Y':dict(projections=[proj(k) for k in names])}
    if kind=='tableEx':
        fields={'Values':dict(projections=[proj('Round','Column')]+[proj(k) for k in names])}
    def literal(v):
        return dict(expr=dict(Literal=dict(Value=v)))
    title_props=dict(show=literal('true'),text=literal("'"+title+"'"),fontSize=literal('13D'))
    pos=dict(x=24+(i%2)*624 if i<4 else 24,y=18+(i//2)*262,z=i,
             width=608 if i<4 else 1232,height=246 if i<4 else 160,tabOrder=i)
    vis=dict(visualType=kind,query=dict(queryState=fields),
             visualContainerObjects=dict(title=[dict(properties=title_props)]))
    save(rd/'pages'/page/'visuals'/name/'visual.json',dict(name=name,position=pos,visual=vis),
         prefix+'visualContainer/2.1.0')

pages=[]
for j,(group,items) in enumerate(groups.items()):
    page=f'panel{j:015d}'
    pages.append(page)
    save(rd/'pages'/page/'page.json',dict(name=page,displayName=group+' | Synthetic',width=1280,
        height=720,displayOption='FitToPage'),prefix+'page/2.0.0')
    key=items[0][0]
    plot(page,0,group+' retention | Synthetic panel',
         [measure(group+' retention','retention',key,'0.0%')],'clusteredColumnChart')
    for i,(metric,label) in enumerate(items,1):
        plot(page,i,label+' | All interviews',
             [measure(label,'all_mean',metric)],'lineChart')
    specs=[('Original','retained'),('Substitutes','replacements'),('Rejoined','returned'),
           ('Change','change'),('Lower','ci_low'),('Upper','ci_high'),('Adjusted','adjusted')]
    plot(page,4,'Paired change since baseline and 95% CI | '+items[0][1],
         [measure(group+' '+n,c,key,'#,0' if i<3 else '#,0.00') for i,(n,c) in enumerate(specs)],'tableEx')
save(rd/'pages'/'pages.json',dict(pageOrder=pages,activePageName=pages[0]),prefix+'pagesMetadata/1.0.0')
save(model/'model.bim',dict(name='Vegetables',compatibilityLevel=1600,
    model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',sourceQueryCulture='en-US',tables=[table])))
print('Built 3 pages, 15 visuals and',len(measures),'DAX measures')
