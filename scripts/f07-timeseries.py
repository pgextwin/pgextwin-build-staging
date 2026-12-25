#!/usr/bin/env python3
# Bounded timeseries candidate: approval metadata, exact matrix, product and witness verification.
import argparse,base64,datetime as dt,hashlib,importlib.util,json,os,re,stat,subprocess,sys,zipfile
from decimal import Decimal as Dec
from pathlib import Path
HERE=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location('dependency_gate',HERE/'f07-timeseries-deps.py');D7=importlib.util.module_from_spec(sp);sp.loader.exec_module(D7)
REPO=D7.REPO;REPO_ID=D7.ID;REF=D7.REF;WF=D7.WF;SCOPE=D7.SCOPE;MAJORS=D7.PG
TARGETS=('timeseries',)
MAN='metadata/f07-timeseries.json'
H=D7.digest;need=D7.need
read=D7.read
strict=D7.A.cleanup_pairs
integer=D7.A.integer
hashish=D7.A.hex64
def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args],text=True,timeout=15).strip()
def raw(root,path,sha):
 p=Path(path)
 need(not p.is_absolute() and '..' not in p.parts and H((root/p).read_bytes())==sha,'source SHA mismatch: '+path)
def num(v):
 need(type(v) is str and re.fullmatch(r'(0|[1-9][0-9]{0,5})([.][0-9]{1,3})?',v),'bad USD amount')
 return Dec(v)
def declaration(root,target,sha=None):
 m=read(root/MAN)
 if sha is not None:raw(root,MAN,sha)
 need(m['schema']=='pgextwin.f07-timeseries/v1' and (m['repo'],m['repoId'],m['ref'],m['scope'])==(REPO,REPO_ID,REF,SCOPE) and
  (m['reservedUSD'],m['unallocatedUSD'],m['minFreeStorageBytes'],m['artifactCapBytes'])==('0.626','1.500',73400320,5242880) and target=='timeseries',
  'wrong F07 Private bounded matrix')
 d=m['targets'][0];c=read(root/'extensions/timeseries/extension.json')
 need(d['extension']==target and tuple(x['major'] for x in d['rows'])==MAJORS and c['build']=={'distribution':'sql-only'} and
  d['upstream']==c['upstream'] and c['license']=={'verifyAgainstUpstream':True,'files':d['licenseFiles']} and d['windowsTimeoutMinutes']==12,
  'wrong F07 extension or installer inputs')
 for k,v in {**m['sharedPackagingFilesSHA256'],**d['packagingFilesSHA256']}.items():raw(root,k,v)
 return m,d
README_LINK_PATH='README.md'
README_TARGET='doc/timeseries.md'
README_LINK_BLOB='94745576ed6f58603e6d25092e66d6faf915fa4d'
README_TARGET_BLOB='bea920fe514c7cbaa907af39b807064b44d8224f'
def git_raw(root,*args):return subprocess.check_output(['git','-C',str(root),*args],timeout=15)
def worktree_plain(root,key):
 # Do not follow any unexpected symlink/reparse point or leave the pinned root.
 p=Path(key);need(not p.is_absolute() and '..' not in p.parts and bool(p.parts),'invalid tracked upstream file path')
 q=root
 for i,part in enumerate(p.parts):
  q=q/part; info=q.lstat()
  regular=stat.S_ISREG(info.st_mode) if i==len(p.parts)-1 else stat.S_ISDIR(info.st_mode)
  need(regular and not (getattr(info,'st_file_attributes',0) & getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024)),
       'unapproved upstream link or reparse path: '+key)
 need(q.resolve(strict=True)==q,'upstream path resolves elsewhere: '+key)
 return q
def native_link_text_matches(value,*,windows):
 return value==README_TARGET or (windows and value==r'doc\timeseries.md')
def verify_source(d,up):
 root=up.resolve(strict=True)
 need(Path(git(root,'rev-parse','--show-toplevel')).resolve(strict=True)==root and git(root,'rev-parse','HEAD')==d['upstream']['commit'],
     'wrong checked-out upstream root or pinned commit')
 a=d['upstreamLinks']; row=a.get(README_LINK_PATH)
 need(set(a)=={README_LINK_PATH} and row=={'path':README_TARGET,'gitBlob':README_LINK_BLOB,'targetBlob':README_TARGET_BLOB,
     'targetSHA256':d['upstreamFilesSHA256'][README_TARGET]},'unexpected configured public source symlink')
 for name,mode,blob,kind in [(README_LINK_PATH,'120000',README_LINK_BLOB,'blob'),(README_TARGET,'100644',README_TARGET_BLOB,'blob')]:
  need(git_raw(root,'ls-tree','-z','HEAD','--',name)==f'{mode} {kind} {blob}\t{name}\0'.encode('ascii') and
       git_raw(root,'ls-files','-z','--stage','--',name)==f'{mode} {blob} 0\t{name}\0'.encode('ascii'),
       'unexpected immutable Git mode, blob, or index: '+name)
 need(git_raw(root,'cat-file','blob',README_LINK_BLOB)==README_TARGET.encode('ascii') and
      H(git_raw(root,'cat-file','blob',README_TARGET_BLOB))==row['targetSHA256'],'unexpected immutable README link or target bytes')
 link=root/README_LINK_PATH; info=link.lstat()
 allowed_target=worktree_plain(root,README_TARGET)
 if stat.S_ISLNK(info.st_mode):
  need(native_link_text_matches(os.readlink(link),windows=os.name=='nt') and link.resolve(strict=True)==allowed_target,
       'unexpected public source symlink target')
 else:
  need(worktree_plain(root,README_LINK_PATH).read_bytes()==README_TARGET.encode('ascii'),'unexpected public source symlink placeholder bytes')
 for k,v in d['upstreamFilesSHA256'].items():
  need(H(worktree_plain(root,k).read_bytes())==v,'source SHA mismatch: '+k)

def preflight(root,target,r,doc,lock_sha,now,checkout=None,history=None):
 m,d=declaration(root,target);head=git(root,'rev-parse','HEAD');tree=git(root,'rev-parse','HEAD^{tree}')
 need(set(r)==set('schema repo repoId private scope checkedAt sourceSHA256 branch commit tree workflowSHA256 manifestSHA256 lockSHA256 hardStopApplies budgetUSD postedAddedBillUSD remainingIncludedUSD freeStorageBytes linuxWindowsAllowed windowsConcurrencyAvailable matchingRunCount activeOrQueuedRuns trustedSingleOperator actionPolicyVerified otherUnpostedReserveUSD failedRunBillingState prior'.split()),
   'preflight key set mismatch')
 need((r['schema'],r['repo'],r['repoId'],r['private'],r['scope'],r['branch'],r['commit'],r['tree'],r['workflowSHA256'],r['manifestSHA256'],r['lockSHA256'])==('pgextwin.f07-readback/v1',
      REPO,REPO_ID,True,SCOPE,REF,head,tree,H((root/WF).read_bytes()),H((root/MAN).read_bytes()),lock_sha) and r['private'] is True and (checkout is None or checkout==head),
      'wrong preflight private checkout or original dependency binding')
 need(0<=(now-D7.A.utc(r['checkedAt'])).total_seconds()<=900 and hashish(r['sourceSHA256']),'readback missing or stale')
 need(r['hardStopApplies'] is True and num(r['budgetUSD'])==0 and num(r['postedAddedBillUSD'])==0 and r['linuxWindowsAllowed'] is True and
  integer(r['windowsConcurrencyAvailable'],2,1000) and integer(r['activeOrQueuedRuns'],0,0) and integer(r['matchingRunCount'],0,0)
  and r['trustedSingleOperator'] is True and r['actionPolicyVerified'] is True,'budget/policy, duplicate or parallel Run not accepted')
 need(lock_sha==m['recovery']['originalLockSHA256'],'must use the actual, previously verified dependency lock')
 reserve=num(r['otherUnpostedReserveUSD'])
 failure=r['failedRunBillingState']
 need(failure in ('POSTED_ZERO','PENDING_FULL_CAP'),'failed Run 50749546188 billing was not accounted for')
 if failure=='PENDING_FULL_CAP':reserve+=num(m['recovery']['failedAttemptMaxIncludedUSD'])
 need(type(r['prior']) is dict and set(r['prior'])==set(m['previous']),'missing F06 proof receipts')
 for n,p in m['previous'].items():
  k=r['prior'][n]; keys={'run','attempt','head','originalsPassed','reportSHA256','billSettled','postedAddedBillUSD','windowsSeconds','linuxSeconds'}
  need(set(k)==keys and (k['run'],k['attempt'],k['head'])==(p['run'],1,p['head']) and k['originalsPassed'] is True and hashish(k['reportSHA256']) and
   type(k['billSettled']) is bool and num(k['postedAddedBillUSD'])==0 and integer(k['linuxSeconds'],1,660) and len(k['windowsSeconds'])==5 and
   all(integer(t,1,2820 if n=='pg_partman' else 2220) for t in k['windowsSeconds']),'wrong preceding originals or billed amount')
  if history:
   f=history/(str(p['run'])+'.json');need(H(f.read_bytes())==k['reportSHA256'],'preceding verified originals report changed')
   v=read(f)
   need(v['rawEvidenceAndOriginalsPassed'] is True and v['releaseAuthorized'] is False and
    (v['run'],v['attempt'],v['sourceHead'])==(p['run'],1,p['head']) and len(v['slots'])==5 and {c['major'] for c in v['slots']}==set(range(15,20)),
    'wrong preceding actual verified Run')
   jobs={y['job']:y['seconds'] for y in v['reportedJobs']}
   need(jobs['plan']==k['linuxSeconds'] and [jobs[f'Windows PG{i}'] for i in range(15,20)]==k['windowsSeconds'],'receipt cost differs from genuine job timings')
   for v0 in v['slots']:
    need(v0['extension']==n and v0['noticeHashes']==p['notices'] and v0['publishable'] is False and
     v0['nativeArchitecture']=='AMD64' and all(hashish(v0[x]) for x in ('rawTransportSHA256','zipSHA256','spdxSHA256','nativeSHA256')),
     'wrong preceding original notice, architecture or bytes')
    if n=='pg_partman' and v0['major'] in MAJORS:
     r0=next(q for q in doc['providers'][n]['rows'] if q['pgMajor']==v0['major'])
     need((v0['artifactId'],v0['rawTransportBytes'],v0['rawTransportSHA256'],v0['bytes'],v0['zipSHA256'],v0['spdxSHA256'],v0['nativeSHA256'])==
      (r0['artifactId'],r0['artifactOuterBytes'],r0['artifactOuterSHA256'],r0['originalZipBytes'],r0['originalZipSHA256'],r0['spdxSHA256'],r0['nativeSHA256']),
      'approved pg_partman originals do not match dependency lock by PG')
  if not k['billSettled']:
   ceil=lambda s:(s+59)//60
   reserve+=max(Dec('.006')*ceil(k['linuxSeconds'])+Dec('.010')*sum(ceil(t) for t in k['windowsSeconds']),num(p['gross']))
 mincost=num(m['reservedUSD'])+num(m['unallocatedUSD'])+reserve
 need(num(r['remainingIncludedUSD'])>=mincost and integer(r['freeStorageBytes'],m['minFreeStorageBytes'],2**63-1),'insufficient included headroom or byte storage with reserves')
 return m,d,mincost
def matrix(d,data):
 v={}
 for l in data.splitlines():
  k,eq,x=l.partition('=');need(bool(eq) and re.fullmatch('[a-z_]+',k) and k not in v,'ambiguous resolver output');v[k]=x
 u=d['upstream']
 need(v['extension_name']==d['extension'] and v['upstream_host']=='github.com' and v['upstream_repository']==u['repository'] and
      v['verify_upstream_license']=='true' and v['upstream_mode']=='uniform','wrong resolver repository/config')
 expected=[dict(row,upstreamCommit=u['commit'],upstreamRef=u['ref'],upstreamVersion=u['version'],licenseFiles=d['licenseFiles']) for row in d['rows']]
 got=json.loads(v['matrix'],object_pairs_hook=strict)
 need(got=={'include':expected},'wrong actual PG installer or source matrix')
 return json.dumps(got,separators=(',',':'))
def package(root,target,major,dist,env):
 m,d=declaration(root,target); sha=git(root,'rev-parse','HEAD')
 need(major in [x['major'] for x in d['rows']] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_EVENT_NAME']=='workflow_dispatch'
      and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64' and env['GITHUB_SHA']==sha and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'wrong private Windows package context')
 u=d['upstream']; row=next(x for x in d['rows'] if x['major']==major)
 z=dist/f"{target}-{u['ref']}-pg{major}-windows-x64.zip";s=z.with_suffix('.spdx.json');cs=dist/'SHA256SUMS.txt'; w=dist/'F07-DEPENDENCIES.json'
 need(set(dist.iterdir())=={z,s,cs,w} and all(x.is_file() and not x.is_symlink() and x.stat().st_size>0 for x in [z,s,cs,w]),'wrong output file set')
 size=sum(x.stat().st_size for x in (z,s,cs,w));need(size<=m['artifactCapBytes'],'payload exceeds 5 MiB')
 exact={x.name:H(x.read_bytes()) for x in (z,s,w)}
 need(sorted(cs.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'checksum mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','wrong SPDX')
 with zipfile.ZipFile(z) as f:
  a=f.infolist();names=[x.filename for x in a];want=set(d['zipPayloadSHA256'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  need(set(names)==want and len(names)==len(want)==len({n.casefold() for n in names}) and sum(x.file_size for x in a)<=32*1024*1024,'unsafe or different exact package roster')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in a) and f.testzip() is None,'symlink or ZIP CRC failure')
  for n,h in d['zipPayloadSHA256'].items():need(H(f.read(n))==h,'ZIP original bytes: '+n)
  need(not any(n.lower().endswith(('.dll','.exe')) for n in names),'timeseries ZIP must not contain native or provider files')
  ctrl=f.read(f'share/extension/{target}.control').decode('utf-8')
  need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",ctrl)==[u['version']],'wrong SQL version in control')
  pi=json.loads(f.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':target,'platform':'windows','architecture':'x64'} and pi['upstream']==u and
       pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong package provenance identity')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='not-applicable' and pi['toolchain']['compilerVersion'] is None,'wrong PG pin or native compiler metadata')
  run=pi['workflowRun'];need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF and
       run['url']==f"https://github.com/{REPO}/actions/runs/{run['id']}",'wrong package Run identity URL')
 need(read(w)==D7.witness(m,major,env['F07_LOCK_SHA'],D7.validate_lock(D7.A.strict_b64(env['F07_ORIGINAL_LOCK']),m)),
      'transport dependency witness does not match approved lock')
 return dict(extension=target,major=major,zip=z.name,zipSHA256=exact[z.name],spdxSHA256=exact[s.name],payloadBytes=size,bytes=z.stat().st_size,noticeSHA256=d['zipPayloadSHA256']['LICENSE'],noticeHashes={k:v for k,v in d['zipPayloadSHA256'].items() if k=='LICENSE' or k.startswith('LICENSES/')},dependencyEvidence=read(w),dependencyEvidenceSHA256=exact[w.name],members=len(names),publishable=False)

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path('.')); p=a.add_subparsers(dest='op',required=True)
 for op in ('inputs','plan','capsule','package'):
  q=p.add_parser(op);q.add_argument('--extension',choices=TARGETS,required=True)
  if op in ('inputs','plan'):q.add_argument('--manifest-sha',required=True)
  if op=='inputs':q.add_argument('--upstream',type=Path)
  if op=='plan':
   q.add_argument('--resolved',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
  if op=='capsule':
   for k in ('receipt','evidence','prior-evidence-dir','lock'):q.add_argument('--'+k,type=Path,required=True)
  if op=='package':q.add_argument('--major',type=int,choices=MAJORS,required=True);q.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();root=q.root.resolve(); env=os.environ; now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(root,q.extension,q.manifest_sha)
  if q.upstream:verify_source(d,q.upstream)
  print('F07_INPUTS_OK');return
 if q.op=='package':print(json.dumps(package(root,q.extension,q.major,q.dist,env),sort_keys=True));return
 if q.op=='capsule':
  b=q.lock.read_bytes(); m=read(root/MAN); doc=D7.validate_lock(b,m); r=read(q.receipt)
  preflight(root,q.extension,r,doc,H(b),now,history=q.prior_evidence_dir)
  need(H(q.evidence.read_bytes())==r['sourceSHA256'],'current live readback SHA differs')
  print(base64.urlsafe_b64encode(D7.canon(r)).decode().rstrip('='));return
 declaration(root,q.extension,q.manifest_sha)
 b=D7.A.strict_b64(env['F07_ORIGINAL_LOCK']);m=read(root/MAN);doc=D7.validate_lock(b,m)
 r=Aread=D7.A.read(D7.A.strict_b64(env['PREFLIGHT_CAPSULE'],bound=16000))
 _,d,gross=preflight(root,q.extension,r,doc,H(b),now,checkout=env['GITHUB_SHA'])
 actual=matrix(d,q.resolved.read_text(encoding='utf-8-sig'))
 with q.output.open('a',encoding='utf-8',newline='\n') as o:
  for k,v in {'matrix':actual,'extension':q.extension,'upstream_repository':d['upstream']['repository'],'upstream_commit':d['upstream']['commit'],
   'version':d['upstream']['version'],'windows_timeout':d['windowsTimeoutMinutes'],'lock_sha':H(b)}.items():o.write(f'{k}={v}\n')
 print('F07_LOCKED_PLAN_MIN_INCLUDED_USD '+str(gross))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
