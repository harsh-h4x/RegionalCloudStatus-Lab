"""Descriptive regional benchmark analysis and temporal validation.
Reads factual metadata emitted by ingest_archive.py. No source narrative corpus.
"""
import json,csv,collections,datetime as dt,re,statistics as stat,random,math
from pathlib import Path
D=json.loads(Path('archive_factual_index.json').read_text()); I=json.loads(Path('ingest_summary.json').read_text())
ACTIVE={'SERVICE_DISRUPTION','SERVICE_OUTAGE'}
def timestamp(s):return dt.datetime.fromisoformat(s)
def secs(a,b):return (timestamp(a)-timestamp(b)).total_seconds()
def counts(rows,keep=lambda x:x!='global'):
 n=dif=shared=om=add=0
 for a,f in rows:
  a={x for x in a if keep(x)};f={x for x in f if keep(x)}
  n+=1;dif+=int(a!=f);shared+=len(a&f);om+=len(a-f);add+=len(f-a)
 return dict(n=n,differ=dif,shared=shared,omitted=om,added=add)
def ratio(a,b):return a/b if b else None
def region(x):return bool(re.fullmatch(r'[a-z]+-[a-z]+[0-9]+',x))
def quantiles(vals):
 if not vals:return None
 v=sorted(vals);return dict(min=v[0],p25=v[math.floor((len(v)-1)*.25)],median=stat.median(v),p75=v[math.floor((len(v)-1)*.75)],max=v[-1])
flow=collections.Counter();groups=[]; R=[];T=[];ids=collections.Counter();align=collections.Counter();storage=collections.Counter();open_status=collections.Counter()
for iid,d in sorted(D.items()):
 flow['all_stable_ids']+=1
 st=d['last_state']; U=[d['updates'][k]['last'] for k in d['last_update_keys']]
 if not st['end']:flow['latest_open']+=1;continue
 flow['latest_closed']+=1
 if not st['begin']:flow['missing_begin']+=1;continue
 if d['duplicate_update_timestamps'] or d['missing_created']:flow['ambiguous_updated_key']+=1;continue
 if st['final'] is None:flow['missing_final_location_array']+=1;continue
 flow['closed_structured_final']+=1
 active=[u for u in U if u['status'] in ACTIVE]
 if not active:flow['no_active_updates']+=1;continue
 flow['closed_with_active']+=1
 if any(u['locations'] is None or not u['locations'] for u in active):flow['active_missing_or_empty']+=1;continue
 flow['eligible_incidents']+=1
 final=set(st['final']); union=set().union(*(set(u['locations']) for u in U if u['locations'] is not None))
 yr=st['begin'][:4]
 for u in active:
  a=set(u['locations'])
  q=d['updates'][u['created']]
  rec=dict(incident=iid,begin=st['begin'],year=yr,severity=st['severity'],created=u['created'],last_status=u['status'],active=a,final=final,after_end=u['created']>st['end'],first_active=u==active[0],last_commit=d['last_commit'],first_seen=q['first_observed'])
  R.append(rec)
  ids.update(a|final)
  earliest=q['first_structured']; open_status['eligible_terminal_updates']+=1
  if earliest is None or not q['first_structured_open']:open_status['not_first_structured_in_open_incident']+=1;continue
  open_status['first_structured_in_open_incident']+=1
  if earliest['status'] not in ACTIVE or not earliest['locations']:open_status['first_structured_not_populated_active']+=1;continue
  lag=secs(q['first_structured_observed'],u['created'])
  if lag<0:open_status['negative_lag']+=1;continue
  T.append(dict(**rec,first_scope=set(earliest['locations']),lag_s=lag,first_commit=q['first_structured_commit'],first_observed=q['first_structured_observed'],text_changed=earliest['text_sha']!=u['text_sha'],modified_changed=earliest['modified']!=u['modified']))
 for a,b in zip(U,U[1:]):
  align['adjacent']+=1;align['same']+=int(a['modified']==b['created'])
 align['positive']+=sum(bool(u['modified'] and u['modified']>u['created']) for u in U)
 metric=counts([(set(u['locations']),final) for u in active])
 groups.append(dict(iid=iid,year=yr,begin=st['begin'],end=st['end'],scope_count=len(final-{'global'}),updates=len(U),active=len(active),different=metric['differ'],omitted=metric['omitted'],added=metric['added'],shared=metric['shared'],inventory_only=len(union-final-{'global'}),final_only=len(final-union-{'global'}),first_observed=d['first_observed'],last_observed=d['last_observed'],first_commit=d['first_commit'],last_commit=d['last_commit']))
 storage['matched_updates_not_retained']+=len(set(d['updates'])-set(d['last_update_keys']))
def aggregate(rows,keep=lambda x:x!='global'):return counts([(r['active'],r['final']) for r in rows],keep)
M={'archive':I,'flow':dict(flow),'alignment':dict(align),'archive_update_matching':dict(storage),'location_ids':dict(ids)}
M['sensitivity']={
 'non-global':aggregate(R),
 'all-ids':aggregate(R,lambda x:True),
 'region-format':aggregate(R,region),
 'through-end':aggregate([r for r in R if not r['after_end']]),
 'first-active':aggregate([r for r in R if r['first_active']]),
}
M['cohort']={'incidents':len(groups),'incident_any_disagree':sum(bool(g['different']) for g in groups),'incident_with_omissions':sum(g['omitted']>0 for g in groups),'incident_with_additions':sum(g['added']>0 for g in groups),'both':sum(g['omitted']>0 and g['added']>0 for g in groups),'incident_union_update_only':sum(g['inventory_only'] for g in groups),'incident_union_final_only':sum(g['final_only'] for g in groups),'first_begin':min(g['begin'] for g in groups),'last_begin':max(g['begin'] for g in groups),'per_incident_active':quantiles([g['active'] for g in groups])}
M['year']={y:dict(**aggregate([r for r in R if r['year']==y]),incidents=sum(g['year']==y for g in groups),incidents_disagree=sum(g['year']==y and g['different']>0 for g in groups)) for y in sorted({g['year'] for g in groups})}
M['after_end']={'n':sum(r['after_end'] for r in R),'disagree':aggregate([r for r in R if r['after_end']])}
# Incident-cluster resampling describes sensitivity to observed incident mix, not population inference.
rng=random.Random(20261226); reps=[]
for _ in range(10000):
 sample=rng.choices(groups,k=len(groups))
 reps.append(sum(g['different'] for g in sample)/sum(g['active'] for g in sample))
s=sorted(reps);M['cluster_resampling']={'seed':20261226,'replicates':10000,'p2_5':s[249],'p97_5':s[9749],'median':stat.median(s)}
def temporal(rows):
 a_to_u=counts([(r['first_scope'],r['active']) for r in rows])
 a_to_f=counts([(r['first_scope'],r['final']) for r in rows])
 retained_to_f=aggregate(rows)
 return {'n':len(rows),'incidents':len({r['incident'] for r in rows}),'first_vs_retained':a_to_u,'first_vs_final':a_to_f,'retained_vs_final':retained_to_f,'lag_seconds':quantiles([r['lag_s'] for r in rows]),'text_hash_changed':sum(r['text_changed'] for r in rows),'modified_changed':sum(r['modified_changed'] for r in rows),'region_only_scope_changed':counts([(r['first_scope'],r['active']) for r in rows],region)['differ'],'any_scope_changed_including_global':counts([(r['first_scope'],r['active']) for r in rows],lambda x:True)['differ']}
M['temporal_flow']=dict(open_status)
M['temporal']={str(h):temporal([r for r in T if r['lag_s']<=h*3600]) for h in [1,6,24,168]}
M['temporal']['all_nonnegative']=temporal(T)
M['temporal_24h_changes']=[dict(incident=r['incident'],created=r['created'],first_observed=r['first_observed'],first=sorted(r['first_scope']),last=sorted(r['active']),first_commit=r['first_commit'],last_commit=r['last_commit']) for r in T if r['lag_s']<=86400 and r['first_scope']!=r['active']]
for name,rows in [('incident_results.csv',groups),('terminal_update_results.csv',R),('temporal_update_results.csv',T)]:
 with open(name,'w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
  for row in rows:w.writerow({k:' '.join(sorted(v)) if isinstance(v,set) else v for k,v in row.items()})
Path('results.json').write_text(json.dumps(M,indent=2))
print(json.dumps({k:v for k,v in M.items() if k not in ('location_ids','temporal_24h_changes')},indent=2))
