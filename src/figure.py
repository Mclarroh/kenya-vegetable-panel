"""Generate the README dashboard directly from the indicator matrix."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

root=Path(__file__).resolve().parents[1]
df=pd.read_csv(root/'outputs/indicators.csv')
navy='#142F3C'; muted='#466272'; teal='#00766E'; amber='#CC642E'
fig=plt.figure(figsize=(14,8),facecolor='#F1F5F3')
def text(x,y,s,sz=12,c=navy,w='normal',**kw):
    fig.text(x,y,s,fontsize=sz,color=c,weight=w,va='center',**kw)
def block(x,y,w,h):
    fig.add_artist(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.006,rounding_size=.013',
                   fc='white',ec='#DBE5E1',lw=.8,zorder=-2))
text(.043,.944,'KENYA    /    VEGETABLE MARKETS                                     SYNTHETIC DATA    •    3 ROUNDS    /    30 MARKETS',12,teal,'bold')
text(.04,.865,'Who returned, and what changed?',29,navy,'bold')
text(.043,.80,'Each round filled 2,160 interview slots. Only original respondents contribute to the paired changes below.',14,muted)
for i,(label,m,unit,prec) in enumerate([('Households','veg_days','vegetable days per week',2),
    ('Vendors','sales_kes','KES in weekly sales',0),('Intermediaries','volume_kg','kg handled per week',1)]):
    x=.04+.314*i
    block(x,.205,.292,.524)
    sub=df.loc[df.metric==m].sort_values('wave')
    r=sub.iloc[-1]
    text(x+.016,.684,label,16,navy,'bold')
    text(x+.016,.632,f'{int(r.retained):,} of {int(r.interviews):,} original respondents',11,muted)
    ax=fig.add_axes([x+.019,.433,.252,.165])
    for j,val in enumerate(sub.retention):
        ax.barh(2-j,1,color='#E1EBE8',height=.5)
        ax.barh(2-j,val,color=teal,height=.5)
        ax.text(.025,2-j,['Baseline','Follow-up 1','Follow-up 2'][j],va='center',color='white',size=10)
        ax.text(1.25,2-j,f'{val:.1%}',va='center',ha='right',color=navy,weight='bold',size=11)
    ax.set_xlim(0,1.26);ax.axis('off')
    text(x+.016,.38,'FINAL PAIRED CHANGE',10,muted,'bold')
    text(x+.016,.328,f'{r.change:+,.{prec}f}',23,teal,'bold')
    text(x+.016,.28,unit,12,navy)
    text(x+.016,.236,f'95% CI    {r.ci_low:+,.{prec}f} to {r.ci_high:+,.{prec}f}',11,muted)
text(.044,.142,'Reading the estimates',12,amber,'bold')
text(.044,.095,'Changes compare the same respondents at baseline and follow-up 2. Intervals resample markets within each stratum.',12,navy)
text(.044,.052,'All outcomes are simulated. These descriptive differences cannot establish programme impact.',11,muted)
fig.savefig(root/'outputs/overview.png',dpi=145)
