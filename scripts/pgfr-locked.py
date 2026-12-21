#!/usr/bin/env python3
"""Private pgfr rehearsals using one immutable same-PG native dependency."""
import argparse,base64,importlib.util,datetime as dt,hashlib,json,os,re,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/pgfr-locked-v1'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/pgfr-locked.json'
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE'
spec=importlib.util.spec_from_file_location('cron_source',Path(__file__).with_name('pgfr-cron-input.py'))
cron=importlib.util.module_from_spec(spec);spec.loader.exec_module(cron)
TARGETS=('pgfr_record','pgfr_analyze')
MAJORS=(15,16,17,18)
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
ACTOR='ShutenOishi'
LIMITS=dict(linuxTimeoutMin=10,windowsTimeoutMin=12,windowsParallel=2,artifactCapBytes=5242880,flightRecorderFirstStorageBytes=94371840,perRunReserveUSD='0.626',allRunReserveUSD='1.252',unallocatedCushionUSD='1.500',maxEvidenceAgeSeconds=900)
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private purpose commit tree workflowSHA256 manifestSHA256 planSHA256 targetSetSHA256 dependencyLockSHA256 extension hardStopApplies budgetUSD remainingIncludedUSD freeStorageBytes linuxWindowsAllowed windowsConcurrencyAvailable activeOrQueuedRuns matchingRunCount trustedSingleOperator actionPolicyVerified otherUnpostedReserveUSD r3BillingState r3PostedAddedBillUSD prior'.split())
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
 if sha is not None:need(H(b)==sha,'wrong exact pgfr manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.pgfr-locked/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and m['limits']==LIMITS,'wrong pgfr matrix or bounds')
 need(target in TARGETS,'only bounded pgfr targets are allowed')
 d=next(x for x in m['targets'] if x['extension']==target)
 wanted=MAJORS
 need(tuple(x['major'] for x in d['rows'])==wanted,'wrong PG set')
 for p,h in {**m['sharedPackagingFilesSHA256'],**d['packagingFilesSHA256']}.items():raw(root,p,h)
 c=read(root/f'extensions/{target}/extension.json')
 need(c['build']=={'distribution':'sql-only'} and c['upstream']==d['upstream'] and tuple(c['postgresql']['majors'])==wanted and
     c['license']=={'verifyAgainstUpstream':True,'files':d['licenseFiles']},'wrong exact SQL-only recipe or notice inputs')
 return m,d
def parse_capsule(tok):
 need(isinstance(tok,str) and 0<len(tok)<=10000 and re.fullmatch(r'[a-zA-Z0-9_-]+',tok),'malformed capsule')
 b=base64.urlsafe_b64decode(tok+'='*(-len(tok)%4)); r=json.loads(b,object_pairs_hook=strict)
 need(isinstance(r,dict) and set(r)==KEYS and b==normal(r),'receipt schema/encoding mismatch')
 return r
def check_prior(prior,target,head):
 targets=('pg_cron',)+TARGETS[:TARGETS.index(target)]
 need(isinstance(prior,list) and len(prior)==len(targets),'missing earlier real artifact/inspection evidence')
 ids=[]; reserve=D('0')
 for z,n in zip(prior,targets,strict=True):
  need(isinstance(z,dict) and set(z)==PRIOR and z['extension']==n and type(z['attempt']) is int and z['attempt']==1 and integer(z['runId'],1,999999999999999)
       and z['originalsPassed'] is True and z['noticeAndHashesPassed'] is True and hashish(z['readbackSHA256']) and num(z['postedAddedBillUSD'])==0,
       'earlier Run scope, evidence or posted usage differs')
  modes=(5,2820) if n=='pg_cron' else (4,840)
  need(isinstance(z['windowsSeconds'],list) and len(z['windowsSeconds'])==modes[0] and all(integer(x,1,modes[1]) for x in z['windowsSeconds'])
      and integer(z['linuxSeconds'],1,660) and type(z['billSettled']) is bool,'incomplete previous job durations')
  if n=='pg_cron':need(z['runId']==cron.RUN and z['head']==cron.HEAD,'wrong original pg_cron previous-run identity')
  else:need(z['head']==head,'previous pgfr_record did not run this exact candidate')
  ids.append(z['runId'])
  if not z['billSettled']:
   up=lambda n:(n+59)//60
   gross=D('0.010')*sum(up(x) for x in z['windowsSeconds'])+D('0.006')*up(z['linuxSeconds'])
   reserve+=max(D('0.186'),gross) if n=='pg_cron' else gross
 need(len(set(ids))==len(ids),'duplicate prior run')
 return reserve
def preflight(root,target,d,now,expected=None):
 m,p=declaration(root,target)
 need(p['state']=='LOCKED_SAME_PG_F04_ORIGINAL' and m['dependency']['lockSHA256']==cron.LOCK,'wrong private dependency lock state')
 head=git(root,'rev-parse','HEAD'); tree=git(root,'rev-parse','HEAD^{tree}')
 need(expected is None or expected==head,'event head differs from checkout')
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.pgfr-locked-readback/v1' and d['repo']==REPO and d['repoId']==REPO_ID and
       d['private'] is True and d['purpose']==SCOPE and d['extension']==target,'wrong receipt identity')
 need(d['commit']==head and d['tree']==tree and d['workflowSHA256']==H((root/WF).read_bytes()) and d['manifestSHA256']==H((root/MAN).read_bytes())
      and d['planSHA256']==m['planSHA256'] and d['targetSetSHA256']==p['targetSetSHA256'] and d['dependencyLockSHA256']==cron.LOCK,'receipt is not tied to exact commit/tree/workflow/target')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=900 and hashish(d['evidenceSHA256']),'missing source or stale receipt')
 need(d['hardStopApplies'] is True and num(d['budgetUSD'])==0 and num(d['r3PostedAddedBillUSD'])==0,'hard stop/zero-posted representative billing not confirmed')
 need(d['r3BillingState'] in {'FULLY_SETTLED_ZERO','ONLY_LINUX_1MIN_PENDING'},'unknown TimescaleDB billing state')
 reserve=check_prior(d['prior'],target,head)+num(d['otherUnpostedReserveUSD'])
 if d['r3BillingState']=='ONLY_LINUX_1MIN_PENDING':reserve+=D('0.006')
 remaining=TARGETS.index(target)
 minimum=D('2.752')-D('0.626')*remaining+reserve
 storage=(90-20*remaining)*1024*1024
 need(num(d['remainingIncludedUSD'])>=minimum,'insufficient live included compute after reserves: USD '+str(minimum))
 need(integer(d['freeStorageBytes'],storage,2**63-1) and d['linuxWindowsAllowed'] is True and integer(d['windowsConcurrencyAvailable'],2,1000),'need raw pgfr remaining-batch capacity and 2 standard Windows slots')
 need(type(d['activeOrQueuedRuns']) is int and d['activeOrQueuedRuns']==0 and type(d['matchingRunCount']) is int and d['matchingRunCount']==0 and
      d['trustedSingleOperator'] is True and d['actionPolicyVerified'] is True,'active/duplicate run or runner policy not verified')
 return m,p,minimum,reserve
def actual_history(folder,prior,dep,lock):
 for z in prior:
  f=folder/(str(z['runId'])+'.json');need(H(f.read_bytes())==z['readbackSHA256'],'earlier originals report hash mismatch')
  x=read(f)
  majors=(15,16,17,18,19) if z['extension']=='pg_cron' else MAJORS
  need(x['rawEvidenceAndOriginalsPassed'] is True and x['attempt']==1 and x['run']==z['runId'] and x['sourceHead']==z['head'] and len(x['slots'])==len(majors)
       and {s['major'] for s in x['slots']}==set(majors) and len({s['artifactId'] for s in x['slots']})==len(majors),'earlier raw-gated result does not match')
  jobs={s['job']:s['seconds'] for s in x['reportedJobs']}
  need(jobs['plan']==z['linuxSeconds'] and [jobs[f'Windows PG{n}'] for n in majors]==z['windowsSeconds'],'earlier job timing differs')
  for s in x['slots']:
   need(s['extension']==z['extension'] and s['publishable'] is False and all(hashish(s[k]) for k in ('rawTransportSHA256','zipSHA256','spdxSHA256','noticeSHA256')),'earlier report missing raw digest')
   q=next(q for q in lock['records'] if q['pgMajor']==s['major'])
   if z['extension']=='pg_cron':
    need((s['artifactId'],s['rawTransportSHA256'],s['rawTransportBytes'],s['zipSHA256'],s['bytes'],s['spdxSHA256'],s['nativeSHA256'],s['noticeHashes'])==
        (q['artifactId'],q['artifactOuterSHA256'],q['artifactOuterBytes'],q['originalZipSHA256'],q['originalZipBytes'],q['spdxSHA256'],q['dllSHA256'],q['noticeSHA256']),
        'earlier pg_cron raw report differs from original dependency lock')
   else:
    need(s['dependencyEvidence']==cron.expected_evidence(dep,q),'earlier pgfr_record did not inspect the same per-PG locked dependency')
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
def package(root,target,major,dist,env):
 m,d=declaration(root,target); sha=git(root,'rev-parse','HEAD')
 need(major in [x['major'] for x in d['rows']] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_EVENT_NAME']=='workflow_dispatch'
      and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64' and env['GITHUB_SHA']==sha and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'wrong private Windows package context')
 u=d['upstream']; row=next(x for x in d['rows'] if x['major']==major)
 z=dist/f"{target}-{u['ref']}-pg{major}-windows-x64.zip";s=z.with_suffix('.spdx.json');cs=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,cs} and all(x.is_file() and not x.is_symlink() and x.stat().st_size>0 for x in [z,s,cs]),'wrong output file set')
 size=sum(x.stat().st_size for x in (z,s,cs));need(size<=LIMITS['artifactCapBytes'],'payload exceeds 5 MiB')
 exact={x.name:H(x.read_bytes()) for x in (z,s)}
 need(sorted(cs.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'checksum mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','wrong SPDX')
 with zipfile.ZipFile(z) as f:
  a=f.infolist();names=[x.filename for x in a];want=set(d['zipPayloadSHA256'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  need(set(names)==want and len(names)==len(want)==len({n.casefold() for n in names}) and sum(x.file_size for x in a)<=32*1024*1024,'unsafe or different exact package roster')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in a) and f.testzip() is None,'symlink or ZIP CRC failure')
  for n,h in d['zipPayloadSHA256'].items():need(H(f.read(n))==h,'ZIP original bytes: '+n)
  ctrl=f.read(f'share/extension/{target}.control').decode('utf-8')
  need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",ctrl)==[d['sqlVersion']],'wrong SQL version in control')
  pi=json.loads(f.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':target,'platform':'windows','architecture':'x64'} and pi['upstream']==u and
       pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong package provenance identity')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='not-applicable' and pi['toolchain']['compilerVersion'] is None,'wrong PG pin or native compiler')
  run=pi['workflowRun'];need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF,'wrong package Run identity')
 return dict(extension=target,major=major,zip=z.name,zipSHA256=exact[z.name],spdxSHA256=exact[s.name],payloadBytes=size,bytes=z.stat().st_size,noticeSHA256=d['zipPayloadSHA256']['LICENSE'],noticeHashes={k:v for k,v in d['zipPayloadSHA256'].items() if k in {'LICENSE','NOTICE'}},members=len(names),publishable=False)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path('.')); sub=a.add_subparsers(dest='op',required=True)
 for op in ['inputs','plan','capsule','package']:
  s=sub.add_parser(op);s.add_argument('--extension',choices=TARGETS,required=True)
  if op in ['inputs','plan']:s.add_argument('--manifest-sha',required=True)
  if op=='inputs':s.add_argument('--upstream',type=Path)
  if op=='plan':s.add_argument('--resolved',type=Path,required=True);s.add_argument('--output',type=Path,required=True)
  if op=='capsule':
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--prior-evidence-dir',type=Path,required=True);s.add_argument('--cron-lock',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:verify_upstream(d,q.upstream)
  print('PGFR_LOCKED_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d,minimum,reserve=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.prior_evidence_dir,r['prior'],m['dependency'],cron.check_lock(q.cron_lock.read_bytes(),m['dependency']))
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d,minimum,reserve=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  cron.check_lock(cron.strict_b64(env['PG_CRON_ORIGINAL_LOCK']),m['dependency'])
  actual=matrix(d,q.resolved.read_text(encoding='utf-8-sig'))
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   for k,v in {'matrix':actual,'extension':q.extension,'upstream_repository':d['upstream']['repository'],'upstream_commit':d['upstream']['commit'],'version':d['upstream']['version']}.items():o.write(f'{k}={v}\n')
  print(json.dumps(dict(target=q.extension,pgMajors=[x['major'] for x in d['rows']],minLiveIncludedUSD=str(minimum),unpostedReserveUSD=str(reserve),receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
