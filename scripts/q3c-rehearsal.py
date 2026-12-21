#!/usr/bin/env python3
"""Fixed one-extension Public runner cohort. Original-source and ZIP checks; no publish."""
import argparse,base64,datetime as dt,hashlib,json,os,re,stat,struct,subprocess,sys,zipfile
from pathlib import Path,PurePosixPath
REPO='pgextwin/pgextwin-build-staging'; RID=1504524330; ACTOR='ShutenOishi'
REF='refs/heads/rehearsal/q3c-2.0.6-windows-v2'; WF='.github/workflows/fleet-rehearsal.yml'
MAN='metadata/q3c-rehearsal.json'; TARGET='q3c'; UP={'repository':'segasai/q3c','ref':'v2.0.6','version':'2.0.6','commit':'36a237667878cb8e8ece5fe98cc0d703cb056a28'}
TREE='04c027b97ee3b8e127907435ed712f69b486401c'; SQLVER='2.0.6'; MAJORS=(15,16,17,18,19)
CAP=8*1024**2; POLICY='PUBLIC_STAGING_UNSIGNED_NOT_FOR_RELEASE'; AGE=900
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private visibility purpose commit tree workflowSHA256 manifestSHA256 activeOrQueuedRuns matchingRunCount actionPolicyVerified standardGitHubHostedOnly noCustomSecretVariablesEnvironments noPaidFeatures budgetNoExtraChargeConfirmed'.split())
def H(b):return hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def strict(pairs):
 out={}
 for k,v in pairs:need(k not in out,'duplicate key '+k);out[k]=v
 return out
def read(p):return json.loads(p.read_bytes(),object_pairs_hook=strict)
def canonical(d):return json.dumps(d,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
def git(root,*a):return subprocess.check_output(['git','-C',str(root),*a],timeout=20)
def info(root,*a):return git(root,*a).decode().strip()
def safe_file(r,n):
 p=PurePosixPath(n);need(not p.is_absolute() and '..' not in p.parts and '\\' not in n and len(p.parts)>0,'unsafe file path')
 for i,x in enumerate(p.parts):
  r=r/x; d=r.lstat()
  need((stat.S_ISDIR(d.st_mode) if i+1<len(p.parts) else stat.S_ISREG(d.st_mode))
       and not getattr(d,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',1024),'unexpected source link or file type')
 return r
def declared(r,pin=None):
 b=(r/MAN).read_bytes()
 if pin:need(H(b)==pin,f'different cohort manifest: {MAN} expected {pin}, got {H(b)}')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.q3c-rehearsal/v1' and m['upstream']==UP and m['upstreamTree']==TREE
  and tuple(m['majors'])==MAJORS and m['sqlVersion']==SQLVER and m['releaseAuthorized'] is False
  and m['ref']==REF and m['repositoryId']==RID and m['capBytes']==CAP,'wrong fixed cohort declaration')
 for n,h in m['packagingSHA256'].items():
  actual=H(safe_file(r,n).read_bytes());need(actual==h,f'packaging SHA differs: {n} expected {h}, got {actual}')
 d=read(r/'extensions/q3c/extension.json')
 need(d['upstream']==UP and tuple(d['postgresql']['majors'])==MAJORS and d['packaging']['sqlVersion']==SQLVER and
  d['license']['verifyAgainstUpstream'] is True,'q3c recipe identity differs')
 return m,d
def source(root,m):
 root=root.resolve()
 need(info(root,'rev-parse','HEAD')==UP['commit'] and info(root,'rev-parse','HEAD^{tree}')==TREE
  and not git(root,'status','--porcelain=v1','-z','--untracked-files=all','--ignored=matching'),'dirty or wrong upstream checkout')
 roster=git(root,'ls-tree','-r','-z','HEAD').split(b'\0')
 names=[]
 for row in roster:
  if not row:continue
  a,n=row.split(b'\t',1)
  need(a.startswith((b'100644 blob ',b'100755 blob ')),'unexpected upstream submodule or symlink')
  names.append(n.decode('utf-8'))
 need(set(names)==set(m['upstreamFilesSHA256']) and len(names)==len(set(names)),'upstream exact file set changed')
 for n,h in m['upstreamFilesSHA256'].items():need(H(safe_file(root,n).read_bytes())==h,'upstream original bytes differ: '+n)
def verify_pinned_checkout(r,m):
 # Git blob identities do not depend on Windows platform transformations.
 # Compare every committed byte relevant to build, install and proof.
 roster=sorted(set(m['packagingSHA256'])|{'.gitattributes',MAN,WF})
 for n in roster:
  b=git(r,'cat-file','blob','HEAD:'+n)
  got=H(safe_file(r,n).read_bytes())
  need(H(b)==got,f'checkout bytes differ: {n}; expected {H(b)}, got {got}')
 print('Q3C_LITERAL_CHECKOUT_OK paths='+str(len(roster)))

def hashish(x):return isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x)) and x!='0'*64
def readback(r,q,expected=None):
 head=info(r,'rev-parse','HEAD')
 now=dt.datetime.now(dt.timezone.utc)
 need(type(q) is dict and set(q)==KEYS and q['schema']=='pgextwin.q3c-standard-public-readback/v1','invalid public readback schema')
 need((q['repo'],q['repoId'],q['visibility'],q['purpose'])==(REPO,RID,'public',POLICY) and q['private'] is False,'wrong Public repository')
 need((expected is None or expected==head) and (q['commit'],q['tree'],q['manifestSHA256'],q['workflowSHA256'])==
      (head,info(r,'rev-parse','HEAD^{tree}'),H((r/MAN).read_bytes()),H((r/WF).read_bytes())),'different pinned head/tree/manifest/workflow')
 age=dt.datetime.fromisoformat(q['checkedAt'].replace('Z','+00:00'))
 need(age.tzinfo is not None and 0<=(now-age).total_seconds()<=AGE and hashish(q['evidenceSHA256']),'stale or missing readback')
 need(all(type(q[k]) is int and q[k]==0 for k in ('activeOrQueuedRuns','matchingRunCount')) and all(q[k] is True for k in
 ('actionPolicyVerified','standardGitHubHostedOnly','noCustomSecretVariablesEnvironments','noPaidFeatures','budgetNoExtraChargeConfirmed')),'duplicate or active Run, paid feature, or Public standard policy not verified')
def decode(s):
 need(s and len(s)<=9000 and re.fullmatch('[a-zA-Z0-9_-]+',s),'invalid readback capsule')
 b=base64.urlsafe_b64decode(s+'='*(-len(s)%4));q=json.loads(b,object_pairs_hook=strict)
 need(b==canonical(q),'noncanonical readback capsule')
 return q
def matrix(m,d,data):
 q={}
 for l in data.splitlines():
  k,eq,v=l.partition('=');need(eq and k not in q,'invalid actual resolver output');q[k]=v
 need((q['extension_name'],q['upstream_host'],q['upstream_repository'],q['upstream_mode'],q['license_mode'],q['verify_upstream_license'])
      ==('q3c','github.com',UP['repository'],'uniform','uniform','true'),'unexpected route or notices')
 got=json.loads(q['matrix'],object_pairs_hook=strict)
 need(got=={'include':m['matrix']},'upstream or PG installer diverged from declared slots')
 return [dict(r,extension=TARGET,upstreamRepository=UP['repository']) for r in got['include']]
def actionctx(r,e,window=False):
 need(e.get('GITHUB_SERVER_URL')=='https://github.com' and e.get('GITHUB_REPOSITORY')==REPO and e.get('GITHUB_REPOSITORY_ID')==str(RID)
  and e.get('GITHUB_REF')==REF and e.get('GITHUB_SHA')==info(r,'rev-parse','HEAD') and e.get('GITHUB_ACTOR')==ACTOR
  and e.get('GITHUB_RUN_ATTEMPT')=='1' and e.get('GITHUB_EVENT_NAME')=='workflow_dispatch'
  and bool(re.fullmatch('[1-9][0-9]{0,12}',e.get('GITHUB_RUN_ID',''))),'wrong pinned Public only-run context')
 need(e.get('RUNNER_ENVIRONMENT')=='github-hosted' and e.get('RUNNER_ARCH')=='X64' and
  e.get('RUNNER_OS')==('Windows' if window else 'Linux'),'not the approved standard GitHub-hosted runner')
def check_amd64_dll(b,client=False):
 # Static PE file checks. These do not replace load and function smoke.
 need(len(b)>=512 and b[:2]==b'MZ','missing PE DOS signature')
 ofs=struct.unpack_from('<I',b,60)[0]
 need(64<=ofs<=len(b)-26 and b[ofs:ofs+4]==b'PE\0\0','missing PE signature')
 machine,count,_,_,_,opt,flags=struct.unpack_from('<HHIIIHH',b,ofs+4)
 need(machine==0x8664 and 1<=count<=96 and bool(flags&0x2000)==(not client) and flags&2,'not an AMD64 PE of the expected DLL or client executable kind')
 need(opt>=112 and ofs+24+opt+40*count<=len(b) and struct.unpack_from('<H',b,ofs+24)[0]==0x20b,'not a bounded PE32+ DLL')
def check_windows_imports(b,target,client=False):
 # Inspect actual Microsoft PE32+ normal import descriptors, not wrapper filenames or declared dependencies.
 ofs=struct.unpack_from('<I',b,60)[0]
 count=struct.unpack_from('<H',b,ofs+6)[0]; opt=struct.unpack_from('<H',b,ofs+20)[0]
 o=ofs+24
 need(opt>=232 and struct.unpack_from('<I',b,o+108)[0]>=14,'missing PE import directories')
 delay=struct.unpack_from('<II',b,o+112+13*8)
 need(delay==(0,0),'unexpected delay-load dependency table')
 rva,size=struct.unpack_from('<II',b,o+112+8)
 need(rva>0 and 20<=size<=32768,'invalid PE import table')
 sec=[]
 for j in range(count):
  q=o+opt+40*j
  v,va,raw,off=struct.unpack_from('<IIII',b,q+8)
  need(not raw or (off>0 and off+raw<=len(b)),'invalid PE section bounds')
  if raw:sec.append((va,raw,off))
 def at(v,n):
  loc=[(p+v-va,m-(v-va)) for va,m,p in sec if va<=v and v-va+n<=m]
  need(len(loc)==1,'PE import RVA escaped its unique raw section')
  return loc[0]
 p,_=at(rva,size);names=[];stop=False
 for j in range(min(size//20,129)):
  ent=struct.unpack_from('<IIIII',b,p+j*20)
  if ent==(0,0,0,0,0):stop=True;break
  k,rem=at(ent[3],1); end=b.find(b'\0',k,k+min(rem,121))
  need(end>k and re.fullmatch(rb'[A-Za-z0-9_.-]+\.(?:[Dd][Ll][Ll]|[Ee][Xx][Ee])',b[k:end]),'invalid PE import DLL name')
  names.append(b[k:end].decode('ascii').lower())
 need(stop and names and len(set(names))==len(names),'invalid PE import membership')
 standard={'postgres.exe','postgres.dll','kernel32.dll','kernelbase.dll','ucrtbase.dll','msvcrt.dll','msvcp140.dll',
  'vcruntime140.dll','vcruntime140_1.dll','vcruntime140_threads.dll','advapi32.dll','bcrypt.dll','bcryptprimitives.dll',
  'crypt32.dll','dnsapi.dll','iphlpapi.dll','normaliz.dll','ncrypt.dll','ntdll.dll','ole32.dll','oleaut32.dll','rpcrt4.dll',
  'secur32.dll','sspicli.dll','shell32.dll','shlwapi.dll','user32.dll','version.dll','ws2_32.dll','wldap32.dll'}
 if target in ('pglogical','pldebugger'):
  standard.update({'libpq.dll','libintl.dll','libintl-8.dll','libintl-9.dll','pglogical.dll'})
 need(all(n in standard or re.fullmatch(r'api-ms-win-(?:crt|core)-[a-z0-9-]+\.dll',n) or (target in ('pglogical','pldebugger') and re.fullmatch(r'icu(?:uc|dt|in|io)\d{1,3}\.dll',n)) for n in names),'unreviewed third-party PE import: '+','.join(n for n in names if n not in standard))
 need(not client or not set(names)&{'postgres.exe','postgres.dll'},'standalone subscriber unexpectedly imports PostgreSQL backend')
 return sorted(names)
def package(r,pg,dist,e):
 from importlib.util import spec_from_file_location,module_from_spec
 s=spec_from_file_location('q3c_sources', r/'scripts/q3c-corresponding-source.py'); sources=module_from_spec(s);s.loader.exec_module(sources)
 m,d=declared(r);actionctx(r,e,True); need(pg in MAJORS,'outside Windows rehearsal PG set')
 row=next(x for x in m['matrix'] if x['major']==pg)
 z=dist/f'q3c-v2.0.6-pg{pg}-windows-x64.zip'; s=z.with_suffix('.spdx.json'); sums=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,sums} and all(p.is_file() and not p.is_symlink() and p.stat().st_size for p in (z,s,sums)),'wrong ZIP/SPDX/sums file set')
 need(sum(x.stat().st_size for x in (z,s,sums))<=CAP,'artifact payload limit exceeded')
 exact={p.name:H(p.read_bytes()) for p in (z,s)}
 need(sorted(sums.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'SHA256SUMS mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','unexpected SPDX version')
 with zipfile.ZipFile(z) as a:
  mem=a.infolist(); n={x.filename for x in mem}
  want=set(m['zipStaticSHA256'])|{'lib/q3c.dll','PACKAGE-INFO.json','PACKAGE-INFO.txt','SOURCES/q3c-2.0.6-corresponding-source.zip'}
  need(n==want and len(n)==len(mem)==len({p.casefold() for p in n}) and sum(x.file_size for x in mem)<=16*1024*1024
   and all(not x.is_dir() and not x.flag_bits&1 and (x.external_attr>>16)&0o170000!=0o120000 for x in mem)
   and a.testzip() is None,'wrong ZIP roster or type')
  for p,h in m['zipStaticSHA256'].items():need(H(a.read(p))==h,'ZIP original bytes differ: '+p)
  sourceBytes=a.read('SOURCES/q3c-2.0.6-corresponding-source.zip'); sources.verify(r,m,sourceBytes)
  dll=a.read('lib/q3c.dll');check_amd64_dll(dll);imp=check_windows_imports(dll,TARGET)
  j=json.loads(a.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(j['schemaVersion']==1 and j['buildMode']=='normal' and j['package']=={'name':TARGET,'platform':'windows','architecture':'x64'}
   and j['upstream']==UP and j['source']=={'packagingRepository':REPO,'packagingCommit':e['GITHUB_SHA']} and
   j['buildInfrastructure']=={'repository':REPO,'commit':e['GITHUB_SHA'],'workflow':WF},'wrong package source/provenance')
  need(j['postgresql']=={'major':pg,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey',
    'package':row['chocolateyPackage'],'packageVersion':row['chocolateyVersion']}} and j['toolchain']['compiler']=='MSVC'
    and re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,4}',j['toolchain']['compilerVersion']),'wrong compiler or PostgreSQL input')
  wr=j['workflowRun'];need(wr['id']==int(e['GITHUB_RUN_ID']) and wr['attempt']==1 and wr['event']=='workflow_dispatch' and wr['ref']==REF
    and wr['url']==f"https://github.com/{REPO}/actions/runs/{wr['id']}",'wrong baked-in GitHub run context')
 return dict(pgMajor=pg,version=UP['version'],sqlVersion=SQLVER,zip=z.name,zipSHA256=exact[z.name],zipBytes=z.stat().st_size,
  spdxSHA256=exact[s.name],nativeSHA256=H(dll),nativeImports=imp,originalLicenseSHA256=m['zipStaticSHA256']['LICENSE'],
  correspondingSourceSHA256=H(sourceBytes),correspondingSourceOriginals=len(m['upstreamFilesSHA256']),originalByteChecks=len(m['zipStaticSHA256']),members=len(want),publishable=False)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',default='.',type=Path)
 sub=a.add_subparsers(dest='op',required=True)
 for n in ('inputs','capsule','plan','package'):
  q=sub.add_parser(n)
  if n in ('inputs','plan'):q.add_argument('--manifest-sha',required=True)
  if n=='inputs':
   q.add_argument('--upstream',type=Path);q.add_argument('--require-pinned-checkout',action='store_true')
  if n=='capsule':
   q.add_argument('--receipt',type=Path,required=True);q.add_argument('--evidence',type=Path,required=True)
  if n=='plan':
   q.add_argument('--resolved',type=Path,required=True);q.add_argument('--output',type=Path,required=True)
  if n=='package':q.add_argument('--major',type=int,required=True);q.add_argument('--dist',type=Path,required=True)
 x=a.parse_args(); root=x.root.resolve();e=os.environ
 if x.op=='inputs':
  m,_=declared(root,x.manifest_sha)
  if x.require_pinned_checkout:verify_pinned_checkout(root,m)
  if x.upstream:source(x.upstream,m)
  print('Q3C_PINNED_INPUTS_OK')
 elif x.op=='capsule':
  declared(root);q=read(x.receipt);readback(root,q)
  need(H(x.evidence.read_bytes())==q['evidenceSHA256'],'user-observed readback file digest differs')
  print(base64.urlsafe_b64encode(canonical(q)).decode().rstrip('='))
 elif x.op=='plan':
  m,d=declared(root,x.manifest_sha);actionctx(root,e);q=decode(e.get('PREFLIGHT_CAPSULE'));readback(root,q,e['GITHUB_SHA'])
  out=matrix(m,d,x.resolved.read_text(encoding='utf-8-sig'))
  with x.output.open('a',encoding='utf-8',newline='\n') as f:f.write('matrix='+json.dumps(dict(include=out),separators=(',',':'))+'\n')
  print('Q3C_PLAN_OK windows=5 publishable=false')
 else:print(json.dumps(package(root,x.major,x.dist,e),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (ValueError,TypeError,KeyError,IndexError,OSError,struct.error,subprocess.SubprocessError,zipfile.BadZipFile) as ex:sys.exit('DENIED: '+str(ex))
