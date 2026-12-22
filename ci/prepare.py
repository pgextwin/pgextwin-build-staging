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
def pe64(blob):
 need(len(blob)>=64 and blob[:2]==b'MZ','not PE MZ')
 off=int.from_bytes(blob[60:64],'little')
 need(64<=off<=len(blob)-26 and blob[off:off+4]==b'PE\x00\x00' and blob[off+4:off+6]==b'\x64\x86' and blob[off+24:off+26]==b'\x0b\x02','not AMD64 PE32+')

def inspect_package(x, original, base):
 with zipfile.ZipFile(original)as z:
  outer=files(z,16<<20);need(len(outer)==3 and all('/' not in n for n in outer) and 'SHA256SUMS.txt'in outer,'ZIP/SPDX trio')
  need(z.testzip() is None,'transport CRC')
  zname,= [n for n in outer if n.endswith('.zip')];spdx,=[n for n in outer if n.endswith('.spdx.json')]
  checks={}
  for line in z.read('SHA256SUMS.txt').decode('utf-8-sig').splitlines():
   if not line.strip():continue
   m=re.fullmatch(r'([0-9a-fA-F]{64})\s+[*]?([^/\\]+)',line.strip());need(m and m[2] not in checks,'checks format');checks[m[2]]=m[1].lower()
  need(set(checks)=={zname,spdx},'pair in checks');raw=z.read(zname);doc=z.read(spdx)
  need(zname==x['inner']['name'] and len(raw)==x['inner']['bytes'] and sha(raw)==checks[zname]==x['inner']['sha256'],'physical package mismatch')
  need(len(doc)==x['spdx']['bytes'] and sha(doc)==checks[spdx]==x['spdx']['sha256'] and json.loads(doc)['spdxVersion'].startswith('SPDX-'),'physical SPDX mismatch')
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  inside=files(z,32<<20);need(z.testzip() is None,'payload CRC')
  for k,v in x['notices'].items():need(k in inside and sha(z.read(k))==v,'notice: '+k)
  selected={k for k in inside if k.startswith(('lib/','share/','bin/'))};need(selected==set(x['members']),'not exactly allowed installation set')
  copied={}
  for name in sorted(selected):
   b=z.read(name);pin=x['members'][name]
   need(len(b)==pin['bytes'] and sha(b)==pin['sha256'],'native/SQL pinned member mismatch: '+name)
   if name.endswith(('.dll','.exe')):pe64(b)
   dst=base/'pgsql'/name;need(not dst.exists(),'candidate path occupied by vendor runtime: '+name)
   dst.parent.mkdir(exist_ok=True,parents=True)
   with dst.open('xb')as f:f.write(b)
   need(digest(dst)==pin['sha256'],'installed bytes');copied[name]=sha(b)
  return copied

def bundle(x,base,receipt):
 p=x['artifact'];repo='repos/pgextwin/pgextwin-build-staging';j=gh(repo+'/actions/artifacts/'+str(p['id']))
 for k in ('id','name','size_in_bytes','digest','expires_at'):need(j[k]==p[k],k)
 need(not j['expired'] and all(j['workflow_run'][k]==v for k,v in p['workflow_run'].items()),'artifact/run binding')
 run=gh(repo+'/actions/runs/'+str(p['workflow_run']['id'])+'/attempts/1')
 w=p['workflow_run'];need(run['id']==w['id'] and run['run_attempt']==1 and run['head_sha']==w['head_sha'] and run['head_branch']==w['head_branch'] and run['event']=='workflow_dispatch' and run['status']=='completed' and run['conclusion']=='success' and run['repository']['id']==1504524330,'prior provenance')
 original=base/'artifact.zip';gh(repo+'/actions/artifacts/'+str(p['id'])+'/zip',original)
 need(original.stat().st_size==p['size_in_bytes'] and 'sha256:'+digest(original)==p['digest'],'transport SHA')
 copied=inspect_package(x,original,base)
 receipt.update(sourceRun=run['id'],sourceHead=run['head_sha'],sourceArtifact=p['id'],sourceTransportSHA=digest(original),sourcePackageSHA=x['inner']['sha256'],spdxSHA=x['spdx']['sha256'],installed=copied,notices=x['notices'],transportCRC=True,payloadCRC=True,arch='AMD64')
def official_get(base,sdk,clock=None,runner=None):
 import time
 now=int(time.time() if clock is None else clock)
 sha18='c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347';url='https://get.enterprisedb.com/postgresql/postgresql-18.7-4-windows-x64-binaries.zip';sz=389514203
 need((sdk['archiveSha256'],sdk['bytes'],sdk['officialSourceLocator'],sdk['archive'])==(sha18,sz,url,'postgresql-18.7-4-windows-x64-binaries.zip'),'unexpected SDK pin')
 parts=os.environ.get('SCOPE_SDK_PREFLIGHT','').split(':')
 need(os.environ.get('SCOPE_EDB_GET')=='true' and len(parts)==6 and parts[0]=='v1' and parts[1]==os.environ['PLJ_EXTENSION'] and parts[2]==os.environ['GITHUB_SHA'] and re.fullmatch(r'[1-9][0-9]{9}',parts[3]) and -60<=now-int(parts[3])<=1800 and parts[4]!='20e7e000dd0818a1372ba04b39acc167202857ed7c7b3c05e5d70e1c0bd89691' and re.fullmatch('[0-9a-f]{64}',parts[4]) and parts[5]==sha18,'missing or expired Muse direct HEAD/authorization evidence')
 src=base/sdk['archive'];need(not src.exists(),'destination already exists')
 # Direct non-redirecting HTTPS only; -q first ignores user .curlrc; no trust-relaxation, HEAD bypass or mirror.
 av=['curl.exe','-q','--fail','--silent','--show-error','--proto','=https','--connect-timeout','15','--max-time','180','--max-filesize',str(sz),'--write-out','%{http_code}|%{url_effective}','-o',str(src),url]
 out=(runner or subprocess.run)(av,check=True,timeout=190,capture_output=True,text=True)
 need(out.stdout=='200|'+url,'official direct GET status/origin')
 return src,{'kind':'exact-official-https-no-redirect','sdkURL':url,'preflightEpoch':int(parts[3]),'approvalReferenceHash':parts[4],'temporaryOnly':True}

def main(base):
 base=base.resolve();p=json.loads((D/'pins.json').read_text());sdk=p['sdk'];row={'productAcceptance':False,'redistribution':False}
 need(not(base/'pgsql').exists(),'dirty target')
 src,route=official_get(base,sdk);row['sdkGet']=route
 need(src.stat().st_size==sdk['bytes'] and digest(src)==sdk['archiveSha256'],'SDK archive digest')
 with zipfile.ZipFile(src)as z:
  items=files(z,3<<30)
  for n,v in sdk['preservedMemberDigests'].items():
   path='pgsql/'+n;need(path in items and items[path].file_size==v['bytes'] and sha(z.read(path))==v['sha256'],'SDK archive member '+n)
  for n,e in items.items():
   if not n.startswith(('pgsql/bin/','pgsql/share/','pgsql/lib/')):continue
   dest=base/n;dest.parent.mkdir(parents=True,exist_ok=True)
   with z.open(e)as f,dest.open('xb')as out:shutil.copyfileobj(f,out)
 for n,v in sdk['preservedMemberDigests'].items():
  if n.startswith('bin/'):need(digest(base/'pgsql'/n)==v['sha256'],'SDK staged tool mismatch')
 row['pgSDK']=sdk['archiveSha256'];row['sdkMemberCount']=len(sdk['preservedMemberDigests'])
 bundle(p,base,row);(base/'staged.json').write_text(json.dumps(row),encoding='utf-8')
if __name__=='__main__':main(Path(sys.argv[1]))
