"""One original Actions artifact and one vendor SDK, restricted to the immutable identities in pins.json."""
import hashlib,io,json,os,re,shutil,stat,subprocess,sys,tempfile,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
def need(b,msg):
 if not b:raise ValueError(msg)
def digest(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sha(b):return hashlib.sha256(b).hexdigest()
def files(z,cap):
 v={};seen=set(); total=0
 for e in z.infolist():
  name=e.filename; bits=name.rstrip('/').split('/')
  need(name and not any(x in ('','.','..') or any(ord(c)<32 or c in ':\\*?"<>|' for c in x) or x.endswith((' ','.')) or x.split('.')[0].upper() in ('CON','NUL','AUX','PRN',*[f'COM{i}' for i in range(1,10)],*[f'LPT{i}' for i in range(1,10)]) for x in bits),'unsafe name')
  need(not stat.S_ISLNK(e.external_attr>>16) and not e.flag_bits&1 and name.casefold() not in seen,'duplicate/type');seen.add(name.casefold())
  if not e.is_dir():
   total+=e.file_size;need(total<=cap and len(seen)<90000,'uncompressed cap');v[name]=e
 return v
def gh(what,to=None):
 cmd=['gh','api','--method','GET','-H','X-GitHub-Api-Version: 2022-11-28',what]
 if to:
  with to.open('xb') as out:subprocess.run(cmd,stdout=out,check=True,timeout=75)
  return
 return json.loads(subprocess.check_output(cmd,timeout=25))
def bundle(x,base,receipt):
 p=x['artifact'];repo='repos/pgextwin/pgextwin-build-staging';j=gh(repo+'/actions/artifacts/'+str(p['id']))
 for k in ('id','name','size_in_bytes','digest'):need(j[k]==p[k],k)
 need(not j['expired'] and all(j['workflow_run'][k]==v for k,v in p['workflow_run'].items()),'artifact/run binding')
 run=gh(repo+'/actions/runs/'+str(p['workflow_run']['id'])+'/attempts/1')
 need(run['id']==p['workflow_run']['id'] and run['run_attempt']==1 and run['head_sha']==p['workflow_run']['head_sha'] and run['event']=='workflow_dispatch' and run['status']=='completed' and run['conclusion']=='success','prior provenance')
 original=base/'artifact.zip';gh(repo+'/actions/artifacts/'+str(p['id'])+'/zip',original);need(original.stat().st_size==p['size_in_bytes'] and 'sha256:'+digest(original)==p['digest'],'transport SHA')
 with zipfile.ZipFile(original)as z:
  outer=files(z,16<<20);need(len(outer)==3 and all('/' not in n for n in outer) and 'SHA256SUMS.txt'in outer,'ZIP/SPDX trio')
  zname,= [n for n in outer if n.endswith('.zip')];spdx,=[n for n in outer if n.endswith('.spdx.json')]
  checks={}
  for line in z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
   if not line.strip():continue
   m=re.fullmatch(r'([0-9a-fA-F]{64})\s+[*]?([^/\\]+)',line.strip());need(m and m[2] not in checks,'checks format');checks[m[2]]=m[1].lower()
  need(set(checks)=={zname,spdx},'pair in checks');raw=z.read(zname);doc=z.read(spdx);need(sha(raw)==checks[zname] and sha(doc)==checks[spdx] and json.loads(doc)['spdxVersion'].startswith('SPDX-'),'inner manifest')
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  inside=files(z,32<<20)
  for k,v in x['notices'].items():need(k in inside and sha(z.read(k))==v,'notice: '+k)
  copied={}
  for name in inside:
   if not name.startswith(('lib/','share/','bin/')):continue
   ok=name==x['dll'] or re.fullmatch(r'share/extension/'+re.escape(x['sqlName'])+r'(?:\.control|--[0-9A-Za-z._-]+\.sql)',name)
   need(ok,'nonapproved install member: '+name);b=z.read(name);target=base/'pgsql'/name
   if target.exists():need(target.is_file() and digest(target)==sha(b),'conflicting preexisting '+name)
   else:
    target.parent.mkdir(exist_ok=True,parents=True)
    with target.open('xb')as f:f.write(b)
   need(digest(target)==sha(b),'installed bytes');copied[name]=sha(b)
  need('share/extension/'+x['sqlName']+'.control' in copied and any(n.endswith('.sql')for n in copied),'control/SQL')
  if x['dll']:need(x['dll'] in copied,'DLL required')
  for n,v in x.get('extraMemberPins',{}).items():need(copied.get(n)==v,'pre-recorded install member')
  receipt.update(sourceRun=run['id'],sourceHead=run['head_sha'],sourceArtifact=p['id'],sourceTransportSHA=digest(original),sourcePackageSHA=sha(raw),spdxSHA=sha(doc),installed=copied,notices=x['notices'])
def official_get(base,sdk,clock=None,runner=None):
 import time
 now=int(time.time() if clock is None else clock)
 sha18='c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347';url='https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip';sz=389514203
 need((sdk['archiveSha256'],sdk['bytes'],sdk['officialSourceLocator'],sdk['archive'])==(sha18,sz,url,'postgresql-18.7-4-windows-x64-binaries.zip'),'unexpected SDK pin')
 parts=os.environ.get('SCOPE_SDK_PREFLIGHT','').split(':')
 need(os.environ.get('SCOPE_EDB_GET')=='true' and len(parts)==6 and parts[0]=='v3' and parts[1]==os.environ['PLJ_EXTENSION'] and parts[2]==os.environ['GITHUB_SHA'] and re.fullmatch(r'[1-9][0-9]{9}',parts[3]) and -60<=now-int(parts[3])<=1800 and parts[4]!='20e7e000dd0818a1372ba04b39acc167202857ed7c7b3c05e5d70e1c0bd89691' and re.fullmatch('[0-9a-f]{64}',parts[4]) and parts[5]==sha18,'missing or expired Muse direct HEAD/authorization evidence')
 src=base/sdk['archive'];need(not src.exists(),'destination already exists')
 # Direct non-redirecting HTTPS only; -q first ignores user .curlrc; no trust-relaxation, HEAD bypass or mirror.
 av=['curl.exe','-q','--fail','--silent','--show-error','--proto','=https','--connect-timeout','15','--max-time','180','--max-filesize',str(sz),'--write-out','%{http_code}|%{url_effective}','-o',str(src),url]
 out=(runner or subprocess.run)(av,check=True,timeout=190,capture_output=True,text=True)
 need(out.stdout=='200|'+url,'official direct GET status/origin')
 return src,{'kind':'exact-official-https-no-redirect','sdkURL':url,'preflightEpoch':int(parts[3]),'approvalReferenceHash':parts[4],'temporaryOnly':True}

def debugger_namespace(relative):
 return relative=='lib/plugin_debugger.dll' or bool(re.fullmatch(r'share/extension/pldbgapi(?:\.control|--[0-9A-Za-z._-]+\.sql)',relative))
def safe_extract_vendor(z,items,base):
 omitted={}
 for n,e in items.items():
  if not n.startswith(('pgsql/bin/','pgsql/share/','pgsql/lib/')):continue
  rel=n[6:]
  if debugger_namespace(rel.lower()):
   need(rel==rel.lower() and rel not in omitted,'ambiguous vendor debugger namespace')
   omitted[rel]=sha(z.read(e));continue
  dest=base/n;dest.parent.mkdir(parents=True,exist_ok=True)
  with z.open(e)as f,dest.open('xb')as out:shutil.copyfileobj(f,out)
 need('lib/plugin_debugger.dll' in omitted,'fixed vendor DLL not found')
 return omitted
def main(base):
 base=base.resolve();p=json.loads((D/'pins.json').read_text());sdk=p['sdk'];row={'productAcceptance':False,'redistribution':False}
 need(not(base/'pgsql').exists(),'dirty target')
 src,route=official_get(base,sdk);row['sdkGet']=route
 need(src.stat().st_size==sdk['bytes'] and digest(src)==sdk['archiveSha256'],'SDK archive digest')
 with zipfile.ZipFile(src)as z:
  items=files(z,3<<30)
  row['sdkVendorNamespaceNotExtracted']=safe_extract_vendor(z,items,base)
 for n,v in sdk['preservedMemberDigests'].items():
  if n.startswith('bin/'):need(digest(base/'pgsql'/n)==v['sha256'],'SDK tool mismatch')
 row['pgSDK']=sdk['archiveSha256'];bundle(p,base,row)
 expected=row['installed'];omitted=row['sdkVendorNamespaceNotExtracted'];target=base/'pgsql'
 found={k:digest(target/k) for k in expected if debugger_namespace(k)};need(found==expected and 'share/extension/pldbgapi.control' in found,'central staging has missing/unexpected owned file')
 # Full namespace enumeration also proves SDK-only update SQL could not silently reenter.
 whole={f.relative_to(target).as_posix() for f in (target/'share/extension').iterdir() if debugger_namespace(f.relative_to(target).as_posix().lower())}|{'lib/plugin_debugger.dll'}
 need(whole==set(expected) and omitted['lib/plugin_debugger.dll']!=expected['lib/plugin_debugger.dll'],'ambiguous staged provenance')
 row['isolatedPackageBindings']=True
 (base/'staged.json').write_text(json.dumps(row),encoding='utf-8')
if __name__=='__main__':main(Path(sys.argv[1]))
