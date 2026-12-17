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

# Canvas and labels are shared by all three pages. No new DAX is needed.
forest,ink,muted='#103F33','#16392F','#425E56'
green,blue,ochre='#147354','#136579','#A45417'
paper,white,edge='#F2F5EF','#FFFFFF','#D6E2D8'
pages=[f'panel{n:015d}' for n in range(3)]
nav=['Households','Vendors','Intermediaries']
headers=['Household consumption','Vendor performance','Market intermediaries']
titles=[
    ['Vegetable consumption · days per week','Vegetable purchases · trips per week','Vegetable spending · KES per week'],
    ['Sales revenue · KES per week','Distinct suppliers per month','Stock lost per week · %'],
    ['Volume handled · kg per week','Outlets served per week','Delivery delay · hours per delivery']]
primary=['Consumption · days/week','Sales · KES/week','Volume · kg/week']
units=['days/week','KES/week','kg/week']
baseline=['1,500 households','600 vendors','60 intermediaries']
def literal(v):
    if isinstance(v,bool): s=str(v).lower()
    elif isinstance(v,(int,float)): s=str(v)+'D'
    else: s="'"+v.replace("'","''")+"'"
    return {'expr':{'Literal':{'Value':s}}}
def style(**props):
    return {'properties':{k:({'solid':{'color':literal(v)}} if isinstance(v,str) and v.startswith('#') else literal(v))
                          for k,v in props.items()}}
def fmt(**props):
    return [style(**props)]
def vid(i): return page+f'{i:02d}'
def put(i,kind,box,objects,alt,bg=white,title='',fields=None,filter2=False,
        border=True,link=None,cc=ink,center=False):
    x,y,w,h=box
    co=dict(background=fmt(show=True,color=bg,transparency=0),
            border=fmt(show=border,color=edge,radius=10,width=1),
            general=fmt(altText=alt),visualHeader=fmt(show=False),
            padding=fmt(left=10,right=10,top=6,bottom=5))
    if title:
        co['title']=fmt(show=True,text=title,fontColor=cc,fontFamily='Segoe UI Semibold',
                     fontSize=13 if center else 15,bold=True,alignment='center' if center else 'left',titleWrap=False)
    else:
        co['title']=fmt(show=False)
    if link:
        co['visualLink']=fmt(show=True,type='PageNavigation',navigationSection=link)
        co['padding']=fmt(left=0,right=0,top=0,bottom=0)
    vis=dict(visualType=kind,objects=objects,visualContainerObjects=co)
    if fields:
        q=dict(queryState=fields)
        if kind!='card':
            q['sortDefinition']={'sort':[dict(field=proj('Round','Column')['field'],direction='Ascending')]}
        vis['query']=q
    v=dict(name=vid(i),position=dict(x=x,y=y,z=i,width=w,height=h,tabOrder=i),visual=vis)
    if filter2:
        condition={'In':{'Expressions':[{'Column':{'Expression':{'SourceRef':{'Source':'i'}},'Property':'wave'}}],
                         'Values':[[{'Literal':{'Value':'2L'}}]]}}
        v['filterConfig']={'filters':[dict(name=vid(i)+'wave',field=proj('wave','Column')['field'],
            type='Categorical',isLockedInViewMode=True,isHiddenInViewMode=True,
            filter={'Version':2,'From':[{'Name':'i','Entity':'Indicators','Type':0}],'Where':[{'Condition':condition}]})]}
    save(rd/'pages'/page/'visuals'/vid(i)/'visual.json',v,prefix+'visualContainer/2.1.0')

def textbox(i,box,lines,bg=paper):
    paragraphs=[dict(textRuns=[dict(value=t,textStyle=dict(fontFamily='Segoe UI',fontSize=str(s)+'pt',
                color=c,fontWeight='bold' if bold else 'normal'))]) for t,s,c,bold in lines]
    put(i,'textbox',box,dict(general=[{'properties':{'paragraphs':paragraphs}}]),
        ' '.join(t[0] for t in lines),bg=bg,border=False)

def button(k):
    active=k==j
    face=forest if active else '#E1EBDF'
    color=white if active else forest
    # Desktop reads the visibility switches outside state-specific selectors.
    def states(visible,**props):
        return [style(show=visible,**props),
                dict(**style(**props),selector={'id':'default'})] if props else fmt(show=visible)
    obj=dict(shape=fmt(tileShape='rectangleRounded',rectangleRoundedCurve=12),
             text=states(True,text=nav[k],fontColor=color,fontSize=13,bold=True,
                         horizontalAlignment='center',fontFamily='Segoe UI'),
             fill=states(True,fillColor=face,transparency=0),icon=states(False),
             outline=states(False))
    for state in ['hover','selected']:
        obj['fill'].append(dict(**style(fillColor=green,transparency=0),selector={'id':state}))
        obj['text'].append(dict(**style(text=nav[k],fontColor=white,fontSize=13,bold=True),selector={'id':state}))
    put(10+k,'actionButton',(780+k*188,21,176,51),obj,'Open '+nav[k],bg=face,border=False,link=pages[k])

def chart(i,title,m):
    bar=i==0
    color=[green,forest,blue,ochre][i]
    obj=dict(categoryAxis=fmt(show=True,showAxisTitle=False,labelColor=muted,fontSize=11),
             valueAxis=fmt(show=True,showAxisTitle=False,labelColor=muted,fontSize=10,gridlineShow=True,
                 gridlineColor='#DFE9E3',gridlineStyle='solid',**({'start':0,'end':1} if bar else {})),
             dataPoint=fmt(defaultColor=color),
             labels=fmt(show=True,color=white if bar else ink,fontSize=12,bold=True,labelDisplayUnits=1,
                  labelPrecision=1 if bar else 2,labelPosition='InsideEnd' if bar else 'Auto'),
             legend=fmt(show=False))
    if not bar:
        obj['lineStyles']=fmt(strokeWidth=4,showMarker=True,markerSize=9,markerColor=color,strokeColor=color)
    q=dict(Category=dict(projections=[proj('Round','Column')]),Y=dict(projections=[proj(m)]))
    put(i,'clusteredColumnChart' if bar else 'lineChart',
        (24+i%2*664,248+i//2*212,648,198),obj,title+' across three rounds',title=title,fields=q)

for j,(group,items) in enumerate(groups.items()):
    page=pages[j]
    interactions=[dict(source=vid(i),target=vid(k),type='NoFilter') for i in range(5) for k in range(5,9)]
    save(rd/'pages'/page/'page.json',dict(name=page,displayName=nav[j],width=1360,height=920,
        objects=dict(background=fmt(color=paper,transparency=0)),visualInteractions=interactions,
        displayOption='FitToPage'),prefix+'page/2.0.0')
    key=items[0][0]
    series=[measure(group+' retention','retention',key,'0.0%')]
    series.extend(measure(label,'all_mean',metric) for metric,label in items)
    specs=[('Original','retained'),('Substitutes','replacements'),('Rejoined','returned'),
           ('Change','change'),('Lower','ci_low'),('Upper','ci_high'),('Adjusted','adjusted')]
    stats=[measure(group+' '+n,c,key,'#,0' if i<3 else '#,0.00') for i,(n,c) in enumerate(specs)]
    textbox(9,(24,4,741,79),[('KENYA   /   VEGETABLE MARKETS     •     SYNTHETIC PANEL',11,green,True),
                              (headers[j],23,ink,True)])
    for k in range(3): button(k)
    cards=[('Originals retained',stats[0],0),('Retention rate',series[0],1),
           (primary[j],series[1],2),('Paired change · '+units[j],stats[3],2)]
    for k,(label,m,precision) in enumerate(cards):
        bg=[forest,'#DBEDDE',white,'#F8EACE'][k]
        fg=[white,forest,blue,'#82420E'][k]
        obj=dict(labels=fmt(fontSize=29,fontFamily='Segoe UI Semibold',color=fg,labelDisplayUnits=1,
                             labelPrecision=precision,bold=True),categoryLabels=fmt(show=False))
        put(5+k,'card',(24+332*k,91,316,108),obj,'Follow-up 2. '+label,bg=bg,title=label,
            fields={'Values':dict(projections=[proj(m)])},filter2=True,border=False,cc=fg,center=True)
    textbox(13,(24,205,1312,38),[('Cards show follow-up 2.     Baseline sample: '+baseline[j]+
        '     /     Trend charts include replacements. Paired changes use original respondents only.',12,muted,False)])
    for i,label in enumerate(['Original respondents retained']+titles[j]):
        chart(i,label,series[i])
    obj=dict(columnHeaders=fmt(fontSize=12,bold=True,fontColor=white,backColor=forest,wordWrap=False,
                            autoSizeColumnWidth=False),
             values=fmt(fontSize=12,fontColorPrimary=ink,fontColorSecondary=ink,
                        backColorPrimary=white,backColorSecondary='#EBF3EB',wordWrap=False),
             grid=fmt(gridHorizontal=True,gridHorizontalColor=edge,gridVertical=False,rowPadding=4),
             total=fmt(totals=False))
    columns=[proj('Round','Column')]+[proj(n) for n in stats]
    obj['columnWidth']=[]
    for col,label,w in zip(columns,['Round','Originals','Replacements','Rejoined','Change','95% CI low','95% CI high','Adjusted'],
                           [165,131,179,138,149,154,153,151]):
        col['displayName']=label
        col['nativeQueryRef']=label
        obj['columnWidth'].append(dict(**style(value=w),selector={'metadata':col['queryRef']}))
    title='Change from baseline   /   '+titles[j][0]
    put(4,'tableEx',(24,672,1312,192),obj,title,title=title,fields=dict(Values=dict(projections=columns)))
    textbox(14,(24,871,1312,43),[('CI = confidence interval. Adjusted estimates account for response rates. Rejoined respondents are included in originals.',12,muted,False)])
save(rd/'pages'/'pages.json',dict(pageOrder=pages,activePageName=pages[0]),prefix+'pagesMetadata/1.0.0')
save(model/'model.bim',dict(name='Vegetables',compatibilityLevel=1600,
    model=dict(culture='en-US',defaultPowerBIDataSourceVersion='powerBI_V3',sourceQueryCulture='en-US',tables=[table])))
print('Built three pages with 45 visual containers and',len(measures),'DAX measures')
