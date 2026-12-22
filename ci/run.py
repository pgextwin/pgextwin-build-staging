"""Noninteractive single-target readback. SDK never uploaded, probe DLL never loaded."""
import hashlib,json,os,re,shutil,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path,PurePosixPath
from check import P,check,validate
from sdk_intake import scan,streamsha
SRC=Path(__file__).resolve().parent
row=P['row']; sha=lambda b:hashlib.sha256(b).hexdigest()
trace=('postgres.h','utils/typcache.h','utils/array.h','fmgr.h','port/atomics.h','port/atomics/generic.h','port/atomics/generic-msvc.h')
def extract_headers(zfile,dest):
 dest.mkdir(); total=0; hashes={}; seen=set()
 with zipfile.ZipFile(zfile) as z:
  for e in z.infolist():
   if not e.filename.startswith('pgsql/include/') and e.filename!='pgsql/lib/postgres.lib':continue
   parts=e.filename.split('/')
   if e.is_dir():continue
   check(not (e.flag_bits&1) and not stat.S_ISLNK(e.external_attr>>16) and not any(not re.fullmatch(r'[A-Za-z0-9_.+@-]+',x) or x in ('.','..') or x.endswith('.') for x in parts) and 0<=e.file_size<=64<<20,'unsafe SDK member')
   k=e.filename.casefold();check(k not in seen,'case-aliased SDK path');seen.add(k)
   total+=e.file_size;check(total<=300<<20 and len(seen)<20000,'SDK member bounds')
   target=dest.joinpath(*parts[1:]);target.parent.mkdir(parents=True,exist_ok=True);buf=z.read(e)
   with target.open('xb') as h:h.write(buf)
   hashes[e.filename]=sha(buf)
 return hashes
def envcheck(e):
 check(e.get('GITHUB_REPOSITORY')==P['repository'] and e.get('GITHUB_EVENT_NAME')=='workflow_dispatch' and e.get('GITHUB_RUN_ATTEMPT')=='1' and e.get('GITHUB_REF')==P['ref'] and e.get('GITHUB_SHA')==e.get('PLJ_PIN') and re.fullmatch('[0-9a-f]{40}',e.get('PLJ_PIN','')) and e.get('PLJ_REPO_ID')==P['repoId'] and e.get('PLJ_VISIBILITY','').lower()=='false' and e.get('PLJ_EXTENSION')==P['lane'] and e.get('RUNNER_OS')=='Windows' and e.get('RUNNER_ARCH')=='X64','dispatch context')
def invoke(av,cwd,timeout=90):
 cp=subprocess.run(list(map(str,av)),cwd=cwd,stdin=subprocess.DEVNULL,capture_output=True,timeout=timeout)
 data=cp.stdout+b'\n'+cp.stderr;return cp.returncode,data,data.decode('utf-8',errors='replace')
def main():
 e=os.environ;envcheck(e);root=Path(e['GITHUB_WORKSPACE']).resolve();out=root/'ci-receipt';check(not out.exists(),'stale receipt')
 check(not e.get('CL') and not e.get('_CL_') and e.get('VSCMD_ARG_TGT_ARCH','').lower() in ('x64','amd64'),'inherited compiler overrides')
 vs=Path(e['PLJ_VS']).resolve();tools={}
 for n in ('cl','link','dumpbin'):
  f=Path(shutil.which(n+'.exe') or '').resolve();check(f.is_file() and f.is_relative_to(vs),n+' tool origin');tools[n]=f
 compiler=tools['cl']
 # Single official HTTPS location, no mirror, no redirect, no TLS exceptions. Network permitted only at Muse preflight.
 curl=Path(e['SystemRoot'])/'System32/curl.exe';check(curl.is_file(),'system curl unavailable')
 with tempfile.TemporaryDirectory(prefix='plj18-bound-',dir=e['RUNNER_TEMP']) as t:
  d=Path(t);archive=d/row['archive'];url=row['officialSourceLocator'];check(url=='https://get.enterprisedb.com/postgresql/'+row['archive'],'untrusted locator')
  rc,_,resp=invoke([curl,'--fail','--silent','--show-error','--proto','=https','--max-redirs','0','--connect-timeout','25','--max-time','600','--max-filesize',str(row['bytes']),'--output',archive,'--write-out','%{http_code}',url],d,625)
  check(rc==0 and resp.strip()=='200','EDB original not acquired over expected route; curl exit '+str(rc))
  s=scan(archive,row,P['requiredMembers'])
  check(s['features']['domainPrototype'].startswith('Oid') and ',' not in s['features']['domainPrototype'],'unexpected PG18 domain API; no PG19 patch')
  sdk=d/'sdk';inventory=extract_headers(archive,sdk)
  for k,fp in s['members'].items():
   if k.startswith('include/') or k.startswith('lib/'):
    check(inventory['pgsql/'+k]==fp['sha256'],'extracted bytes changed')
  inc=sdk/'include';server=inc/'server';incs=['/I'+str(y) for y in (server,inc,server/'port/win32',server/'port/win32_msvc')]
  base=[compiler,'/nologo','/TC','/c','/MD','/Od','/showIncludes','/DWIN32','/D__WINDOWS__','/D_CRT_SECURE_NO_WARNINGS','/we4020','/we4133']+incs
  en={}; cobj=d/'c11.obj'
  for mode in ('default','c11'):
   obj=d/(mode+'.obj');av=base+(['/std:c11'] if mode=='c11' else [])+['/Fo'+str(obj),SRC/'pg18-probe.c']
   rc,b,log=invoke(av,d);obs=sorted(k for k in trace if str(server/k).replace('/','\\').casefold() in log.replace('/','\\').casefold())
   en[mode]={'exit':rc,'hasObject':obj.is_file() and obj.stat().st_size>0,'c11':'PLJ_PROBE_C11' in log,'trace':obs,'logSHA256':sha(b)}
   if mode=='c11' and (rc or set(obs)!=set(trace)):
    print('C11 failure:',[l[:220] for l in log.splitlines() if re.search(r'(error|fatal error) [CL][0-9]{3,4}',l,re.I)][:4], 'seen',obs);raise ValueError('C11 positive ABI or header trace')
  neg=d/'wrong-arity.c';neg.write_text('#include "postgres.h"\n#include "utils/typcache.h"\nbool probe(Oid n){return DomainHasConstraints(n,NULL);}\n',encoding='ascii');no=d/'wrong-arity.obj'
  rc,b,msg=invoke(base+['/std:c11','/Fo'+str(no),neg],d);check(rc!=0 and not no.exists() and bool(re.search(r'\bC(?:2197|2660|4020)\b',msg)) and 'DomainHasConstraints' in msg,'unrelated/absent negative diagnostic')
  negative={'exit':rc,'object':False,'diagFamily':'DOMAIN_ARITY','logSHA256':sha(b)}
  dll=d/'pg18-probe.dll';rc,b,msg=invoke([tools['link'],'/nologo','/DLL','/MACHINE:X64','/OUT:'+str(dll),cobj,sdk/'lib/postgres.lib'],d)
  if rc:print('LINK failure:',[l[:220] for l in msg.splitlines() if 'LNK' in l][:4]);raise ValueError('isolated probe link failure')
  def dump(flag,f):
   rc,b,msg=invoke([tools['dumpbin'],'/nologo',flag,f],d);check(rc==0,'dumpbin '+flag);return msg
  hd=dump('/headers',dll);exp=dump('/exports',dll);dep=dump('/dependents',dll);crt=dump('/directives',cobj)
  exports=['probe_domain','probe_bitmap','probe_atomic','probe_assert']
  check(all(re.search(r'(?im)^\s*[0-9]+\s+[A-F0-9]+\s+[A-F0-9]+\s+'+v+r'(?:\s|$)',exp) for v in exports),'missing diagnostic export')
  link={'amd64':bool(re.search(r'(?im)^\s*8664 machine \(x64\)',hd)),'pe32Plus':bool(re.search(r'(?im)^\s*20B magic # \(PE32\+\)',hd)),'releaseCRT':bool(re.search(r'(?i)DEFAULTLIB:"?MSVCRT(?:[.]lib)?(?:"|\s|$)',crt)) and not re.search(r'(?i)DEFAULTLIB:"?(?:LIBCMTD?|MSVCRTD)(?:[.]lib)?(?:"|\s|$)',crt),'importsPostgres':bool(re.search(r'(?im)^\s*postgres[.]exe\s*$',dep)),'expectedExports':exports,'objectSHA256':streamsha(cobj),'dllSha256':streamsha(dll)}
  rec={'scope':P['scope'],'repo':P['repository'],'repoId':P['repoId'],'ref':e['GITHUB_REF'],'sha':e['GITHUB_SHA'],'run':e['GITHUB_RUN_ID'],'attempt':1,'imageVersion':e.get('ImageVersion','unknown'),'sdk':s,'archiveBytes':row['bytes'],'officialURL':url,'producer19EvidenceArchiveSHA256':P['producer19']['artifactSHA'],'extractedHeaderCount':len(inventory)-1,'extractedHeaderInventorySHA256':sha(json.dumps(inventory,sort_keys=True,separators=(',',':')).encode()),'toolSHA256':{n:streamsha(v) for n,v in tools.items()},'modes':en,'negativePG19DomainArity':negative,'link':link,**{k:False for k in ('productAcceptance','pljavaBuilt','dbStarted','jvmLoaded','signed','published','containsRawSdk')}}
  validate(rec,e['GITHUB_RUN_ID'],e['GITHUB_SHA'],e['GITHUB_REF'])
 # TemporaryDirectory cleanup must be complete before there is an uploadable receipt.
 check(not Path(t).exists(),'disposable files remain')
 out.mkdir();(out/'readback.json').write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n',encoding='utf-8')
 print('PG18_7_STANDALONE_EDB_ABI_PASS members=17 known=8 from-pinned-archive=9; PLJavaProduct=false')
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError,subprocess.SubprocessError,zipfile.BadZipFile) as ex:sys.exit('DENIED: '+str(ex))
