"""Synthetic Kenya vegetable market panel. Execute from any working directory."""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT = ROOT/'data', ROOT/'outputs'
GROUPS = {'Household':50, 'Vendor':20, 'Intermediary':2}
METRICS = {
    'Household':['veg_days','purchases','spend_kes'],
    'Vendor':['sales_kes','sources','loss_pct'],
    'Intermediary':['volume_kg','outlets','delay_hours']}
UNITS = ['days/week','trips/week','KES/week','KES/week','suppliers/month',
         '% of stock/week','kg/week','outlets/week','hours/delivery']
KEY = ['cohort','wave']
SEED = 2027

def generate(seed=SEED):
    rng = np.random.default_rng(seed)
    rows = []
    for market in range(1,31):
        urban = market <= 15
        area = 'Urban' if urban else 'Peri-urban'
        context = rng.normal(0,.32)
        shocks = rng.normal(0,.18,3)
        for cohort, size in GROUPS.items():
            for slot in range(size):
                root = f'{cohort[0]}{market:02d}-{slot+1:02d}'
                role = ('Facilitator' if slot==0 else 'Wholesaler') if size==2 else cohort
                ability = rng.normal() + context + .22*urban
                # Follow the original each round, even after a missed interview.
                for wave in range(3):
                    risk = .04 + .035*wave + .12*(ability<0) + .02*(not urban)
                    replace = wave>0 and rng.random()<risk
                    person = root+f'-R{wave}' if replace else root
                    ability_now = rng.normal()+context+.22*urban if replace else ability
                    z = ability_now + shocks[wave] + rng.normal(0,.4)
                    def pos(x):
                        return max(0,round(x))
                    if cohort=='Household':
                        vals = [min(7,pos(3.6+.75*z+.2*wave+rng.normal(0,.7))),
                                pos(3+.6*z+.13*wave+rng.normal(0,.6)),
                                pos(540+95*z+22*wave+rng.normal(0,50))]
                    elif cohort=='Vendor':
                        vals = [pos(14800+3000*z+540*wave+rng.normal(0,1300)),
                                pos(5+.7*z+.15*wave+rng.normal()),
                                min(100,pos(13-1.6*z-.5*wave+rng.normal(0,2)))]
                    else:
                        vals = [pos(1100+180*z+40*wave+rng.normal(0,110)),
                                pos(14+2*z+.6*wave+rng.normal(0,2)),
                                pos(12-z-.5*wave+rng.normal(0,2))]
                    rows.append(dict(cohort=cohort,role=role,market=market,area=area,
                        wave=wave,slot_id=root,person_id=person,replacement=int(replace),
                        replaces=root if replace else '',design_w=1.2 if urban else .8,
                        **dict(zip(METRICS[cohort],vals))))
    return pd.DataFrame(rows).sort_values(KEY+['slot_id']).reset_index(drop=True)

def check(ok, message):
    if not ok:
        raise ValueError(message)

def validate(d):
    check(len(d)==6480 and set(d.wave)=={0,1,2},'wave completeness')
    check(not d.duplicated(['person_id','wave']).any(),'duplicate interview')
    check(not d.duplicated(['slot_id','wave']).any(),'duplicate slot')
    check(set(d.cohort)==set(GROUPS) and set(d.market)==set(range(1,31)),'frame')
    check(d.replacement.isin([0,1]).all(),'invalid status')
    b=d[d.wave==0].set_index('slot_id')
    check(len(b)==2160 and b.replacement.sum()==0,'invalid baseline')
    for col in ['cohort','role','market','area','design_w']:
        check(d.slot_id.map(b[col]).eq(d[col]).all(),'slot mismatch: '+col)
    check(d.area.eq(np.where(d.market<=15,'Urban','Peri-urban')).all(),'area')
    check(d.design_w.eq(np.where(d.market<=15,1.2,.8)).all(),'weight')
    r=d.replacement.eq(1)
    check(d.loc[~r,'person_id'].equals(d.loc[~r,'slot_id']),'original ID')
    check(d.loc[~r,'replaces'].fillna('').eq('').all(),'invalid link')
    check(d.loc[r,'replaces'].eq(d.loc[r,'slot_id']).all(),'broken replacement')
    check(d.loc[r,'person_id'].is_unique and not d.loc[r,'person_id'].isin(b.index).any(),'replacement ID reused')
    for c,n in GROUPS.items():
        x=d[d.cohort==c]
        counts=x.groupby(['market','wave']).size()
        check(len(counts)==90 and counts.eq(n).all(),'market quota')
        check(x[METRICS[c]].ge(0).all().all(),'missing or negative outcome')
        other=[m for k in GROUPS if k!=c for m in METRICS[k]]
        check(x[other].isna().all().all(),'wrong cohort metric')
    check(d.veg_days.dropna().le(7).all() and d.loss_pct.dropna().le(100).all(),'range')
    check(d[d.cohort=='Intermediary'].groupby(['role','wave']).size().eq(30).all(),'roles')

def build_panel(d):
    validate(d)
    b=d[d.wave==0].set_index('slot_id')
    p=d.copy()
    p['retained']=1-p.replacement
    p['returned']=((p.wave==2)&p.retained.eq(1)&p.slot_id.isin(
        p.loc[(p.wave==1)&p.replacement.eq(1),'slot_id'])).astype(int)
    p['low_base']=0
    for c,metrics in METRICS.items():
        for m in metrics:
            p['base_'+m]=p.slot_id.map(b[m])
        idx=p.cohort==c
        v=p.loc[idx,'base_'+metrics[0]]
        p.loc[idx,'low_base']=(v<v.median()).astype(int)
    # Baseline attributes belong to slots. Never difference replacement outcomes.
    rates=p.groupby(KEY+['area','low_base']).retained.transform('mean')
    check(rates.gt(0).all(),'empty response cell')
    p['ipw']=p.design_w/rates*p.retained
    return p

def mean(x,w):
    return np.average(x,weights=w)

def bootstrap(x,delta,draws):
    # Whole markets, resampled within each area. Same multiplicity at both waves.
    agg=pd.DataFrame({'id':x.market,'wy':x.design_w*delta,'w':x.design_w}).groupby(
        'id').sum().reindex(range(1,31),fill_value=0)
    total=draws@agg.to_numpy()
    check((total[:,1]>0).all(),'no respondents in replicate')
    return np.quantile(total[:,0]/total[:,1],[.025,.975])

def analyse(p):
    rng=np.random.default_rng(912)
    draws=np.hstack([rng.multinomial(15,[1/15]*15,2000) for _ in range(2)])
    rows=[]; diagnostics=[]
    for (c,t),g in p.groupby(KEY):
        x=g[g.retained==1]; lost=g[g.retained==0]
        for m in METRICS[c]:
            base='base_'+m
            delta=x[m]-x[base]
            change=mean(delta,x.design_w)
            adj=mean(delta,x.ipw)
            lo,hi=bootstrap(x,delta,draws)
            rows.append(dict(cohort=c,wave=t,metric=m,interviews=len(g),
                retained=len(x),replacements=len(lost),returned=g.returned.sum(),
                retention=len(x)/len(g),all_mean=mean(g[m],g.design_w),
                paired_base=mean(x[base],x.design_w),paired_now=mean(x[m],x.design_w),
                change=change,ci_low=lo,ci_high=hi,adjusted=adj,
                sensitivity=adj-change))
            if t:
                gap=mean(x[base],x.design_w)-mean(lost[base],lost.design_w) if len(lost) else np.nan
                diagnostics.append(dict(cohort=c,wave=t,metric=m,baseline_gap=gap,
                    standardized_gap=gap/g[base].std(),max_ipw=x.ipw.max(),
                    effective_n=x.ipw.sum()**2/(x.ipw**2).sum()))
    return pd.DataFrame(rows),pd.DataFrame(diagnostics)

def main():
    d=generate()
    p=build_panel(d)
    matrix,diag=analyse(p)
    d.to_csv(DATA/'interviews.csv',index=False)
    p.to_csv(DATA/'panel.csv',index=False)
    p.to_stata(DATA/'panel.dta',write_index=False,version=118,time_stamp=pd.Timestamp('2026-12-17').to_pydatetime())
    matrix.to_csv(OUT/'indicators.csv',index=False,float_format='%.10f')
    diag.to_csv(OUT/'attrition.csv',index=False,float_format='%.10f')
    p.groupby(KEY+['area','low_base']).retained.agg(['size','sum','mean']).to_csv(OUT/'response_cells.csv')
    matrix.drop_duplicates(KEY).iloc[:,:8].drop(columns='metric').to_csv(OUT/'retention.csv',index=False)
    print(matrix.groupby(KEY).head(1).round(3).to_string(index=False))

if __name__=='__main__':
    main()
