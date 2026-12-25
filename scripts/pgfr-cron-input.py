#!/usr/bin/env python3
"""Read one identical, already accepted pg_cron Actions artifact. No fallback or publication."""
import argparse,base64,datetime as dt,hashlib,io,json,os,re,struct,sys,urllib.error,urllib.parse,urllib.request,zipfile
from pathlib import Path,PurePosixPath
REPO='pgextwin/pgextwin-build-staging';REPO_ID=1504524330;REF='refs/heads/rehearsal/pgfr-locked-v1'
RUN=50730036850;HEAD='470cfa9adf980752ee4a9a2571efc4b5da0d1112';BRANCH='rehearsal/f04-native-v1'
LOCK='dace308bebf664974346612baa72ad2c86c060a85b9be9373cb1d5a09694f60d'
MAN=Path('metadata/pgfr-locked.json');WF='.github/workflows/fleet-rehearsal.yml'
MAX_ARCHIVE=8*1024*1024+262144;MAX_CODE=32*1024*1024
API='https://api.github.com';UA='pgextwin-private-pgfr-original-read/1.0'
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE';CONSUMERS={'pgfr_record':[15,16,17,18],'pgfr_analyze':[15,16,17,18]}
def H(b):return hashlib.sha256(b).hexdigest()
def cleanup_pairs(q):
 d={}
 for k,v in q:
  need(k not in d,'duplicate JSON key')
  d[k]=v
 return d
def read(b):return json.loads(b,object_pairs_hook=cleanup_pairs)
def need(v,message):
 if not v:raise ValueError(message)
def integer(v,lo,hi):return type(v) is int and lo<=v<=hi
def hex64(v):return isinstance(v,str) and re.fullmatch('[a-f0-9]{64}',v) is not None and v!='0'*64
def canonical(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True)+'\n').encode('ascii')
def strict_b64(tok,bound=24000):
 need(isinstance(tok,str) and 1<=len(tok)<=bound and re.fullmatch('[a-zA-Z0-9_-]+',tok),'malformed base64url input')
 raw=base64.urlsafe_b64decode(tok+'='*(-len(tok)%4))
 need(base64.urlsafe_b64encode(raw).decode().rstrip('=')==tok,'noncanonical base64url input')
 return raw
def notice_map(pin):
 return {k:v for k,v in pin['zipPayloadSHA256'].items() if k=='LICENSE' or k.startswith('LICENSES/')}
def native_member(pin):return pin['nativeEntries'][0]
def check_lock(raw,pin):
 need(len(raw)<=18000 and H(raw)==LOCK==pin['lockSHA256'],'operator original dependency-lock SHA-256 mismatch')
 z=read(raw)
 identity=dict(schema='pgextwin.private-cron-dependency-lock/v1',scope=SCOPE,providerRepo=REPO,providerRepoId=REPO_ID,packagingCommit=HEAD,
   workflow=WF,workflowSHA256='2c1c58e64c66cb642e76361f5ecf051a22c3d56936977b4c8e27fdb2d2240140',runId=RUN,runAttempt=1,
   extension='pg_cron',version='1.6.8',dbVersion='1.6',authenticatedSourceReceipt=False,publicationAuthorized=False,usedBy=CONSUMERS)
 need(type(z) is dict and set(z)==set(identity)|{'source','records'} and all(type(z[k]) is type(v) and z[k]==v for k,v in identity.items()),'wrong original lock provenance or authorization scope')
 need(type(z['source']) is dict and set(z['source'])=={'run','jobs','artifacts'} and all(hex64(x) for x in z['source'].values()),'missing original audit source digests')
 rows=z['records'];need(isinstance(rows,list) and len(rows)==5 and type(pin['records']) is list and len(pin['records'])==5,'missing five original cron records')
 keys=set('pgMajor artifactId artifactOuterBytes artifactOuterSHA256 originalZipName originalZipBytes originalZipSHA256 spdxSHA256 dllSHA256 noticeSHA256'.split())
 for r,p in zip(rows,pin['records'],strict=True):
  pg=p['major']
  need(type(r) is dict and set(r)==keys and type(r['pgMajor']) is int and r['pgMajor']==pg and type(r['artifactId']) is int and r['artifactId']==p['id'] and r['originalZipSHA256']==p['zipSHA256'],'wrong pinned PG/asset ID/original ZIP digest')
  need(r['originalZipName']==f'pg_cron-v1.6.8-pg{pg}-windows-x64.zip' and integer(r['artifactOuterBytes'],1,MAX_ARCHIVE) and integer(r['originalZipBytes'],1,8*1024*1024)
       and all(hex64(r[f]) for f in ('artifactOuterSHA256','originalZipSHA256','spdxSHA256','dllSHA256')) and r['noticeSHA256']==notice_map(pin),'bad original subject size, digests or notice roster')
 return z
def utc(s):
 x=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
 need(x.utcoffset() is not None,'timestamp must have a timezone');return x
def check_remote(run,meta,row,now):
 rr=run['repository'];hr=run['head_repository'];ar=meta['workflow_run']
 need(run['id']==RUN and run['run_attempt']==1 and run['event']=='workflow_dispatch' and run['head_sha']==HEAD and run['head_branch']==BRANCH and run['path']==WF
      and run['status']=='completed' and run['conclusion']=='success' and rr['id']==REPO_ID and rr['full_name']==REPO and rr['private'] is True and hr['id']==REPO_ID,
      'Private upstream Run identity or success does not match')
 need(meta['id']==row['artifactId'] and meta['name']==f"f04-pg_cron-pg{row['pgMajor']}-a1" and meta['expired'] is False and utc(meta['expires_at'])>now
      and meta['size_in_bytes']==row['artifactOuterBytes'] and meta['digest']=='sha256:'+row['artifactOuterSHA256'] and ar['id']==RUN
      and ar['repository_id']==REPO_ID and ar['head_repository_id']==REPO_ID and ar['head_sha']==HEAD and ar['head_branch']==BRANCH,
      'Private upstream artifact ID, source, expiry, bytes, or digest differs')
def approved_download_host(loc):
 u=urllib.parse.urlsplit(loc);h=u.hostname or ''
 return bool(u.scheme=='https' and not u.username and not u.password and u.port in (None,443) and
    (h in {'github.com','api.github.com','objects.githubusercontent.com'} or h.endswith(('.actions.githubusercontent.com','.blob.core.windows.net'))))
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):return None
def http(opener,url,headers,limit):
 with opener.open(urllib.request.Request(url,headers=headers,method='GET'),timeout=35) as resp:
  need(resp.status==200,'expected HTTP 200 from exact artifact')
  need(resp.headers.get('Content-Encoding','identity').lower()=='identity','unexpected encoded artifact')
  got=resp.read(limit+1);need(len(got)<=limit,'artifact response over exact size limit');return got
def transport(pin,row,token):
 need(isinstance(token,str) and 10<=len(token)<=1000 and '\n' not in token,'same-repository Actions read token missing')
 opener=urllib.request.build_opener(NoRedirect())
 headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2026-03-10','User-Agent':UA,'Accept-Encoding':'identity'}
 endpoint=f"{API}/repos/{REPO}/actions/artifacts/{row['artifactId']}"
 run=read(http(opener,f'{API}/repos/{REPO}/actions/runs/{RUN}',headers,2*1024*1024))
 meta=read(http(opener,endpoint,headers,1024*1024))
 check_remote(run,meta,row,dt.datetime.now(dt.timezone.utc))
 try:
  with opener.open(urllib.request.Request(endpoint+'/zip',headers=headers,method='GET'),timeout=35):
   raise ValueError('GitHub artifact endpoint must redirect once')
 except urllib.error.HTTPError as error:
  need(error.code==302,'GitHub artifact archive did not return HTTP 302')
  loc=error.headers.get('Location','')
  error.close()
 need(approved_download_host(loc),'artifact redirect is not an approved GitHub Actions storage HTTPS host')
 # The bearer token is never placed into the separate signed storage request.
 return http(opener,loc,{'Accept':'application/octet-stream','User-Agent':UA,'Accept-Encoding':'identity'},row['artifactOuterBytes'])
def zip_index(z,wanted,limit):
 values=z.infolist();names=[x.filename for x in values]
 need(len(names)==len(wanted) and set(names)==wanted and sum(v.file_size for v in values)<=limit and
      all(not v.is_dir() and (v.external_attr>>16)&0o170000!=0o120000 and not v.flag_bits&1 for v in values),
      'artifact roster, compression budget or entry type differs')
 need(z.testzip() is None,'artifact ZIP CRC failure')
def check_pe(b):
 need(len(b)>=512 and b[:2]==b'MZ','missing dependency DOS header')
 off=struct.unpack_from('<I',b,60)[0]
 need(64<=off<=len(b)-26 and b[off:off+4]==b'PE\0\0','missing dependency PE header')
 mach,n,_,_,_,opt,flag=struct.unpack_from('<HHIIIHH',b,off+4)
 need(mach==0x8664 and 1<=n<=96 and flag&0x2000 and opt>=112 and off+24+opt+40*n<=len(b) and struct.unpack_from('<H',b,off+24)[0]==0x20b,'dependency DLL not AMD64 PE32+')
def check_outer(raw,pin,row):
 need(len(raw)==row['artifactOuterBytes'] and H(raw)==row['artifactOuterSHA256'],'outer Actions ZIP bytes or SHA mismatch')
 name=row['originalZipName'];spdx=name[:-4]+'.spdx.json'
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  zip_index(z,{name,spdx,'SHA256SUMS.txt'},8*1024*1024)
  binary, sb=z.read(name),z.read(spdx)
  need(len(binary)==row['originalZipBytes'] and H(binary)==row['originalZipSHA256'] and H(sb)==row['spdxSHA256'],'original cron ZIP / SPDX bytes mismatch')
  need(read(sb)['spdxVersion']=='SPDX-2.3','unexpected dependency SPDX format')
  want={f"{row['originalZipSHA256']}  {name}",f"{row['spdxSHA256']}  {spdx}"}
  got=z.read('SHA256SUMS.txt').decode('ascii').splitlines();need(len(got)==2 and set(got)==want,'dependency transport checksum list mismatch')
 n=native_member(pin)
 with zipfile.ZipFile(io.BytesIO(binary)) as z:
  want=set(pin['zipPayloadSHA256'])|{n,'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  zip_index(z,want,MAX_CODE)
  for f,dig in pin['zipPayloadSHA256'].items():need(H(z.read(f))==dig,'dependency original packaged bytes mismatch: '+f)
  dll=z.read(n);need(H(dll)==row['dllSHA256'],'dependency DLL digest mismatch');check_pe(dll)
  p=read(z.read('PACKAGE-INFO.json'));pg=max(0,row['pgMajor']);pr=next(a for a in pin['rows'] if a['major']==pg)
  need(p['schemaVersion']==1 and p['package']=={'name':'pg_cron','platform':'windows','architecture':'x64'} and p['upstream']==pin['source']
       and p['source']=={'packagingRepository':REPO,'packagingCommit':HEAD} and p['buildInfrastructure']=={'repository':REPO,'commit':HEAD,'workflow':WF}
       and p['workflowRun']=={'id':RUN,'attempt':1,'url':f'https://github.com/{REPO}/actions/runs/{RUN}','event':'workflow_dispatch','ref':'refs/heads/'+BRANCH}
       and p['postgresql']=={'major':pg,'testedVersion':pr['minor'],'installation':{'packageManager':'chocolatey','package':pr['chocolateyPackage'],'packageVersion':pr['chocolateyVersion']}}
       and p['toolchain']['compiler']=='MSVC' and p['buildMode']=='normal','dependency inner packaging identity or PG differs')
  return {f:z.read(f) for f in sorted(want) if f==n or f.startswith('share/extension/')}
def expected_evidence(pin,row):
 paths={k:v for k,v in pin['zipPayloadSHA256'].items() if k.startswith('share/extension/')}
 paths[native_member(pin)]=row['dllSHA256']
 return dict(schema='pgextwin.pgfr-cron-stage/v1',scope=SCOPE,dependencyLockSHA256=LOCK,providerRepoId=REPO_ID,providerRun=RUN,providerAttempt=1,providerCommit=HEAD,
    pgMajor=row['pgMajor'],artifactId=row['artifactId'],artifactOuterBytes=row['artifactOuterBytes'],artifactOuterSHA256=row['artifactOuterSHA256'],
    originalZipName=row['originalZipName'],originalZipBytes=row['originalZipBytes'],originalZipSHA256=row['originalZipSHA256'],nativeSHA256=row['dllSHA256'],
    productNotContainingDependency=True,publicationAuthorized=False,files=paths)
def validate_stage(path,pin,row):
 d=read((path/'PGCRON-DEPENDENCY.json').read_bytes());e=expected_evidence(pin,row);need(d==e,'stage readback does not match original lock')
 need({p.relative_to(path).as_posix() for p in path.rglob('*') if p.is_file()}==set(e['files'])|{'PGCRON-DEPENDENCY.json'},'unexpected local stage file')
 for f,w in e['files'].items():
  x=path/f;need(x.is_file() and not x.is_symlink() and H(x.read_bytes())==w,'local stage bytes changed: '+f)
 return d
def stage(path,pin,row,data):
 need(not path.exists(),'dependency destination already exists')
 files=check_outer(data,pin,row);path.mkdir()
 for f,b in files.items():
  q=path/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 (path/'PGCRON-DEPENDENCY.json').write_bytes(canonical(expected_evidence(pin,row)))
 return validate_stage(path,pin,row)
def main():
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--root',type=Path,default=Path('.')); sub=a.add_subparsers(dest='op',required=True)
 enc=sub.add_parser('encode-lock');enc.add_argument('--lock',type=Path,required=True)
 for op in ['fetch','verify-stage']:
  x=sub.add_parser(op);x.add_argument('--major',type=int,choices=CONSUMERS['pgfr_record'],required=True);x.add_argument('--output',type=Path,required=True)
 x=a.parse_args();p=read((x.root/MAN).read_bytes())['dependency']
 if x.op=='encode-lock':
  raw=x.lock.read_bytes();check_lock(raw,p);print(base64.urlsafe_b64encode(raw).decode().rstrip('='))
 else:
  e=os.environ
  need(e['GITHUB_REPOSITORY']==REPO and e['GITHUB_REF']==REF and e['GITHUB_EVENT_NAME']=='workflow_dispatch' and e['GITHUB_RUN_ATTEMPT']=='1' and e['RUNNER_OS']=='Windows' and e['RUNNER_ARCH']=='X64','wrong Private consumer Windows context')
  z=check_lock(strict_b64(e['PG_CRON_ORIGINAL_LOCK']),p);row=next(q for q in z['records'] if q['pgMajor']==x.major)
  out=x.output.resolve();need(out.parent==Path(e['RUNNER_TEMP']).resolve() and out.name=='pgfr-cron-lane','unsafe staging root')
  report=stage(out,p,row,transport(p,row,e['PGFR_ACTIONS_READ_TOKEN'])) if x.op=='fetch' else validate_stage(out,p,row)
  print(f"PGFR_LOCKED_SOURCE run={report['providerRun']} artifact={report['artifactId']} PG={report['pgMajor']} ZIP={report['originalZipSHA256']}")
if __name__=='__main__':
 try:main()
 except (urllib.error.URLError,TimeoutError):
  sys.exit('DENIED: authenticated previous-run GET failed (no fallback; credentials and redirect omitted)')
 except (ValueError,KeyError,TypeError,OSError,struct.error,zipfile.BadZipFile,StopIteration) as e:
  sys.exit('DENIED: '+str(e))
