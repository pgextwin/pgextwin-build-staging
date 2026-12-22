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
 job=gh(repo+'/actions/jobs/'+str(x['expectedJob']));need(job['run_id']==run['id'] and job['conclusion']=='success' and job['head_sha']==run['head_sha'],'wrong F15 target job')
 original=base/'artifact.zip';gh(repo+'/actions/artifacts/'+str(p['id'])+'/zip',original);need(original.stat().st_size==p['size_in_bytes'] and 'sha256:'+digest(original)==p['digest'],'transport SHA')
 with zipfile.ZipFile(original)as z:
  outer=files(z,16<<20);need(len(outer)==3 and all('/' not in n for n in outer) and 'SHA256SUMS.txt'in outer,'ZIP/SPDX trio')
  zname,= [n for n in outer if n.endswith('.zip')];spdx,=[n for n in outer if n.endswith('.spdx.json')]
  checks={}
  for line in z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
   if not line.strip():continue
   m=re.fullmatch(r'([0-9a-fA-F]{64})\s+[*]?([^/\\]+)',line.strip());need(m and m[2] not in checks,'checks format');checks[m[2]]=m[1].lower()
  need(set(checks)=={zname,spdx},'pair in checks');raw=z.read(zname);doc=z.read(spdx);need(sha(raw)==checks[zname] and sha(doc)==checks[spdx] and json.loads(doc)['spdxVersion'].startswith('SPDX-'),'inner manifest')
 need(zname==x['packageName'] and spdx==x['spdxName'] and (len(raw),sha(raw),len(doc),sha(doc))==(x['knownPackageBytes'],x['knownPackageSHA256'],x['knownSpdxBytes'],x['knownSpdxSHA256']),'physical package/SPDX')
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  inside=files(z,32<<20);need(set(inside)==set(x['requiredMembers']) and z.testzip() is None,'exact inner manifest/CRC')
  for k,opts in x['fixedMemberSHA256Options'].items():need(sha(z.read(k)) in opts,'F15 member hash '+k)
  for n in ('lib/pglogical.dll','lib/pglogical_output.dll','bin/pglogical_create_subscriber.exe'):
   b=z.read(n);off=int.from_bytes(b[60:64],'little');need(b[:2]==b'MZ' and b[off:off+6]==b'PE\0\0\x64\x86','AMD64')
  info=json.loads(z.read('PACKAGE-INFO.json').decode('utf-8-sig'));need(info['upstream']==x['upstream'] and info['package']['name']=='pglogical' and info['package']['platform']=='windows' and info['package']['architecture']=='x64' and info['postgresql']['major']==18 and info['postgresql']['testedVersion']=='18.7' and info['source']['packagingCommit']==p['workflow_run']['head_sha'] and info['source']['packagingRepository']=='pgextwin/pgextwin-build-staging' and info['workflowRun']['id']==run['id'] and info['workflowRun']['attempt']==1 and info['workflowRun']['ref']=='refs/heads/'+p['workflow_run']['head_branch'],'INNER ID')
  
  for k,v in x['notices'].items():need(k in inside and sha(z.read(k))==v,'notice: '+k)
  copied={}
  for name in inside:
   if not name.startswith(('lib/','share/','bin/')):continue
   ok=name in x['requiredMembers'] and (name in ('bin/pglogical_create_subscriber.exe','lib/pglogical.dll','lib/pglogical_output.dll') or re.fullmatch(r'share/extension/'+r'pglogical(?:_origin)?(?:\.control|--[0-9A-Za-z._-]+\.sql)',name))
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
 need(os.environ.get('SCOPE_EDB_GET')=='true' and len(parts)==6 and parts[0]=='pglogical2' and parts[1]==os.environ['PLJ_EXTENSION'] and parts[2]==os.environ['GITHUB_SHA'] and re.fullmatch(r'[1-9][0-9]{9}',parts[3]) and -60<=now-int(parts[3])<=1800 and parts[4]=='d230bf54bb311675651fcb359180e9c5424b4ebb211e22a5ec9a418156e7f976' and re.fullmatch('[0-9a-f]{64}',parts[4]) and parts[5]==sha18,'missing or expired Muse direct HEAD/authorization evidence')
 src=base/sdk['archive'];need(not src.exists(),'destination already exists')
 # Direct non-redirecting HTTPS only; -q first ignores user .curlrc; no trust-relaxation, HEAD bypass or mirror.
 av=['curl.exe','-q','--fail','--silent','--show-error','--proto','=https','--connect-timeout','15','--max-time','180','--max-filesize',str(sz),'--write-out','%{http_code}|%{url_effective}','-o',str(src),url]
 out=(runner or subprocess.run)(av,check=True,timeout=190,capture_output=True,text=True)
 need(out.stdout=='200|'+url,'official direct GET status/origin')
 return src,{'kind':'exact-official-https-no-redirect','sdkURL':url,'preflightEpoch':int(parts[3]),'approvalReferenceHash':parts[4],'temporaryOnly':True}

def pglogical_namespace(n):
 return n.lower() in ('bin/pglogical_create_subscriber.exe','lib/pglogical_output.dll','lib/pglogical.dll') or bool(re.fullmatch(r'share/extension/pglogical(?:_origin)?(?:\.control|--[0-9a-z._-]+\.sql)',n.lower()))
def main(base):
 p=json.loads((D/'pins.json').read_bytes()); sdk=p['sdk'];row={'productAcceptance':False,'redistribution':False};need(not (base/'pgsql').exists(),'not fresh')
 src,route=official_get(base,sdk);row['sdkGet']=route;need(src.stat().st_size==sdk['bytes'] and digest(src)==sdk['archiveSha256'],'SDK')
 with zipfile.ZipFile(src)as z:
  items=files(z,3<<30);skipped={}
  for n,v in items.items():
   if not n.startswith(('pgsql/bin/','pgsql/share/','pgsql/lib/')):continue
   if pglogical_namespace(n[6:]):skipped[n[6:]]=sha(z.read(v));continue
   dest=base/n;dest.parent.mkdir(exist_ok=True,parents=True)
   with z.open(v)as f,dest.open('xb')as g:shutil.copyfileobj(f,g)
  row['sdkPglogicalNamespaceOmitted']=skipped
 for n,v in sdk['preservedMemberDigests'].items():
  if n.startswith('bin/'):need(digest(base/'pgsql'/n)==v['sha256'],'SDK tool SHA')
 row['pgSDK']=sdk['archiveSha256'];bundle(p,base,row);need(set(row['installed'])=={n for n in p['requiredMembers'] if pglogical_namespace(n)},'target namespace')
 (base/'staged.json').write_text(json.dumps(row),encoding='utf8')
if __name__=='__main__':main(Path(sys.argv[1]))
