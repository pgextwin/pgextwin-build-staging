#!/usr/bin/env python3
"""Public F14 standard hosted unsigned rehearsals; one target only; never publication authorization."""
import stat,argparse,base64,datetime as dt,hashlib,json,os,re,struct,subprocess,sys,zipfile
from decimal import Decimal as D
from pathlib import Path
REPO='pgextwin/pgextwin-build-staging'; REPO_ID=1504524330
REF='refs/heads/rehearsal/f14-http-pg16-recovery-v1'; WF='.github/workflows/fleet-rehearsal.yml'; MAN='metadata/f14-http-pg16-recovery.json'
SCOPE='PUBLIC_STAGING_UNSIGNED_NOT_FOR_RELEASE'
TARGETS=('http',)
PREVIOUS_F14={'runId': 50776136761, 'failedJobId': 156690802510, 'head': 'd83e8ea01ceb06d89532d9759e496cfc3e18158c', 'attempt': 1, 'apiPinSHA256': 'de420b698345e7f674218f4bd00f04c7aa5f14a0f51dae68b9994cd0e3d711c0', 'originalArtifacts': [{'name': 'f14-public-h3-pg15-a1', 'id': 17427705414, 'bytes': 122692, 'sha256': '4616703259f22557ccecd22975255d0f79365121a6d4dd1d031f62df73357ad3', 'expired': False}, {'name': 'f14-public-h3-pg16-a1', 'id': 17427845512, 'bytes': 123164, 'sha256': '3c41835b77a4caefae87537977069de35341a0dcb3d9120bbacc2942627d1236', 'expired': False}, {'name': 'f14-public-h3-pg17-a1', 'id': 17426704950, 'bytes': 123157, 'sha256': 'e67b75528ded92811bca90058a8dd92eb50294e32e8af93e73a4d5efb8fef252', 'expired': False}, {'name': 'f14-public-h3-pg18-a1', 'id': 17426552812, 'bytes': 123146, 'sha256': 'd475de29e3ad035087a616d67bc1e7151bce8941a2484b114bc3fd48d80f002c', 'expired': False}, {'name': 'f14-public-h3-pg19-a1', 'id': 17426896970, 'bytes': 123155, 'sha256': 'a2952899cebfb2e5d3be2dbd530c200c207ef263737de03432d38bcb8e62734c', 'expired': False}, {'name': 'f14-public-http-pg15-a1', 'id': 17427790606, 'bytes': 307565, 'sha256': '826267ee4e7e7d750c7ff3608357bc8991f3abd4b90e35ee7b4c7f97cdb078a6', 'expired': False}, {'name': 'f14-public-http-pg17-a1', 'id': 17426884134, 'bytes': 307347, 'sha256': '341888d95a00aa073aed98083c24b6275aea7772e57fff1ff117889e5c45ad40', 'expired': False}, {'name': 'f14-public-http-pg18-a1', 'id': 17426972378, 'bytes': 307352, 'sha256': 'e4ca7d2052695c67f5067c04fdde230ae342cf92bcd70df88082dcb5469234ef', 'expired': False}, {'name': 'f14-public-http-pg19-a1', 'id': 17427845655, 'bytes': 307428, 'sha256': '51244375c58b9cfb7639ce5b4aca2aab30e31f539a431bcd9940681b0fdc7601', 'expired': False}, {'name': 'f14-public-odbc_fdw-pg15-a1', 'id': 17427980363, 'bytes': 26019, 'sha256': '688295806160cfd7293fe7d40ae0f14ab1698c14052c2638e63bec41694dc52d', 'expired': False}, {'name': 'f14-public-odbc_fdw-pg16-a1', 'id': 17427066694, 'bytes': 26025, 'sha256': '82d4feb3ac075648ec045a735b69b86d3331f1943e0729003bf74e5122d2ea79', 'expired': False}, {'name': 'f14-public-odbc_fdw-pg17-a1', 'id': 17427700554, 'bytes': 25990, 'sha256': 'a344d4b201b8c6f7cd98df5cd6145d6868ee3bfefcd4571a32962d4cbbd8cfc0', 'expired': False}, {'name': 'f14-public-odbc_fdw-pg18-a1', 'id': 17426649733, 'bytes': 26014, 'sha256': 'f169470225ddcc40cde6dacd037cd73aee71df62f0f35094c287be63f9966497', 'expired': False}, {'name': 'f14-public-odbc_fdw-pg19-a1', 'id': 17425759764, 'bytes': 26025, 'sha256': '13f0d917dce9a8a3cbfc0bcd0dff06dce55ddefa87278d0bb3d6297c4f17f1c2', 'expired': False}, {'name': 'f14-public-roaringbitmap-pg15-a1', 'id': 17426323580, 'bytes': 152455, 'sha256': '6e74bd7fb4ae0197828e280653f11361b9e40cce802f16c143aecaf81e8921f8', 'expired': False}, {'name': 'f14-public-roaringbitmap-pg16-a1', 'id': 17426273332, 'bytes': 152422, 'sha256': 'c228f3f1e31cda4f182602d3db13060591cd7cfca27b6c0440c11f598800b1b0', 'expired': False}, {'name': 'f14-public-roaringbitmap-pg17-a1', 'id': 17425794493, 'bytes': 152447, 'sha256': '28323250f540d9517efaffd875031f5b5fc30b81160e0ff92a562e79ef5fd8f9', 'expired': False}, {'name': 'f14-public-roaringbitmap-pg18-a1', 'id': 17427181657, 'bytes': 152470, 'sha256': '2bf7d25efd18c59e15a565e7dfa3d8ebb59ae494d40e532f1e71dd1983f4986d', 'expired': False}, {'name': 'f14-public-roaringbitmap-pg19-a1', 'id': 17426074287, 'bytes': 152199, 'sha256': '665f2eb89b1ad833ae927f756d624bfa2f79877eb28d7d54bc2aa31d59962128', 'expired': False}]}
MAJORS={'http':(16,)}
PLAN_SHA='461490378a95542f06e5f10acef69df3ec5a681bc91305164803df081018f7d5'
LIMITS={'artifactCapBytes': 8388608, 'linuxTimeoutMin': 10, 'maxEvidenceAgeSeconds': 900, 'retentionDays': 7, 'windowsMaxTimeoutMin': 30, 'windowsParallel': 1}
ACTOR='ShutenOishi'
KEYS=set('schema checkedAt evidenceSHA256 repo repoId private visibility purpose commit tree workflowSHA256 manifestSHA256 cohort activeOrQueuedRuns matchingRunCount actionPolicyVerified standardGitHubHostedOnly noCustomSecretVariablesEnvironments noPaidFeatures budgetNoExtraChargeConfirmed f14OriginalsReportSHA256'.split())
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
 if sha is not None:need(H(b)==sha,'wrong exact F14 manifest hash')
 m=json.loads(b,object_pairs_hook=strict)
 need(m['schema']=='pgextwin.f14-http-pg16-recovery/v1' and m['scope']==SCOPE and m['repo']==REPO and m['repoId']==REPO_ID and m['ref']==REF
      and m['previousF14']==PREVIOUS_F14 and m['planSHA256']==PLAN_SHA and tuple(x['extension'] for x in m['targets'])==TARGETS and
      m['limits']==LIMITS,'wrong F14 cohort or bounds')
 need(target in TARGETS,'only exact F14 targets are allowed')
 d=next(x for x in m['targets'] if x['extension']==target)
 wanted=MAJORS[target]
 need(tuple(map(int,d['lanes']))==wanted and tuple(l['row']['major'] for l in d['lanes'].values())==wanted,'wrong PG set')
 for p,h in {**m['sharedPackagingFilesSHA256'],**d['packagingFilesSHA256']}.items():raw(root,p,h)
 c=read(root/f'extensions/{target}/extension.json')
 need(c['build']=={'distribution':d['distribution']} and d['distribution'] in ('dll-only','dll-sql') and c['upstream']['repository']==next(iter(d['lanes'].values()))['upstream']['repository'] and
      tuple(c['postgresql']['majors'])==tuple(int(x) for x in d['resolverLanes']) and set(wanted)<=set(c['postgresql']['majors']) and c['license']['verifyAgainstUpstream'] is True,'wrong exact native recipe or notice inputs')
 for k,x in d['resolverLanes'].items():
  src=c['upstream'].get('perPostgresql',{}).get(k,c['upstream'])
  licenses=c['license'].get('perPostgresql',{}).get(k,c['license'].get('files'))
  need(x['upstream']==dict(src,repository=c['upstream']['repository']) and x['licenseFiles']==licenses and
       d['sources'][x['sourceKey']]['upstream']==x['upstream'] and (k not in d['lanes'] or all(d['lanes'][k][y]==x[y] for y in ('row','upstream','sourceKey','licenseFiles'))),'per-PG source or notice disagrees with fixed recipe')
 return m,d
def tag_notice_hashes(d):
 return {k:v for k,v in d['zipPayloadSHA256'].items() if k in ('LICENSE','NOTICE','COPYRIGHT','COPYRIGHT.postgresql','NOTICE-h3-core','LICENSE-curl') or k.startswith('LICENSES/')}
def parse_capsule(tok):
 need(isinstance(tok,str) and 0<len(tok)<=10000 and re.fullmatch(r'[a-zA-Z0-9_-]+',tok),'malformed capsule')
 b=base64.urlsafe_b64decode(tok+'='*(-len(tok)%4)); r=json.loads(b,object_pairs_hook=strict)
 need(isinstance(r,dict) and set(r)==KEYS and b==normal(r),'receipt schema/encoding mismatch')
 return r
def preflight(root,target,d,now,expected=None):
 m,p=declaration(root,target);head=git(root,'rev-parse','HEAD');tree=git(root,'rev-parse','HEAD^{tree}')
 need(expected is None or expected==head,'event head differs from checkout')
 need(isinstance(d,dict) and set(d)==KEYS and d['schema']=='pgextwin.f14-http-pg16-recovery-readback/v1' and
      (d['repo'],d['repoId'],d['visibility'],d['purpose'],d['cohort'])==(REPO,REPO_ID,'public',SCOPE,'f14-http-pg16')
      and d['private'] is False,'wrong Public preflight identity')
 need((d['commit'],d['tree'],d['workflowSHA256'],d['manifestSHA256'])==(head,tree,H((root/WF).read_bytes()),H((root/MAN).read_bytes())),
      'receipt is not tied to exact Public commit/tree/workflow')
 t=dt.datetime.fromisoformat(d['checkedAt'].replace('Z','+00:00'))
 need(t.tzinfo is not None and 0<=(now-t).total_seconds()<=LIMITS['maxEvidenceAgeSeconds'] and
      hashish(d['evidenceSHA256']) and hashish(d['f14OriginalsReportSHA256']),'missing original evidence hash or stale receipt')
 need(integer(d['activeOrQueuedRuns'],0,0) and integer(d['matchingRunCount'],0,0) and
      all(d[k] is True for k in ('actionPolicyVerified','standardGitHubHostedOnly','noCustomSecretVariablesEnvironments',
          'noPaidFeatures','budgetNoExtraChargeConfirmed')),'duplicate/active Run or standard free/no-secrets policy not verified')
 return m,p
def actual_history(f,want):
 need(H(f.read_bytes())==want,'F14 original inspection JSON SHA differs')
 x=read(f)
 need(x.get('schema')=='pgextwin.f14-preserved-originals/v1' and
      (x['run'],x['attempt'],x['sourceHead'],x['failedJob'],x['sourceConclusion'],x['apiPinSHA256'])==
      (PREVIOUS_F14['runId'],1,PREVIOUS_F14['head'],PREVIOUS_F14['failedJobId'],'failure',PREVIOUS_F14['apiPinSHA256']) and
      x['rawEvidenceAndOriginalsPassed'] is True and x['releaseAuthorized'] is False,
      'missing fixed F14 a1 verification of preservation evidence')
 expected={q['id']:q for q in PREVIOUS_F14['originalArtifacts']};slots=x['slots']
 need(len(slots)==len(expected)==19 and set(q['artifactId'] for q in slots)==set(expected),
      'wrong preceding F14 19 preserved artifacts')
 for q in slots:
  e=expected[q['artifactId']]
  need(q['artifactName']==e['name'] and q['rawTransportBytes']==e['bytes'] and q['rawTransportSHA256']==e['sha256'] and
       q['nativeArchitecture']=='AMD64' and q['publishable'] is False and all(hashish(q[k]) for k in ('zipSHA256','spdxSHA256','nativeSHA256')),
       'preserved F14 original identity, checksum or scope differs')
def matrix(d,data):
 v={}
 for l in data.splitlines():
  k,eq,x=l.partition('=');need(bool(eq) and re.fullmatch('[a-z_]+',k) and k not in v,'ambiguous resolver output');v[k]=x
 n=d['extension'];repo=next(iter(d['lanes'].values()))['upstream']['repository']; mode=d['sourceMode']
 need(v['extension_name']==n and v['upstream_host']=='github.com' and v['upstream_repository']==repo and
      v['verify_upstream_license']=='true' and v['upstream_mode']==('perPostgresql' if mode=='per-postgresql' else 'uniform') and
      v['license_mode']==('perPostgresql' if mode=='per-postgresql' else 'uniform'),'wrong resolver repository or per-PG mode')
 expected=[dict(x['row'],upstreamCommit=x['upstream']['commit'],upstreamRef=x['upstream']['ref'],upstreamVersion=x['upstream']['version'],
                licenseFiles=x['licenseFiles']) for x in d['resolverLanes'].values()]
 got=json.loads(v['matrix'],object_pairs_hook=strict)
 need(got=={'include':expected},'wrong actual PG installer, upstream version or per-PG notice matrix')
 selected=[dict(x,extension=n,upstreamRepository=repo) for x in got['include'] if str(x['major']) in d['lanes']]
 need(tuple(x['major'] for x in selected)==MAJORS[n],'rehearsal slots differ from admissible subset')
 return selected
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
def verify_upstream(d,up,major):
 lane=d['lanes'][str(major)]; n=d['extension'];d=d['sources'][lane['sourceKey']]
 need(git(up,'rev-parse','HEAD')==d['upstream']['commit'],'wrong checked-out public upstream commit')

 up=up.resolve(strict=True)
 need(Path(git(up,'rev-parse','--show-toplevel')).resolve(strict=True)==up,'unexpected upstream root')
 links=d['upstreamLinks']
 # Only links recorded in the immutable allowlist are ever accepted.
 for name,item in links.items():
  dest=item['path']
  need(len(links)==1 and '/' not in name and '/' not in dest and name.endswith('.md') and dest=='README.md' and
       len(d['upstreamFilesSHA256'][dest])==64 and item['targetSHA256']==d['upstreamFilesSHA256'][dest],
       'unexpected configured upstream documentation link')
  g=lambda *args:subprocess.check_output(['git','-C',str(up),*args],timeout=15)
  for key,mode,blob in [(name,'120000',item['gitBlob']),(dest,'100644',item['targetBlob'])]:
   need(g('ls-tree','-z','HEAD','--',key)==f'{mode} blob {blob}\t{key}\0'.encode('ascii') and
        g('ls-files','-z','--stage','--',key)==f'{mode} {blob} 0\t{key}\0'.encode('ascii'),'unexpected immutable documentation mode, blob or index')
  need(g('cat-file','blob',item['gitBlob'])==dest.encode('ascii') and
       H(g('cat-file','blob',item['targetBlob']))==item['targetSHA256'],'unexpected immutable documentation link or target bytes')
  p=up/name; safe=worktree_plain(up,dest)
  if p.is_symlink():need(os.readlink(p)==dest and p.resolve(strict=True)==safe,'unexpected public documentation link target')
  else:need(worktree_plain(up,name).read_bytes()==dest.encode('ascii'),'unexpected documentation symlink placeholder bytes')
 # Never allow an extra staged or untracked file to influence the build.
 status=subprocess.check_output(['git','-C',str(up),'status','--porcelain=v1','-z','--untracked-files=all','--ignored=matching'],timeout=15)
 need(not status,'unexpected upstream worktree or index entries')
 for p,h in d['upstreamFilesSHA256'].items():need(H(worktree_plain(up,p).read_bytes())==h,'public source SHA differs '+p)
def check_amd64_dll(b):
 # Static PE file checks. These do not replace load and function smoke.
 need(len(b)>=512 and b[:2]==b'MZ','missing PE DOS signature')
 ofs=struct.unpack_from('<I',b,60)[0]
 need(64<=ofs<=len(b)-26 and b[ofs:ofs+4]==b'PE\0\0','missing PE signature')
 machine,count,_,_,_,opt,flags=struct.unpack_from('<HHIIIHH',b,ofs+4)
 need(machine==0x8664 and 1<=count<=96 and flags&0x2000!=0,'not an AMD64 DLL')
 need(opt>=112 and ofs+24+opt+40*count<=len(b) and struct.unpack_from('<H',b,ofs+24)[0]==0x20b,'not a bounded PE32+ DLL')
def check_windows_imports(b,target):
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
 if target=='odbc_fdw':standard.add('odbc32.dll')
 need(all(n in standard or re.fullmatch(r'api-ms-win-crt-[a-z0-9-]+\.dll',n) for n in names),'unreviewed third-party PE import: '+','.join(n for n in names if n not in standard))
 need(target!='odbc_fdw' or 'odbc32.dll' in names,'ODBC package does not import the Windows Driver Manager')
 return sorted(names)
def package(root,target,major,dist,env):
 m,d=declaration(root,target); dist_kind=d['distribution'];sha=git(root,'rev-parse','HEAD')
 need(major in MAJORS[target] and env['GITHUB_REPOSITORY']==REPO and env['GITHUB_REF']==REF and env['GITHUB_RUN_ATTEMPT']=='1' and env['GITHUB_EVENT_NAME']=='workflow_dispatch'
      and env['RUNNER_OS']=='Windows' and env['RUNNER_ARCH']=='X64' and env['GITHUB_SHA']==sha and re.fullmatch('[1-9][0-9]*',env['GITHUB_RUN_ID']),'wrong Public staging HTTP PG16 recovery context')
 d=d['lanes'][str(major)]; u=d['upstream']; row=d['row']
 z=dist/f"{target}-{u['ref']}-pg{major}-windows-x64.zip";s=z.with_suffix('.spdx.json');cs=dist/'SHA256SUMS.txt'
 need(set(dist.iterdir())=={z,s,cs} and all(x.is_file() and not x.is_symlink() and x.stat().st_size>0 for x in [z,s,cs]),'wrong output file set')
 size=sum(x.stat().st_size for x in (z,s,cs));need(size<=LIMITS['artifactCapBytes'],'payload exceeds 8 MiB')
 exact={x.name:H(x.read_bytes()) for x in (z,s)}
 need(sorted(cs.read_text(encoding='ascii').splitlines())==sorted(f'{h}  {n}' for n,h in exact.items()),'checksum mismatch')
 need(read(s)['spdxVersion']=='SPDX-2.3','wrong SPDX')
 with zipfile.ZipFile(z) as f:
  a=f.infolist();names=[x.filename for x in a];want=set(d['zipPayloadSHA256'])|set(d['nativeEntries'])|set(d['generatedSQL'])|{'PACKAGE-INFO.json','PACKAGE-INFO.txt'}
  need(set(names)==want and len(names)==len(want)==len({n.casefold() for n in names}) and sum(x.file_size for x in a)<=32*1024*1024,'unsafe or different exact package roster')
  need(all((x.external_attr>>16)&0o170000!=0o120000 for x in a) and f.testzip() is None,'symlink or ZIP CRC failure')
  for n,h in d['zipPayloadSHA256'].items():need(H(f.read(n))==h,'ZIP original bytes: '+n)
  for n,z0 in d['generatedSQL'].items():
   b=f.read(n);need((len(b),H(b)) in {(z0['lfBytes'],z0['lfSHA256']),(z0['windowsBytes'],z0['windowsSHA256'])},'generated H3 SQL/control differs: '+n)
  dlls={};imports={}
  for n in d['nativeEntries']:
   b=f.read(n);check_amd64_dll(b);dlls[n]=H(b);imports[n]=check_windows_imports(b,target)
  if dist_kind=='dll-only':
   need(d['sqlVersion'] is None and not any(n.endswith(('.sql','.control')) for n in names),'unexpected SQL for DLL-only package')
  else:
   ctrl=f.read(f'share/extension/{target}.control').decode('utf-8')
   need(re.findall(r"(?m)^\s*default_version\s*=\s*'([^']+)'",ctrl)==[d['sqlVersion']],'wrong SQL version in control')
  pi=json.loads(f.read('PACKAGE-INFO.json'),object_pairs_hook=strict)
  need(pi['schemaVersion']==1 and pi['buildMode']=='normal' and pi['package']=={'name':target,'platform':'windows','architecture':'x64'} and pi['upstream']==u and
       pi['source']=={'packagingRepository':REPO,'packagingCommit':sha} and pi['buildInfrastructure']=={'repository':REPO,'commit':sha,'workflow':WF},'wrong package provenance identity')
  need(pi['postgresql']=={'major':major,'testedVersion':row['minor'],'installation':{'packageManager':'chocolatey','package':row['chocolateyPackage'],
       'packageVersion':row['chocolateyVersion']}} and pi['toolchain']['compiler']=='MSVC' and isinstance(pi['toolchain']['compilerVersion'],str) and re.fullmatch(r'[0-9]+(?:\.[0-9]+){2,4}',pi['toolchain']['compilerVersion']),'wrong PG pin or native compiler metadata')
  run=pi['workflowRun'];need(run['id']==int(env['GITHUB_RUN_ID']) and run['attempt']==1 and run['event']=='workflow_dispatch' and run['ref']==REF and
       run['url']==f"https://github.com/{REPO}/actions/runs/{run['id']}",'wrong package Run identity URL')
 return dict(extension=target,major=major,zip=z.name,zipSHA256=exact[z.name],spdxSHA256=exact[s.name],payloadBytes=size,bytes=z.stat().st_size,noticeSHA256=d['zipPayloadSHA256'].get('LICENSE',d['zipPayloadSHA256'].get('COPYRIGHT')),noticeHashes=tag_notice_hashes(d),nativeSHA256=next(iter(dlls.values())),nativeModulesSHA256=dlls,nativeArchitecture='AMD64',dependencyProfileSHA256=d['dependencySHA256'],nativeImports=imports,members=len(names),diagnosticOnly=d['diagnosticOnly'],publishable=False)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--root',type=Path,default=Path('.')); sub=a.add_subparsers(dest='op',required=True)
 for op in ['inputs','plan','capsule','package']:
  s=sub.add_parser(op);s.add_argument('--extension',choices=TARGETS,required=True)
  if op in ['inputs','plan']:s.add_argument('--manifest-sha',required=True)
  if op=='inputs':s.add_argument('--upstream',type=Path);s.add_argument('--major',type=int)
  if op=='plan':s.add_argument('--resolved-dir',type=Path,required=True);s.add_argument('--output',type=Path,required=True)
  if op=='capsule':
   s.add_argument('--receipt',type=Path,required=True);s.add_argument('--evidence',type=Path,required=True);s.add_argument('--f14-originals-report',type=Path,required=True)
  if op=='package':s.add_argument('--major',type=int,required=True);s.add_argument('--dist',type=Path,required=True)
 q=a.parse_args();cfg=q.root.resolve();env=os.environ;now=dt.datetime.now(dt.timezone.utc)
 if q.op=='inputs':
  _,d=declaration(cfg,q.extension,q.manifest_sha)
  if q.upstream:
   need(q.major in MAJORS[q.extension],'upstream verification requires that exact PG major');verify_upstream(d,q.upstream,q.major)
  print('F14_HTTP_PG16_RECOVERY_INPUTS_OK')
 elif q.op=='capsule':
  r=read(q.receipt);m,d=preflight(cfg,q.extension,r,now)
  need(H(q.evidence.read_bytes())==r['evidenceSHA256'],'latest readback evidence hash mismatch');actual_history(q.f14_originals_report,r['f14OriginalsReportSHA256'])
  print(base64.urlsafe_b64encode(normal(r)).decode().rstrip('='))
 elif q.op=='plan':
  declaration(cfg,q.extension,q.manifest_sha)
  r=parse_capsule(env['PREFLIGHT_CAPSULE']);m,d=preflight(cfg,q.extension,r,now,env['GITHUB_SHA'])
  all_rows=[]
  for n in TARGETS:
   _,target=declaration(cfg,n,q.manifest_sha)
   all_rows.extend(matrix(target,(q.resolved_dir/(n+'.env')).read_text(encoding='utf-8-sig')))
  need(len(all_rows)==len(set((x['extension'],x['major']) for x in all_rows))==1,'not exactly the single PG16 recovery slot')
  with q.output.open('a',encoding='utf-8',newline='\n') as o:
   o.write('matrix='+json.dumps({'include':all_rows},separators=(',',':'))+'\n')
  print(json.dumps(dict(cohort='f14-http-pg16',windowsSlots=len(all_rows),publicStandardRunnersOnly=True,receiptSHA256=H(normal(r)),publishable=False)))
 else:print(json.dumps(package(cfg,q.extension,q.major,q.dist,env),sort_keys=True))
if __name__=='__main__':
 try:main()
 except (KeyError,ValueError,TypeError,ArithmeticError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
