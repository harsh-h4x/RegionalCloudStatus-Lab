# Independently calculate terminal and matched update counts from selected raw git blobs.
import csv,json,subprocess,collections,datetime as dt,functools
from pathlib import Path
G=list(csv.DictReader(open('incident_results.csv'))); T=list(csv.DictReader(open('temporal_update_results.csv')))
def iso(x):return dt.datetime.fromisoformat(x.replace('Z','+00:00')).astimezone(dt.timezone.utc)
@functools.lru_cache(maxsize=12)
def snapshot(sha):
 return {r['id']:r for r in json.loads(subprocess.check_output(['git','-C','archive','show',sha+':gcp_outages.json'])) if r.get('id')}
def loc(obj,key):return set(x['id'] for x in obj[key])-{'global'}
c=collections.Counter();U={}
for g in sorted(G,key=lambda x:x['last_commit']):
 r=snapshot(g['last_commit'])[g['iid']]
 a=sorted([u for u in r['updates'] if u.get('status') in ('SERVICE_OUTAGE','SERVICE_DISRUPTION')],key=lambda u:iso(u['created']))
 f=loc(r,'previously_affected_locations')
 assert len(a)==int(g['active'])
 for u in a:
  s=loc(u,'affected_locations')
  c.update(n=1,different=int(s!=f),shared=len(s&f),omitted=len(s-f),added=len(f-s))
  U[(g['iid'],iso(u['created']))]=s
assert list(c.values())==[811,100,7732,67,1036],c
print('Terminal direct raw blobs:',dict(c))
cc=collections.Counter()
for x in sorted(T,key=lambda x:x['first_commit']):
 if float(x['lag_s'])>86400:continue
 r=snapshot(x['first_commit'])[x['incident']]
 assert not r.get('end')
 u=next(u for u in r['updates'] if iso(u['created'])==iso(x['created']))
 a=loc(u,'affected_locations');b=U[(x['incident'],iso(x['created']))]
 assert a==set(x['first_scope'].split())-{'global'} and b==set(x['active'].split())-{'global'}
 cc.update(n=1,different=int(a!=b),shared=len(a&b),omitted=len(a-b),added=len(b-a))
assert list(cc.values())==[766,13,7427,97,21],cc
print('Matched first-open raw blobs:',dict(cc))
onsets=list(csv.DictReader(open('onset_revision_results.csv')))
n=changed=0
for x in sorted(onsets,key=lambda x:x['first_commit']):
 if float(x['first_record_creation_lag_s'])>86400:continue
 r=snapshot(x['first_commit'])[x['incident']]
 f=snapshot(x['last_commit'])[x['incident']]
 assert not r.get('end') and f.get('end')
 assert iso(r['begin'])==iso(x['first_begin']) and iso(f['begin'])==iso(x['last_begin'])
 n+=1;changed+=int(iso(r['begin'])!=iso(f['begin']))
assert (n,changed)==(186,139),(n,changed)
print('Onset direct raw blobs:',n,changed)
