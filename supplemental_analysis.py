import json,csv,datetime as dt,collections,statistics as st,random
from pathlib import Path
D=json.load(open('archive_factual_index.json')); M=json.load(open('results.json'))
groups=list(csv.DictReader(open('incident_results.csv')))
terminal=list(csv.DictReader(open('terminal_update_results.csv')))
temporal=list(csv.DictReader(open('temporal_update_results.csv')))
def t(x):return dt.datetime.fromisoformat(x)
def seconds(a,b):return (t(a)-t(b)).total_seconds()
def q(vals):
 v=sorted(vals)
 return dict(n=len(v),min=v[0] if v else None,median=st.median(v) if v else None,max=v[-1] if v else None)
onsets=[]; counts=collections.Counter()
for g in groups:
 d=D[g['iid']]; first=d['first_state'];last=d['last_state']
 if first['end'] is not None:counts['initial_closed']+=1;continue
 if not first['begin'] or not last['begin']:counts['missing']+=1;continue
 delay=seconds(d['first_observed'],first['created']) if first['created'] else None
 if delay is None:counts['no_created']+=1;continue
 if delay<0:counts['negative_observation_lag']+=1;continue
 shift=seconds(last['begin'],first['begin'])
 onsets.append(dict(incident=g['iid'],year=g['year'],first_begin=first['begin'],last_begin=last['begin'],first_observed=d['first_observed'],first_commit=d['first_commit'],last_commit=d['last_commit'],first_record_creation_lag_s=delay,begin_shift_s=shift))
summary={}
for hours in [1,6,24,168]:
 rows=[r for r in onsets if r['first_record_creation_lag_s']<=hours*3600]
 shifts=[r['begin_shift_s'] for r in rows]
 summary[str(hours)]=dict(n=len(rows),changed=sum(x!=0 for x in shifts),earlier=sum(x<0 for x in shifts),later=sum(x>0 for x in shifts),nonzero_shift_seconds=q([x for x in shifts if x!=0]),abs_shift_seconds=q([abs(x) for x in shifts if x!=0]))
with open('onset_revision_results.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(onsets[0]));w.writeheader();w.writerows(onsets)
M['onset_revisions']={'excluded':dict(counts),'by_hours':summary,'all_nonnegative':dict(n=len(onsets),changed=sum(r['begin_shift_s']!=0 for r in onsets))}
M['incident_macro_disagreement']=st.mean(int(g['different'])/int(g['active']) for g in groups)
M['top_incident_concentration']=sorted([{'id':g['iid'],'different':int(g['different']),'active':int(g['active']),'year':g['year'],'omitted':int(g['omitted']),'added':int(g['added'])} for g in groups if int(g['different'])],key=lambda x:-x['different'])[:10]
for field in ['severity']:
 strata={}
 for val in sorted(set(r[field] for r in terminal)):
  rows=[r for r in terminal if r[field]==val]
  A=[(set(r['active'].split())-{'global'},set(r['final'].split())-{'global'}) for r in rows]
  strata[val]=dict(incidents=len({r['incident'] for r in rows}),n=len(rows),different=sum(a!=b for a,b in A),omitted=sum(len(a-b) for a,b in A),added=sum(len(b-a) for a,b in A))
 M[field]=strata
# Coverage of actual observation ages: archive commits are proxies, not exact arrival times.
M['archive_observation_gap_hours']=q([seconds(b['commit_utc'],a['commit_utc'])/3600 for a,b in zip(list(csv.DictReader(open('snapshot_inventory.csv'))),list(csv.DictReader(open('snapshot_inventory.csv')))[1:])])
json.dump(M,open('results.json','w'),indent=2)
print(json.dumps({k:M[k] for k in ['onset_revisions','incident_macro_disagreement','top_incident_concentration','severity','archive_observation_gap_hours']},indent=2))
