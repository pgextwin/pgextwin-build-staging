#!/usr/bin/env python3
"""Create or consume an exact same-PG original tar-free Private Actions ZIP lock."""
import argparse,base64,datetime as dt,hashlib,importlib.util,io,json,os,re,sys,urllib.error,urllib.request,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE'
SCHEMA='pgextwin.f07-timeseries-dependency-lock/v1'
REPO='pgextwin/pgextwin-build-staging'; ID=1504524330
REF='refs/heads/rehearsal/f07-timeseries-v2'; PG=(15,16,17,18)
NAMES=('pg_cron','pg_partman')
MAX=8*1024*1024+262144
WF='.github/workflows/fleet-rehearsal.yml'
def digest(b):return hashlib.sha256(b).hexdigest()
def need(flag,msg):
 if not flag:raise ValueError(msg)
s=importlib.util.spec_from_file_location('archive_basics',HERE/'pgfr-cron-input.py'); A=importlib.util.module_from_spec(s);s.loader.exec_module(A)
def read(p):return A.read(p.read_bytes())
def canon(o):return (json.dumps(o,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
def filemap(m,pg,n):
 x=m['providers'][n]
 a={p:h for p,h in x['zipPayloadSHA256'].items() if p.startswith('share/extension/')}
 need(len(a)==(9 if n=='pg_cron' else 103),'wrong exact runtime file set')
 return a
def check_run(x,p):
 need(x['id']==p['run'] and x['run_attempt']==1 and x['event']=='workflow_dispatch' and x['head_sha']==p['head'] and
  x['head_branch']==p['branch'] and x['path']==WF and x['status']=='completed' and x['conclusion']=='success' and
  x['head_repository']['id']==x['repository']['id']==ID and x['repository']['full_name']==REPO and x['repository']['private'] is True and
  x['actor']['login']==x['triggering_actor']['login']=='ShutenOishi','wrong exact dependency Run')
def asset_name(p,pg):return f"{p['prefix']}-{p['name']}-pg{pg}-a1"
def product_name(p,pg):return f"{p['name']}-{p['upstream']['ref']}-pg{pg}-windows-x64.zip"
def check_api(x,p,pg,now):
 ar=x['workflow_run']
 need(x['name']==asset_name(p,pg) and x['expired'] is False and A.utc(x['expires_at'])>now and ar['id']==p['run'] and
      ar['repository_id']==ar['head_repository_id']==ID and ar['head_sha']==p['head'] and ar['head_branch']==p['branch'] and
      A.integer(x['id'],1,10**15) and A.integer(x['size_in_bytes'],1,MAX) and re.fullmatch(r'sha256:[a-f0-9]{64}',x['digest']),
      'dependency asset ID, PG, origin, name, digest or expiry differs')
def scan(raw,p,pg,meta):
 name=product_name(p,pg)
 sb=name[:-4]+'.spdx.json'
 need(len(raw)==meta['size_in_bytes'] and 'sha256:'+digest(raw)==meta['digest'],'outer Actions digest/size disagrees with fixed API')
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  A.zip_index(z,{name,sb,'SHA256SUMS.txt'},MAX)
  payload=z.read(name);spdx=z.read(sb); h=digest(payload); hsp=digest(spdx)
  need(A.read(spdx)['spdxVersion']=='SPDX-2.3' and sorted(z.read('SHA256SUMS.txt').decode('ascii').splitlines())==
       sorted([f'{h}  {name}',f'{hsp}  {sb}']),'dependency ZIP/SPDX checksum set mismatch')
 dll=p['nativeEntries'][0]
 with zipfile.ZipFile(io.BytesIO(payload)) as z:
  want=set(p['zipPayloadSHA256'])|{dll,'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  A.zip_index(z,want,32*1024*1024)
  for f,want_sha in p['zipPayloadSHA256'].items():need(digest(z.read(f))==want_sha,'dependency file SHA mismatch: '+f)
  d=z.read(dll);A.check_pe(d);q=A.read(z.read('PACKAGE-INFO.json'))
  row=next(x for x in p['rows'] if x['major']==pg)
  need(q['schemaVersion']==1 and q['package']=={'name':p['name'],'platform':'windows','architecture':'x64'} and
   q['upstream']==p['upstream'] and q['source']=={'packagingRepository':REPO,'packagingCommit':p['head']} and
   q['buildInfrastructure']=={'repository':REPO,'commit':p['head'],'workflow':WF} and q['buildMode']=='normal' and q['toolchain']['compiler']=='MSVC' and
   q['workflowRun']=={'id':p['run'],'attempt':1,'url':f"https://github.com/{REPO}/actions/runs/{p['run']}",'event':'workflow_dispatch','ref':'refs/heads/'+p['branch']} and
   q['postgresql']=={'major':pg,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],'packageVersion':row['chocolateyVersion']}},
   'dependency packaged repo/Run/attempt/head or PostgreSQL identity differs')
  if p['name']=='pg_cron':
   k=next(x for x in p['knownOriginals'] if x['major']==pg)
   need((k['id'],k['zipSHA256'])==(meta['id'],h),'known pg_cron artifact ID or pristine ZIP SHA differs')
  files={k:z.read(k) for k in want if k==dll or k.startswith('share/extension/')}
 return dict(pgMajor=pg,artifactId=meta['id'],artifactOuterBytes=len(raw),artifactOuterSHA256=digest(raw),originalZipName=name,
   originalZipBytes=len(payload),originalZipSHA256=h,spdxSHA256=hsp,nativeSHA256=digest(d)),files
def validate_lock(b,m):
 need(0<len(b)<=12000,'missing or oversized original lock')
 x=A.read(b);need(b==canon(x) and set(x)=={'schema','scope','providers'} and x['schema']==SCHEMA and x['scope']==SCOPE and set(x['providers'])==set(NAMES),'wrong original lock shape')
 ids=set()
 for n in NAMES:
  p=m['providers'][n];z=x['providers'][n]
  need(set(z)=={'run','attempt','head','rows','sourceReadbackSHA256'} and (z['run'],z['attempt'],z['head'])==(p['run'],1,p['head']) and
   len(z['rows'])==4 and tuple(r['pgMajor'] for r in z['rows'])==PG and A.hex64(z['sourceReadbackSHA256']),'wrong locked Private provider, age-independent readback or PG roster')
  for row in z['rows']:
   pg=row['pgMajor']
   need(set(row)=={'pgMajor','artifactId','artifactOuterBytes','artifactOuterSHA256','originalZipName','originalZipBytes','originalZipSHA256','spdxSHA256','nativeSHA256'} and
    row['originalZipName']==product_name(p,pg) and A.integer(row['artifactId'],1,10**15) and row['artifactId'] not in ids and
    A.integer(row['artifactOuterBytes'],1,MAX) and A.integer(row['originalZipBytes'],1,MAX) and
    all(A.hex64(row[k]) for k in ('artifactOuterSHA256','originalZipSHA256','spdxSHA256','nativeSHA256')),'invalid exact original row')
   ids.add(row['artifactId'])
   if n=='pg_cron':
    k=next(r for r in p['knownOriginals'] if r['major']==pg)
    need((k['id'],k['zipSHA256'])==(row['artifactId'],row['originalZipSHA256']),'known pg_cron artifact ID or pristine ZIP SHA differs')
 return x
def create(folder,m):
 x=dict(schema=SCHEMA,scope=SCOPE,providers={})
 for n in NAMES:
  f=folder/n;p=m['providers'][n]
  runraw=(f/'run.json').read_bytes(); artraw=(f/'artifacts.json').read_bytes(); jobsraw=(f/'jobs.json').read_bytes()
  run=A.read(runraw);check_run(run,p)
  jobs=A.read(jobsraw)
  need(jobs['total_count']==len(jobs['jobs'])==6 and {k['name'] for k in jobs['jobs']}=={'plan',*(f'Windows PG{i}' for i in range(15,20))} and
       all(k['run_id']==p['run'] and k['run_attempt']==1 and k['head_sha']==p['head'] and k['status']=='completed' and k['conclusion']=='success'
       for k in jobs['jobs']),'provider successful Windows and plan roster not established')
  arts=A.read(artraw); rows=[]
  need(arts['total_count']==len(arts['artifacts'])==5 and {k['name'] for k in arts['artifacts']}=={asset_name(p,i) for i in range(15,20)},
       'provider artifacts are not the five originals')
  for pg in PG:
   a=next(k for k in arts['artifacts'] if k['name']==asset_name(p,pg))
   check_api(a,p,pg,dt.datetime.now(dt.timezone.utc))
   f0=f/'archives'/f"{a['id']}.zip"
   need(f0.is_file() and not f0.is_symlink() and f0.stat().st_size==a['size_in_bytes'],'missing local original Actions ZIP or byte mismatch')
   row,_=scan(f0.read_bytes(),p,pg,a);rows.append(row)
  x['providers'][n]=dict(run=p['run'],attempt=1,head=p['head'],rows=rows,sourceReadbackSHA256=digest(canon({k:digest(raw) for k,raw in
    [('run',runraw),('artifacts',artraw),('jobs',jobsraw)]})))
 v=canon(x);validate_lock(v,m);return v
def fetch(token,p,pg,row):
 need(isinstance(token,str) and 10<=len(token)<=1000 and '\n' not in token,'same-repository Actions token missing')
 op=urllib.request.build_opener(A.NoRedirect())
 heads={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10',
   'User-Agent':'pgextwin-private-f07-verified-originals/1.0','Accept-Encoding':'identity'}
 url=f"https://api.github.com/repos/{REPO}/actions"
 run=A.read(A.http(op,f"{url}/runs/{p['run']}",heads,2*1024*1024));check_run(run,p)
 endpoint=f"{url}/artifacts/{row['artifactId']}"
 meta=A.read(A.http(op,endpoint,heads,1024*1024));check_api(meta,p,pg,dt.datetime.now(dt.timezone.utc))
 need((meta['size_in_bytes'],meta['digest'])==(row['artifactOuterBytes'],'sha256:'+row['artifactOuterSHA256']),'current artifact API differs from fixed lock')
 try:
  with op.open(urllib.request.Request(endpoint+'/zip',headers=heads,method='GET'),timeout=15):
   raise ValueError('artifact download must be one GitHub redirect')
 except urllib.error.HTTPError as err:
  need(err.code==302,'artifact download did not return its approved redirect');loc=err.headers.get('Location','');err.close()
 need(A.approved_download_host(loc),'unapproved internal artifact storage host')
 raw=A.http(op,loc,{'User-Agent':heads['User-Agent'],'Accept':'application/octet-stream','Accept-Encoding':'identity'},row['artifactOuterBytes'])
 exact,files=scan(raw,p,pg,meta)
 need(exact==row,'runtime original/observed bytes differ from fixed lock')
 return files
def witness(m,pg,locksha,doc):
 providers={}
 for n in NAMES:
  p=m['providers'][n];r=next(x for x in doc['providers'][n]['rows'] if x['pgMajor']==pg)
  pfiles=filemap(m,pg,n);pfiles[p['nativeEntries'][0]]=r['nativeSHA256']
  providers[n]=dict(providerRun=p['run'],providerAttempt=1,providerCommit=p['head'],**r,files=pfiles)
 return dict(schema='pgextwin.f07-timeseries-stage/v1',scope=SCOPE,pgMajor=pg,lockSHA256=locksha,providers=providers,publicationAuthorized=False)
def check_witness(root,obj):
 need(read(root/'F07-DEPENDENCIES.json')==obj,'dependency stage ledger differs')
 names={'F07-DEPENDENCIES.json'}
 for n,info in obj['providers'].items():
  for fn,sha in info['files'].items():
   key=n+'/'+fn;names.add(key);p=root/key
   need(p.is_file() and not p.is_symlink() and digest(p.read_bytes())==sha,'stage file bytes / path differ')
 need({p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==names,'unexpected dependency stage file')
def main():
 a=argparse.ArgumentParser(description=__doc__);p=a.add_subparsers(dest='verb',required=True)
 for op in ('create-lock','encode-lock','fetch','verify-stage'):
  q=p.add_parser(op)
  if op=='create-lock':q.add_argument('evidence',type=Path)
  if op=='encode-lock':q.add_argument('lock',type=Path)
  if op in ('fetch','verify-stage'):q.add_argument('--major',type=int,choices=PG,required=True)
 x=a.parse_args();env=os.environ;m=read(HERE.parent/'metadata/f07-timeseries.json')
 if x.verb=='create-lock':
  b=create(x.evidence,m)
  need(digest(b)==m['recovery']['originalLockSHA256'],'recovery must reuse the already verified original lock')
  sys.stdout.buffer.write(b);return
 if x.verb=='encode-lock':
  b=x.lock.read_bytes();validate_lock(b,m);need(digest(b)==m['recovery']['originalLockSHA256'],'recovery must reuse the exact previous dependency lock');print(base64.urlsafe_b64encode(b).decode().rstrip('='));return
 need((env['GITHUB_REPOSITORY'],env['GITHUB_REF'],env['GITHUB_RUN_ATTEMPT'],env['GITHUB_EVENT_NAME'],env['RUNNER_OS'],env['RUNNER_ARCH'])==
      (REPO,REF,'1','workflow_dispatch','Windows','X64'),'incorrect Private dependency staging context')
 b=A.strict_b64(env['F07_ORIGINAL_LOCK']); d=validate_lock(b,m)
 need(digest(b)==env['F07_LOCK_SHA']==m['recovery']['originalLockSHA256'],'dependency original lock disagrees with approved recovery receipt')
 pg=x.major;obj=witness(m,pg,digest(b),d);root=Path(env['RUNNER_TEMP']).resolve()/'f07-timeseries-lane'
 if x.verb=='fetch':
  need(not root.exists(),'stage already exists')
  files={}
  for n in NAMES:
   r=next(q for q in d['providers'][n]['rows'] if q['pgMajor']==pg)
   files[n]=fetch(env['F07_ACTIONS_READ_TOKEN'],m['providers'][n],pg,r)
  root.mkdir()
  for n,bundle in files.items():
   for k,v in bundle.items():
    q=root/n/k;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(v)
  (root/'F07-DEPENDENCIES.json').write_bytes(canon(obj))
 check_witness(root,obj);print(canon(obj).decode().strip())
if __name__=='__main__':
 try:main()
 except (TimeoutError,urllib.error.URLError):sys.exit('DENIED: authenticated dependency GET failed, no fallback (token/URL omitted)')
 except (OSError,ValueError,TypeError,KeyError,StopIteration,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
