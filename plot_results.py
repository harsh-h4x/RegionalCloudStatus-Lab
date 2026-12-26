import csv,json,collections
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
m=json.load(open('results.json'))
style={'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#24353d','axes.titleweight':'bold','figure.facecolor':'white','axes.facecolor':'white'}
plt.rcParams.update(style)
P=Path('figures');P.mkdir(exist_ok=True)
navy='#16465b';blue='#267e92';red='#bc5a45';green='#527b66';gray='#687981'
def save(fig,name):
 fig.savefig(P/(name+'.png'),dpi=200,bbox_inches='tight');fig.savefig(P/(name+'.pdf'),bbox_inches='tight');plt.close(fig)
# archive coverage
rows=list(csv.DictReader(open('snapshot_inventory.csv')))
years=sorted({r['commit_utc'][:4] for r in rows}); n=collections.Counter(r['commit_utc'][:4] for r in rows)
fig,ax=plt.subplots(figsize=(8,3.8));bars=ax.bar(years,[n[y] for y in years],color=navy);ax.bar_label(bars,fontsize=9,padding=3);ax.set_ylabel('Valid change snapshots');ax.set_title('Archive coverage differs sharply by year');ax.margins(y=.15);fig.tight_layout();save(fig,'archive-coverage')
# terminal comparison
s=m['sensitivity'];names=['Non-global','All IDs','Region-shaped IDs','Through end','First active'];keys=['non-global','all-ids','region-format','through-end','first-active']
fig,(ax,bx)=plt.subplots(1,2,figsize=(9.2,4.2));v=[s[k]['differ']/s[k]['n'] for k in keys];b=ax.barh(names,v,color=[navy]+[blue]*4);ax.invert_yaxis();ax.xaxis.set_major_formatter(mtick.PercentFormatter(1));ax.set_xlim(0,.21);ax.set_title('Update sets that differ')
for bar,k in zip(b,keys):ax.text(bar.get_width()+.003,bar.get_y()+bar.get_height()/2,f"{s[k]['differ']}/{s[k]['n']}",va='center',fontsize=9)
b1=bx.barh(names,[-s[k]['omitted'] for k in keys],color=red,label='Omitted');b2=bx.barh(names,[s[k]['added'] for k in keys],color=green,label='Added');bx.invert_yaxis();bx.set_yticklabels([]);bx.axvline(0,color='gray',lw=.8);bx.set_title('Directional location pairs');bx.set_xlabel('Count (omitted left, added right)');bx.legend(loc='lower right');fig.tight_layout();save(fig,'sensitivity')
# annual denominators
yr=m['year'];ys=list(yr);fig,ax=plt.subplots(figsize=(8,4.1));r=[yr[y]['differ']/yr[y]['n'] for y in ys];b=ax.bar(ys,r,color=blue);ax.yaxis.set_major_formatter(mtick.PercentFormatter(1));ax.set_ylim(0,.45);ax.set_ylabel('Fraction of active updates');ax.set_title('Cohort rates by incident-start year (descriptive)')
for bar,y in zip(b,ys):ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+.014,f"{yr[y]['differ']}/{yr[y]['n']}\n{yr[y]['incidents']} incidents",ha='center',fontsize=8)
fig.tight_layout();save(fig,'annual-disagreement')
# matched temporal measures
t=m['temporal']['24'];ks=['first_vs_retained','first_vs_final','retained_vs_final'];names=['First observed → retained','First observed → final inventory','Retained → final inventory'];fig,ax=plt.subplots(figsize=(8,4));v=[t[k]['differ']/t['n'] for k in ks];b=ax.barh(names,v,color=[red,navy,blue]);ax.invert_yaxis();ax.xaxis.set_major_formatter(mtick.PercentFormatter(1));ax.set_xlim(0,.15);ax.set_xlabel('Different sets among 766 matched updates');ax.set_title('Distinct temporal comparisons answer distinct questions')
for bar,k in zip(b,ks):ax.text(bar.get_width()+.003,bar.get_y()+bar.get_height()/2,f"{t[k]['differ']}/{t['n']}",va='center')
fig.tight_layout();save(fig,'temporal')
# onset: direction and abs magnitude
o=list(csv.DictReader(open('onset_revision_results.csv')));v=[float(x['begin_shift_s'])/60 for x in o if float(x['first_record_creation_lag_s'])<=86400];nz=np.sort(np.abs([x for x in v if x!=0]));fig,(ax,bx)=plt.subplots(1,2,figsize=(8.5,3.8));labels=['Earlier','Same','Later'];n=[sum(x<0 for x in v),sum(x==0 for x in v),sum(x>0 for x in v)];bars=ax.bar(labels,n,color=[navy,gray,red]);ax.bar_label(bars,padding=3);ax.set_ylim(0,max(n)*1.15);ax.set_ylabel('Incidents');ax.set_title('Final start versus first observed')
bx.step(nz,np.arange(1,len(nz)+1)/len(nz),where='post',color=blue);bx.set_xscale('log');bx.yaxis.set_major_formatter(mtick.PercentFormatter(1));bx.axvline(5030/60,linestyle='--',color=red,label='Median 83.8 min');bx.set_xlabel('Absolute nonzero shift (minutes, log)');bx.set_ylabel('Cumulative fraction');bx.set_title('Magnitude among 139 changes');bx.legend(fontsize=8);fig.tight_layout();save(fig,'onset-shifts')
