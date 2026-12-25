#!/usr/bin/env python3
"""One private unsigned F01 target, with read-only offline preflight and exact package verification."""
import argparse,base64,datetime as dt,hashlib,json,os,re,subprocess,sys,zipfile
from decimal import Decimal
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
REPO='pgextwin/pgextwin-build-staging'
REPO_ID=1504524330
REF='refs/heads/rehearsal/f01-pg-statviz-v1'
ACTOR='ShutenOishi'
EXT='pg_statviz'
MAJORS=[15,16,17,18,19]
WF='.github/workflows/fleet-rehearsal.yml'
MAN='metadata/f01-pg-statviz.json'
SCOPE='PRIVATE_UNSIGNED_NOT_FOR_RELEASE'
CAPSULE_KEYS=set('schema checkedAt externalEvidenceSHA256 repo repoId private purpose extension commit tree workflowSHA256 manifestSHA256 planSHA256 targetSetSHA256 billingBudgetUSD hardStopApplies settledRepresentativeAddedBillUSD postedRepresentativeAddedBillUSD representativeBillingState representativePendingRunId remainingIncludedComputeUSD unpostedOtherUsageReserveUSD freeSharedStorageBytes standardWindowsAndLinuxAllowed windowsConcurrencyAvailable activeOrQueuedRuns matchingCandidateTargetRuns actionPinPolicyVerified approvedSingleOperator'.split())
def need(cond,message):
 if not cond:raise ValueError(message)
def raw(root,p,sha,label):
 data=(root/p).read_bytes()
 actual=H(data)
 need(actual==sha,f'{label}: {p} expected={sha} actual={actual}')
 return data
def git(root,*args):
 return subprocess.check_output(['git','-C',str(root),*args],text=True,timeout=10).strip()
def normal(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def pair_no_duplicates(p):
 d={}
 for k,v in p:
  need(k not in d,'duplicate JSON key '+k);d[k]=v
 return d
def js(p):return json.loads(p.read_bytes(),object_pairs_hook=pair_no_duplicates)
def money(value):
 need(isinstance(value,str) and re.fullmatch(r'(0|[1-9][0-9]{0,7})(\.[0-9]{1,3})?',value) is not None,'invalid USD field')
 return Decimal(value)
def declaration(root,expected=None):
 data=(root/MAN).read_bytes();digest=H(data)
 if expected is not None: need(expected==digest,'manifest SHA-256 mismatch')
 m=json.loads(data,object_pairs_hook=pair_no_duplicates)
 need(m['schema']=='pgextwin.f01-pg-statviz/v1' and m['scope']==SCOPE and m['repository']==REPO and m['repoId']==REPO_ID
      and m['ref']==REF and m['actor']==ACTOR and m['extension']==EXT,'wrong manifest identity')
 need(m['limits']=={'includedComputeReserveUSD':'0.766','hardMinimumIncludedUSD':'2.332','nonTaskCushionUSD':'1.500','sharedFreeStorageBytes':75*1024*1024,
                    'windowsTimeoutMinutes':12,'linuxTimeoutMinutes':10,'windowsParallel':2,'artifactLimitMiBPerSlot':5,'maxAgeSeconds':900},'wrong hard limits')
 need([x['major'] for x in m['rows']]==MAJORS,'wrong major set')
 need(m['planSHA256']=='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5' and
      m['targetSetSHA256']=='7489d14cb539908e3b21158d56da87bf7c302653736d50e283bd6a19b1aef89f','wrong accepted plan or target hash')
 for p,h in m['packagingFilesSHA256'].items(): raw(root,p,h,'packaging input SHA-256')
 recipe=js(root/'extensions/pg_statviz/extension.json')
 need(recipe['upstream']==m['upstream'] and recipe['postgresql']['majors']==MAJORS and recipe['build']=={'distribution':'sql-only'}
      and 'adapter' not in recipe and recipe['packaging']['sqlVersion']=='1.3' and recipe['license']['verifyAgainstUpstream'] is True
      and m['licenseFiles']==recipe['license']['files'],'recipe scope differs')
 need(len(m['upstreamFilesSHA256'])==23 and len(m['zipPayloadSHA256'])==24,'expected LICENSE, README, control and all 20 SQL files')
 return m
def capsule_bytes(token):
 need(isinstance(token,str) and len(token)<=4096 and re.fullmatch(r'[A-Za-z0-9_-]+',token) is not None,'malformed preflight capsule')
 try:b=base64.urlsafe_b64decode(token+'='*(-len(token)%4))
 except ValueError as e:raise ValueError('malformed preflight capsule') from e
 d=json.loads(b,object_pairs_hook=pair_no_duplicates)
 need(isinstance(d,dict) and set(d)==CAPSULE_KEYS and normal(d)==b,'preflight capsule is not exact canonical schema')
 return d
def preflight(root,receipt,now,expected_head=None):
 m=declaration(root)
 headline=git(root,'rev-parse','HEAD');tree=git(root,'rev-parse','HEAD^{tree}')
 need(expected_head is None or expected_head==headline,'event head differs from checked-out commit')
 d=receipt
 need(isinstance(d,dict) and set(d)==CAPSULE_KEYS,'invalid preflight fields')
 need(d['schema']=='pgextwin.f01-readback/v2' and d['repo']==REPO and d['repoId']==REPO_ID and d['private'] is True
      and d['extension']==EXT and d['purpose']==SCOPE,'wrong private readback scope')
 need(d['commit']==headline and d['tree']==tree and d['workflowSHA256']==H((root/WF).read_bytes()) and d['manifestSHA256']==H((root/MAN).read_bytes())
      and d['planSHA256']==m['planSHA256'] and d['targetSetSHA256']==m['targetSetSHA256'],'readback is not bound to fixed commit/tree/workflow/plan')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=900,'preflight stale or not timezone-aware')
 need(re.fullmatch('[a-f0-9]{64}',d['externalEvidenceSHA256']) is not None and d['externalEvidenceSHA256']!='0'*64,'missing digest of external readback evidence')
 need(d['hardStopApplies'] is True and money(d['billingBudgetUSD'])==0 and money(d['postedRepresentativeAddedBillUSD'])==0,'unverified $0 hard stop or posted representative charge')
 pending=money(d['unpostedOtherUsageReserveUSD'])
 state=d['representativeBillingState']
 if state=='FULLY_SETTLED':
  need(d['representativePendingRunId'] is None and money(d['settledRepresentativeAddedBillUSD'])==0,'fully settled representative bill must be $0')
 elif state=='R3_LINUX_ONE_MINUTE_PENDING':
  need(type(d['representativePendingRunId']) is int and d['representativePendingRunId']==50701136117
       and d['settledRepresentativeAddedBillUSD'] is None and pending>=Decimal('0.006'),'only known R3 Linux minute may remain unposted with $0.006 reserved')
 else:need(False,'unrecognized representative billing state')
 need(money(d['remainingIncludedComputeUSD'])>=max(Decimal('2.332'),Decimal('0.766')+Decimal('1.500')+pending),'included balance insufficient')
 need(type(d['freeSharedStorageBytes']) is int and d['freeSharedStorageBytes']>=75*1024*1024,'need unrounded shared free storage bytes >= 75 MiB')
 need(d['standardWindowsAndLinuxAllowed'] is True and type(d['windowsConcurrencyAvailable']) is int and d['windowsConcurrencyAvailable']>=2,'standard Linux/Windows and two concurrency slots required')
 need(type(d['activeOrQueuedRuns']) is int and d['activeOrQueuedRuns']==0 and type(d['matchingCandidateTargetRuns']) is int
      and d['matchingCandidateTargetRuns']==0 and d['approvedSingleOperator'] is True and d['actionPinPolicyVerified'] is True,'in-flight/duplicate or unverified runner policy')
 return m
def attest_readback_source(receipt,evidence):
 # A local hash binding, NOT a GitHub-signed billing proof.
 need(H(evidence.read_bytes())==receipt['externalEvidenceSHA256'],'evidence file SHA-256 mismatch')
def windows_context(env, *, local_test=False):
 need(env['GITHUB_REPOSITORY']==REPO and env['GITHUB_EVENT_NAME']=='workflow_dispatch' and env['GITHUB_REF']==REF
      and env['GITHUB_RUN_ATTEMPT']=='1' and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64','only exact nonpublishing Windows rehearsal context')
 if local_test:need(env['GITHUB_RUN_ID']=='1','fixed local fixture run ID')
 head=env['GITHUB_SHA'];need(re.fullmatch('[a-f0-9]{40}',head) is not None and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']) is not None,'bad head or run')
 return head
def resolver(m,text):
 d={}
 for line in text.splitlines():
  k,eq,v=line.partition('=')
  need(bool(eq) and k not in d and re.fullmatch('[a-z_]+',k),'ambiguous actual resolver output')
  d[k]=v
 need(d['extension_name']==EXT and d['upstream_host']=='github.com' and d['upstream_repository']==m['upstream']['repository'] and d['verify_upstream_license']=='true'
      and d['upstream_mode']=='uniform','resolver selected wrong extension/upstream')
 actual=json.loads(d['matrix'],object_pairs_hook=pair_no_duplicates)
 u=m['upstream']; fixed=[dict(row,upstreamCommit=u['commit'],upstreamRef=u['ref'],upstreamVersion=u['version'],licenseFiles=m['licenseFiles']) for row in m['rows']]
 need(actual=={'include':fixed},'wrong actual PG matrix, installer, port or upstream identity')
 return json.dumps(actual,separators=(',',':'))
def upstream(root,src):
 m=declaration(root)
 need(git(src,'rev-parse','HEAD')==m['upstream']['commit'],'upstream commit differs')
 for p,h in m['upstreamFilesSHA256'].items():raw(src,p,h,'upstream worktree SHA-256')
 return m
def package(root,major,dist,env):
 m=declaration(root);head=windows_context(env)
 need(head==git(root,'rev-parse','HEAD') and major in MAJORS,'wrong HEAD or major')
 z=dist/f'pg_statviz-v1.3-pg{major}-windows-x64.zip';s=z.with_suffix('.spdx.json');c=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,c} and all(p.is_file() and not p.is_symlink() and p.stat().st_size>0 for p in [z,s,c]),'unexpected artifact set')
 size=sum(p.stat().st_size for p in [z,s,c]);need(size<=5*1024*1024,'payload 5 MiB cap exceeded')
 pair={x.name:H(x.read_bytes()) for x in (z,s)}
 need(sorted(c.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in pair.items()),'inner checksum differs')
 need(js(s)['spdxVersion']=='SPDX-2.3','SPDX version mismatch')
 with zipfile.ZipFile(z) as archive:
  i=archive.infolist(); names=[x.filename for x in i]
  need(len(names)==len({n.casefold() for n in names})==26 and sum(x.file_size for x in i)<=32*1024*1024 and
       set(names)==set(m['zipPayloadSHA256'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'},'not exact 26 safe SQL-only payload entries')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in i) and archive.testzip() is None,'bad ZIP member or CRC')
  for p,h in m['zipPayloadSHA256'].items():need(H(archive.read(p))==h,'ZIP original bytes: '+p)
  control=archive.read('share/extension/pg_statviz.control').decode('utf-8')
  need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",control)==['1.3'],'control default version differs')
  pi=json.loads(archive.read('PACKAGE-INFO.json'),object_pairs_hook=pair_no_duplicates); row=m['rows'][MAJORS.index(major)]; run=pi['workflowRun']
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':EXT,'platform':'windows','architecture':'x64'}
       and pi['upstream']==m['upstream'] and pi['source']=={'packagingRepository':REPO,'packagingCommit':head}
       and pi['buildInfrastructure']=={'repository':REPO,'commit':head,'workflow':WF},'wrong exact package source/metadata')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='not-applicable' and pi['toolchain']['compilerVersion'] is None,'wrong PostgreSQL install or apparent native build')
  need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF,'wrong Run/attempt')
 return dict(extension=EXT,major=major,zip=z.name,zipSHA256=pair[z.name],spdxSHA256=pair[s.name],bytes=z.stat().st_size,
             payloadBytes=size,noticeSHA256=m['zipPayloadSHA256']['LICENSE'],nativeFiles=0,sqlFiles=20,members=len(names),publishable=False)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=Path('.'));sub=p.add_subparsers(dest='job',required=True)
 a=sub.add_parser('plan');a.add_argument('--resolved',type=Path,required=True);a.add_argument('--output',type=Path,required=True)
 a=sub.add_parser('inputs');a.add_argument('--manifest-sha',required=True);a.add_argument('--upstream',type=Path)
 a=sub.add_parser('capsule');a.add_argument('--receipt',type=Path,required=True);a.add_argument('--evidence',type=Path,required=True)
 a=sub.add_parser('package');a.add_argument('--major',type=int,required=True);a.add_argument('--dist',type=Path,required=True)
 x=p.parse_args();root=x.root.resolve();env=os.environ
 if x.job=='capsule':
  d=js(x.receipt);attest_readback_source(d,x.evidence)
  preflight(root,d,dt.datetime.now(dt.timezone.utc))
  print(base64.urlsafe_b64encode(normal(d)).decode('ascii').rstrip('='))
 elif x.job=='inputs':
  declaration(root,x.manifest_sha)
  if x.upstream:upstream(root,x.upstream)
  print('PRE_F01_INPUTS_OK')
 elif x.job=='plan':
  d=capsule_bytes(env['PREFLIGHT_CAPSULE'])
  m=preflight(root,d,dt.datetime.now(dt.timezone.utc),env['GITHUB_SHA'])
  matrix=resolver(m,x.resolved.read_text(encoding='utf-8-sig'))
  with x.output.open('a',encoding='utf-8',newline='\n') as o:o.write('matrix='+matrix+'\n')
  print(json.dumps({'scope':SCOPE,'pgMajors':MAJORS,'readbackSHA256':H(normal(d)),'externalEvidenceSHA256':d['externalEvidenceSHA256']}))
 else:
  print(json.dumps(package(root,x.major,x.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
