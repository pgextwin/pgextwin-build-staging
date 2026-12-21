#!/usr/bin/env python3
"""F06 bounded native unsigned rehearsals, one target at a time; never publication authorization."""
import argparse,base64,datetime as dt,hashlib,json,os,re,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/f06-native-v2'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/f06-native.json'
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE'
TARGETS=('pg_partman','hypopg')
F05_HEAD='41bbdf9b749695046f91a7973cb4f278837ba300'
PRIOR_F05={'pg_incremental':50737236930,'tdigest':50738581603}
KNOWN_GROSS={'pg_incremental':'0.196','tdigest':'0.206'}
MAJORS=(15,16,17,18,19)
OLD_FAILED_RUN=50741157087; OLD_FAILED_HEAD='75eea2d62f3a09b8d9e83442ce01aba301e66b2f'
OLD_FAILED_REF='rehearsal/f06-native-v1'; OLD_FAILED_OK=(15,16,18,19)
PG17_INSTALLER_SHA='26f260324a9e78330f8d7b2d5cac2e2aab32c6662cf38a9f11bb78f1e20315e2'
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
ACTOR='ShutenOishi'
LIMITS=dict(linuxTimeoutMin=10,windowsMaxTimeoutMin=45,windowsParallel=2,artifactCapBytes=8388608,minimumStorageBeforeFirstBytes=136314880,
     aggregateReserveUSD='4.332',unallocatedCushionUSD='1.500',maxEvidenceAgeSeconds=900)
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private purpose commit tree workflowSHA256 manifestSHA256 planSHA256 targetSetSHA256 extension hardStopApplies budgetUSD remainingIncludedUSD freeStorageBytes linuxWindowsAllowed windowsConcurrencyAvailable activeOrQueuedRuns matchingRunCount trustedSingleOperator actionPolicyVerified otherUnpostedReserveUSD r3BillingState r3PostedAddedBillUSD prior failedPgPartman'.split())
PRIOR=set('extension runId attempt head windowsSeconds linuxSeconds originalsPassed noticeAndHashesPassed readbackSHA256 postedAddedBillUSD billSettled'.split())
def H(x):return hashlib.sha256(x).hexdigest()
def need(ok,reason):
 if not ok:raise ValueError(reason)
def strict(pairs):
 o={}
 for k,v in pairs:
  need(k not in o,'duplicate JSON key '+k);o[k]=v
 return o
def normal(d):return json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=strict)
def git(r,*args):return subprocess.check_output(['git','-C',str(r),*args],text=True,timeout=15).strip()
def raw(root,name,want):
 p=Path(name); need(not p.is_absolute() and '..' not in p.parts,'unsafe path')
 got=H((root/p).read_bytes()); need(got==want,f'source SHA {name} expected={want} actual={got}')
def num(s):
 need(isinstance(s,str) and re.fullmatch(r'(0|[1-9][0-9]{0,7})(\.[0-9]{1,3})?',s) is not None,'invalid USD amount')
 return D(s)
def integer(x,l,h):return type(x) is int and l<=x<=h
def hashish(x):return isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x) is not None and x!='0'*64
def declaration(root,target,sha=None):
 b=(root/MAN).read_bytes()
 if sha is not None:need(H(b)==sha,'wrong exact F06 manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.f06-native/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['previousF05']['commit']==F05_HEAD and m['previousF05']['runs']==PRIOR_F05 and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and m['limits']==LIMITS and m['failedRunRecovery']=={
      'run':OLD_FAILED_RUN,'attempt':1,'head':OLD_FAILED_HEAD,'branch':OLD_FAILED_REF,'extension':'pg_partman',
      'previouslySucceeded':list(OLD_FAILED_OK),'failedMajor':17,'installerUrl':'https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64.exe',
      'installerSha256':PG17_INSTALLER_SHA,'chocolateyVersion':'17.12.4'},'wrong F06 recovery matrix or bounds')
 need(target in TARGETS,'only bounded F06 targets are allowed')
 d=next(x for x in m['targets'] if x['extension']==target)
 wanted=MAJORS
 need(tuple(x['major'] for x in d['rows'])==wanted,'wrong PG set')
 for p,h in {**m['sharedPackagingFilesSHA256'],**d['packagingFilesSHA256']}.items():raw(root,p,h)
 c=read(root/f'extensions/{target}/extension.json')
 need(c['build']=={'distribution':'dll-sql'} and c['upstream']==d['upstream'] and tuple(c['postgresql']['majors'])==wanted and
     c['license']=={'verifyAgainstUpstream':True,'files':d['licenseFiles']},'wrong exact native recipe or notice inputs')
 return m,d
def parse_capsule(tok):
 need(isinstance(tok,str) and 0<len(tok)<=10000 and re.fullmatch(r'[a-zA-Z0-9_-]+',tok),'malformed capsule')
 b=base64.urlsafe_b64decode(tok+'='*(-len(tok)%4)); r=json.loads(b,object_pairs_hook=strict)
 need(isinstance(r,dict) and set(r)==KEYS and b==normal(r),'receipt schema/encoding mismatch')
 return r
def check_prior(prior,target,head):
 names=tuple(PRIOR_F05)+TARGETS[:TARGETS.index(target)]
 need(isinstance(prior,list) and len(prior)==len(names),'missing earlier authentic artifact/inspection evidence')
 seen=[];reserve=D('0')
 for x,n in zip(prior,names,strict=True):
  need(isinstance(x,dict) and set(x)==PRIOR and x['extension']==n and type(x['attempt']) is int and x['attempt']==1
       and integer(x['runId'],1,999999999999999) and x['originalsPassed'] is True and x['noticeAndHashesPassed'] is True
       and hashish(x['readbackSHA256']) and num(x['postedAddedBillUSD'])==0,'prior original evidence or posted billing differs')
  cap=2220 if n in PRIOR_F05 else 2820
  need(isinstance(x['windowsSeconds'],list) and len(x['windowsSeconds'])==5 and all(integer(y,1,cap) for y in x['windowsSeconds'])
       and integer(x['linuxSeconds'],1,660) and type(x['billSettled']) is bool,'invalid preceding measured job durations')
  if n in PRIOR_F05:need(x['runId']==PRIOR_F05[n] and x['head']==F05_HEAD,'wrong preceding F05 validated Run')
  else:need(x['head']==head and x['runId']!=OLD_FAILED_RUN,'new pg_partman not verified for this exact candidate')
  seen.append(x['runId'])
  if not x['billSettled']:
   up=lambda n:(n+59)//60
   gross=D('0.010')*sum(up(y) for y in x['windowsSeconds'])+D('0.006')*up(x['linuxSeconds'])
   reserve+=max(gross,D(KNOWN_GROSS.get(n,'0')))
 need(len(seen)==len(set(seen)),'duplicate prior Run')
 return reserve
def check_failed(d):
 keys={'run','attempt','head','extension','failedMajor','successfulMajors','artifactCount','reportedConclusion','sourceEvidenceSHA256',
       'windowsSeconds','linuxSeconds','billSettled','postedAddedBillUSD'}
 need(isinstance(d,dict) and set(d)==keys and (d['run'],d['attempt'],d['head'],d['extension'],d['failedMajor'],d['successfulMajors'],
      d['artifactCount'],d['reportedConclusion'])==(OLD_FAILED_RUN,1,OLD_FAILED_HEAD,'pg_partman',17,list(OLD_FAILED_OK),4,'failure') and
      hashish(d['sourceEvidenceSHA256']) and isinstance(d['windowsSeconds'],list) and len(d['windowsSeconds'])==5 and
      all(integer(t,1,2820) for t in d['windowsSeconds']) and integer(d['linuxSeconds'],1,660) and
      type(d['billSettled']) is bool and num(d['postedAddedBillUSD'])==0,'failed F06 record or billing not proven')
 ceil=lambda s:(s+59)//60
 return D('0') if d['billSettled'] else D('.006')*ceil(d['linuxSeconds'])+D('.010')*sum(ceil(t) for t in d['windowsSeconds'])
def recover_history(folder,ref):
 f=folder/(str(OLD_FAILED_RUN)+'-failure.json')
 need(H(f.read_bytes())==ref['sourceEvidenceSHA256'],'failed predecessor report bytes changed')
 r=read(f)
 need(r['schema']=='pgextwin.f06-failed-run-readback/v1' and r['overallPassed'] is False and r['releaseAuthorized'] is False and
      all(r[k]==ref[k] for k in ('run','attempt','head','extension','failedMajor','successfulMajors','artifactCount','reportedConclusion','windowsSeconds','linuxSeconds')) and
      r['successfulArtifactsReused'] is False and hashish(r['installLogSHA256']),'failed prior Run readback does not match')
def preflight(root,target,d,now,expected=None):
 m,p=declaration(root,target)
 need(p['state']=='READY_ON_F05_ORIGINALS' and p['nativeEntries']==['lib/'+('pg_partman_bgw.dll' if target=='pg_partman' else 'hypopg.dll')],'wrong staged target identity')
 head=git(root,'rev-parse','HEAD'); tree=git(root,'rev-parse','HEAD^{tree}')
 need(expected is None or expected==head,'event head differs from checkout')
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.f06-native-readback/v1' and d['repo']==REPO and d['repoId']==REPO_ID and
       d['private'] is True and d['purpose']==SCOPE and d['extension']==target,'wrong receipt identity')
 need(d['commit']==head and d['tree']==tree and d['workflowSHA256']==H((root/WF).read_bytes()) and d['manifestSHA256']==H((root/MAN).read_bytes())
      and d['planSHA256']==m['planSHA256'] and d['targetSetSHA256']==p['targetSetSHA256'],'receipt is not tied to exact commit/tree/workflow/target')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=900 and hashish(d['evidenceSHA256']),'missing source or stale receipt')
 need(d['hardStopApplies'] is True and num(d['budgetUSD'])==0 and num(d['r3PostedAddedBillUSD'])==0,'hard stop/zero-posted representative billing not confirmed')
 need(d['r3BillingState'] in {'FULLY_SETTLED_ZERO','ONLY_LINUX_1MIN_PENDING'},'unknown TimescaleDB billing state')
 reserve=check_prior(d['prior'],target,head)+check_failed(d['failedPgPartman'])+num(d['otherUnpostedReserveUSD'])
 if d['r3BillingState']=='ONLY_LINUX_1MIN_PENDING':reserve+=D('0.006')
 remaining=TARGETS.index(target)
 minimum=D('1.500')+sum(num(q['reserveRunUSD']) for q in m['targets'][remaining:])+reserve
 storage=(130-40*remaining)*1024*1024
 need(num(d['remainingIncludedUSD'])>=minimum,'insufficient live included compute after reserves: USD '+str(minimum))
 need(integer(d['freeStorageBytes'],storage,2**63-1) and d['linuxWindowsAllowed'] is True and integer(d['windowsConcurrencyAvailable'],2,1000),'need raw F06 remaining-batch capacity and 2 standard Windows slots')
 need(type(d['activeOrQueuedRuns']) is int and d['activeOrQueuedRuns']==0 and type(d['matchingRunCount']) is int and d['matchingRunCount']==0 and
      d['trustedSingleOperator'] is True and d['actionPolicyVerified'] is True,'active/duplicate run or runner policy not verified')
 return m,p,minimum,reserve
def actual_history(folder,prior,m):
 slots_seen=set()
 for z in prior:
  f=folder/(str(z['runId'])+'.json');need(H(f.read_bytes())==z['readbackSHA256'],'preceding raw report bytes changed')
  x=read(f)
  need(x['rawEvidenceAndOriginalsPassed'] is True and x['attempt']==1 and x['run']==z['runId'] and x['sourceHead']==z['head'] and
       len(x['slots'])==5 and x['releaseAuthorized'] is False,'preceding original inspection did not pass for exact Run')
  need({s['major'] for s in x['slots']}==set(MAJORS) and len({s['artifactId'] for s in x['slots']})==5,'wrong preceding PG/Actions artifact set')
  jobs={s['job']:s['seconds'] for s in x['reportedJobs']}
  need(set(jobs)=={'plan',*(f'Windows PG{n}' for n in MAJORS)} and len(x['reportedJobs'])==6 and
       jobs['plan']==z['linuxSeconds'] and [jobs[f'Windows PG{n}'] for n in MAJORS]==z['windowsSeconds'],
       'receipt durations differ from original reports')
  source=m['previousF05']['targets'] if z['extension'] in PRIOR_F05 else m['targets']
  entry=next(q for q in source if q['extension']==z['extension'])
  checks={k:v for k,v in entry['zipPayloadSHA256'].items() if k=='LICENSE' or k.startswith('LICENSES/')}
  for s in x['slots']:
   need(s['extension']==z['extension'] and s['publishable'] is False and integer(s['artifactId'],1,999999999999999) and
        s['artifactId'] not in slots_seen and all(hashish(s[k]) for k in ('rawTransportSHA256','zipSHA256','spdxSHA256','noticeSHA256','nativeSHA256')) and
        s['noticeHashes']==checks and s['noticeSHA256']==checks['LICENSE'] and s['nativeArchitecture']=='AMD64' and
        integer(s['rawTransportBytes'],1,LIMITS['artifactCapBytes']+262144) and integer(s['payloadBytes'],1,LIMITS['artifactCapBytes']),
        'preceding original digest, size, AMD64 or fixed notice hashes differ')
   slots_seen.add(s['artifactId'])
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
def verify_upstream(d,up):
 need(git(up,'rev-parse','HEAD')==d['upstream']['commit'],'wrong checked-out public upstream commit')
 for p,h in d['upstreamFilesSHA256'].items():raw(up,p,h)
 for f,z in d['sourceNoticeRanges'].items():
  b=(up/f).read_bytes()
  need(len(b)==z['sourceBytes'] and z['offset']==0 and
       H(b[z['offset']:z['offset']+z['excerptBytes']])==z['excerptSHA256']==d['zipPayloadSHA256'][z['zipPath']],
       'native license excerpt disagrees with upstream '+f)
def check_amd64_dll(b):
 # Static PE file checks. These do not replace load and function smoke.
 need(len(b)>=512 and b[:2]==b'MZ','missing PE DOS signature')
 ofs=struct.unpack_from('<I',b,60)[0]
 need(64<=ofs<=len(b)-26 and b[ofs:ofs+4]==b'PE\0\0','missing PE signature')
 machine,count,_,_,_,opt,flags=struct.unpack_from('<HHIIIHH',b,ofs+4)
 need(machine==0x8664 and 1<=count<=96 and flags&0x2000!=0,'not an AMD64 DLL')
 need(opt>=112 and ofs+24+opt+40*count<=len(b) and struct.unpack_from('<H',b,ofs+24)[0]==0x20b,'not a bounded PE32+ DLL')
def package(root,target,major,dist,env):
 m,d=declaration(root,target); sha=git(root,'rev-parse','HEAD')
 need(major in [x['major'] for x in d['rows']] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_EVENT_NAME']=='workflow_dispatch'
      and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64' and env['GITHUB_SHA']==sha and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'wrong private Windows package context')
 u=d['upstream']; row=next(x for x in d['rows'] if x['major']==major)
 z=dist/f"{target}-{u['ref']}-pg{major}-windows-x64.zip";s=z.with_suffix('.spdx.json');cs=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,cs} and all(x.is_file() and not x.is_symlink() and x.stat().st_size>0 for x in [z,s,cs]),'wrong output file set')
 size=sum(x.stat().st_size for x in (z,s,cs));need(size<=LIMITS['artifactCapBytes'],'payload exceeds 8 MiB')
 exact={x.name:H(x.read_bytes()) for x in (z,s)}
 need(sorted(cs.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'checksum mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','wrong SPDX')
 with zipfile.ZipFile(z) as f:
  a=f.infolist();names=[x.filename for x in a];want=set(d['zipPayloadSHA256'])|set(d['nativeEntries'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  need(set(names)==want and len(names)==len(want)==len({n.casefold() for n in names}) and sum(x.file_size for x in a)<=32*1024*1024,'unsafe or different exact package roster')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in a) and f.testzip() is None,'symlink or ZIP CRC failure')
  for n,h in d['zipPayloadSHA256'].items():need(H(f.read(n))==h,'ZIP original bytes: '+n)
  dll=f.read(d['nativeEntries'][0]);check_amd64_dll(dll)
  generated=d['generatedSQL']
  if generated is not None:
   q=f.read(generated['zipPath'])
   need((len(q),H(q))==(generated['windowsBytes'],generated['sha256']),'wrong Windows-generated installation SQL')
  chain=d['sqlInstallPath']
  if chain is not None:
   base=f'share/extension/{target}--{chain[0]}.sql'
   need(base in names and all(f'share/extension/{target}--{u0}--{u1}.sql' in names
        for u0,u1 in zip(chain,chain[1:])) and chain[-1]==d['sqlVersion'],'install SQL chain gap')
  ctrl=f.read(f'share/extension/{target}.control').decode('utf-8')
  need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",ctrl)==[d['sqlVersion']],'wrong SQL version in control')
  pi=json.loads(f.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':target,'platform':'windows','architecture':'x64'} and pi['upstream']==u and
       pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong package provenance identity')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='MSVC' and isinstance(pi['toolchain']['compilerVersion'],str) and re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,4}',pi['toolchain']['compilerVersion']),'wrong PG pin or native compiler metadata')
  run=pi['workflowRun'];need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF and
       run['url']==f"https://github.com/{REPO}/actions/runs/{run['id']}",'wrong package Run identity URL')
 return dict(extension=target,major=major,zip=z.name,zipSHA256=exact[z.name],spdxSHA256=exact[s.name],payloadBytes=size,bytes=z.stat().st_size,noticeSHA256=d['zipPayloadSHA256']['LICENSE'],noticeHashes={k:v for k,v in d['zipPayloadSHA256'].items() if k=='LICENSE' or k.startswith('LICENSES/')},nativeSHA256=H(dll),nativeArchitecture='AMD64',members=len(names),publishable=False)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path('.')); sub=a.add_subparsers(dest='op',required=True)
 for op in ['inputs','plan','capsule','package']:
  s=sub.add_parser(op);s.add_argument('--extension',choices=TARGETS,required=True)
  if op in ['inputs','plan']:s.add_argument('--manifest-sha',required=True)
  if op=='inputs':s.add_argument('--upstream',type=Path)
  if op=='plan':s.add_argument('--resolved',type=Path,required=True);s.add_argument('--output',type=Path,required=True)
  if op=='capsule':
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--prior-evidence-dir',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:verify_upstream(d,q.upstream)
  print('F06_NATIVE_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d,minimum,reserve=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.prior_evidence_dir,r['prior'],m);recover_history(q.prior_evidence_dir,r['failedPgPartman'])
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d,minimum,reserve=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  actual=matrix(d,q.resolved.read_text(encoding='utf-8-sig'))
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   for k,v in {'matrix':actual,'extension':q.extension,'upstream_repository':d['upstream']['repository'],'upstream_commit':d['upstream']['commit'],'version':d['upstream']['version'],'windows_timeout':d['windowsTimeoutMinutes']}.items():o.write(f'{k}={v}\n')
  print(json.dumps(dict(target=q.extension,pgMajors=[x['major'] for x in d['rows']],minLiveIncludedUSD=str(minimum),unpostedReserveUSD=str(reserve),receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
