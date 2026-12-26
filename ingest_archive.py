"""Process a pinned, local checkout of the public outages/gcp-outages repository.
No network requests or execution of source repository code. Output only factual metadata,
sets of location IDs, counts and SHA-256 of text; never redistribute source narratives.
"""
import csv,json,subprocess,hashlib,datetime as dt,collections,sys
from pathlib import Path
repo=Path(sys.argv[1] if len(sys.argv)>1 else 'archive')
PIN='1cccb9f1f68d888414b23cf62974c91a5ae16a37'
path='gcp_outages.json'
rev=subprocess.check_output(['git','-C',str(repo),'log','--reverse','--format=%H,%cI',PIN,'--',path],text=True).strip().splitlines()
def utc(x):
 if not x:return None
 return dt.datetime.fromisoformat(x.replace('Z','+00:00')).astimezone(dt.timezone.utc).isoformat()
def loc(obj,k):
 if k not in obj or obj[k] is None:return None
 v=obj[k]
 if not isinstance(v,list):raise ValueError(f'{k} not list')
 ids=[]
 for x in v:
  if not isinstance(x,dict) or not isinstance(x.get('id'),str):return None
  ids.append(x['id'])
 return sorted(set(ids))
def update(u):
 return dict(created=utc(u.get('created') or u.get('when')),modified=utc(u.get('modified')),when=utc(u.get('when')),status=u.get('status'),locations=loc(u,'affected_locations'),text_sha=hashlib.sha256(str(u.get('text','')).encode()).hexdigest())
def incdata(i):
 return dict(id=i.get('id'),number=str(i.get('number')) if i.get('number') is not None else None,begin=utc(i.get('begin')),end=utc(i.get('end')),created=utc(i.get('created')),modified=utc(i.get('modified')),severity=i.get('severity'),final=loc(i,'previously_affected_locations'),current=loc(i,'currently_affected_locations'),updates=[update(u) for u in i.get('updates',[])])
data={}; snap=[]; legacy=set(); bad=[]; duplicate=0; old_commits=0; duplicates_time=0; prevtime=None
p=subprocess.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
for ix,row in enumerate(rev):
 sha,stamp=row.split(',');stamp=utc(stamp)
 if prevtime and stamp<prevtime:old_commits+=1
 prevtime=stamp
 p.stdin.write((sha+':'+path+'\n').encode());p.stdin.flush()
 hdr=p.stdout.readline().decode().strip().split()
 if len(hdr)!=3 or hdr[1]!='blob': bad.append([sha,stamp,'blob unavailable']);continue
 blob,_,size=hdr;b=p.stdout.read(int(size));assert p.stdout.read(1)==b'\n'
 try:
  arr=json.loads(b)
  if not isinstance(arr,list):raise ValueError('not array')
 except Exception as e:bad.append([sha,stamp,str(e)]);continue
 loc_count=0
 ids=set()
 for raw in arr:
  if not raw.get('id'):
   if raw.get('number') is not None:legacy.add(str(raw['number']))
   continue
  i=incdata(raw);key=i['id']
  if key in ids: duplicate+=1;continue
  ids.add(key)
  if i['final'] is not None and any(u['locations'] is not None for u in i['updates']):loc_count+=1
  st={k:v for k,v in i.items() if k!='updates'}
  d=data.setdefault(key,dict(first_observed=stamp,first_commit=sha,first_state=st,last_observed=stamp,last_commit=sha,last_state=st,states=1,updates={},observation_count=0,duplicate_update_timestamps=0,missing_created=0))
  d['observation_count']+=1
  if st!=d['last_state']:d['states']+=1
  d['last_observed']=stamp;d['last_commit']=sha;d['last_state']=st
  # Preserve the actual last observed update set and first observation of each distinct timestamp.
  seen=set()
  for u in i['updates']:
   k=u['created']
   if k is None:d['missing_created']+=1;continue
   if k in seen:d['duplicate_update_timestamps']+=1;continue
   seen.add(k)
   q=d['updates'].setdefault(k,dict(first_observed=stamp,first_commit=sha,first_open=i['end'] is None,first=u,last_observed=stamp,last_commit=sha,last=u,changes=0,scope_changes=0,first_structured=None,first_structured_observed=None,first_structured_commit=None,first_structured_open=None))
   if q['last']!=u:q['changes']+=1
   if q['last']['locations']!=u['locations']:q['scope_changes']+=1
   if q['first_structured'] is None and u['locations'] is not None:
    q['first_structured']=u;q['first_structured_observed']=stamp;q['first_structured_commit']=sha;q['first_structured_open']=i['end'] is None
   q['last_observed']=stamp;q['last_commit']=sha;q['last']=u
  d['last_update_keys']=sorted(seen)
 snap.append([sha,stamp,blob,int(size),len(arr),len(ids),loc_count])
 if ix%250==0:print(ix,len(data),len(legacy),flush=True)
p.stdin.close();assert p.wait()==0
with open('snapshot_inventory.csv','w') as f:
 w=csv.writer(f);w.writerow(['commit','commit_utc','blob_sha','bytes','records','stable_ids','structured_records']);w.writerows(snap)
json.dump(data,open('archive_factual_index.json','w'),separators=(',',':'))
json.dump(dict(pin=PIN,snapshots_attempted=len(rev),valid_snapshots=len(snap),bad_snapshots=bad,stable_ids=len(data),legacy_numbers=len(legacy),duplicate_incident_ids=duplicate,nonmonotone_commit_time=old_commits),open('ingest_summary.json','w'),indent=2)
print('DONE',len(snap),len(data),len(legacy),len(bad),duplicate,old_commits)
