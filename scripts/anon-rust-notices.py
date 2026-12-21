#!/usr/bin/env python3
"""Collect/check actual official redistributable dependency notice bytes for the fixed anon build.

Does not install or execute a fetched dependency itself; uses cargo's locked metadata.
Build and normal dependencies are each traced, keeping dev-only packages out of the shipped notices.
"""
from pathlib import Path,PurePosixPath
from dataclasses import dataclass
import argparse, base64, hashlib,json,platform,re,subprocess,sys,tarfile,tomllib

LOCK_SHA="f962f2c218d431eb1c1cc882b2115cdb0114c1b4e6e798cc9e3a4695fc2a15eb"
REG='registry+https://github.com/rust-lang/crates.io-index'
TARGET='x86_64-pc-windows-msvc'
SAFE_SPDX={'0BSD','Apache-2.0','BSD-2-Clause','BSD-3-Clause','BSL-1.0','CC0-1.0','ISC','MIT','Unicode-3.0','Unicode-DFS-2016','Unlicense','Zlib'}
NOTICE=r'(?i)(?:licen[sc]e|licensing|copying|copyright|notices?|authors|patents|unlicense)(?:[ ._-].+)?'
LICENSE=r'(?i)(?:licen[sc]e|licensing|copying|copyright|unlicense)(?:[ ._-].+)?'
MAX_NOTICE=6*1024**2
SOURCE_COMMIT='af44448668924dbe4c9b952ef7cc4ccf8b7091b3'
ASSESSMENT_RULE='reuse-and-original-notice-v4'
REUSE_BASENAME=re.compile(r"([A-Za-z0-9][A-Za-z0-9.-]{0,75})\.txt",re.IGNORECASE)
SPDX_ATTR=re.compile(rb'SPDX-FileCopyrightText\s*:',re.IGNORECASE)
DEPS_APPROVED_REUSE={'CC-BY-4.0','CC-BY-3.0','CC-BY-SA-4.0','CC-BY-SA-3.0','OFL-1.1','Unicode-3.0','CC0-1.0'}|SAFE_SPDX

def req(v,m):
 if not v:raise ValueError(m)
def H(b):return hashlib.sha256(b).hexdigest()
def hfile(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def writej(path,data):
 path.write_bytes((json.dumps(data,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode('utf-8'))
def locked(lock):
 req(H(lock)==LOCK_SHA,'pinned anon Cargo.lock byte mismatch')
 ls=tomllib.loads(lock.decode())['package']; out={}
 for p in ls:
  k=(p['name'],p['version']);req(k not in out,'duplicate locked package')
  if p.get('source'):
   req(p['source']==REG and bool(re.fullmatch('[a-f0-9]{64}',p.get('checksum',''))),'unsupported unlocked registry source')
  else:req(k==('anon','3.4.0'),'unexpected local package')
  out[k]=p
 req(len(out)==347,'wrong anon lock entry count')
 return out
def reviewed(expression):
 # Only deliberately covered SPDX permissions, with no license exceptions or unknown custom restrictions.
 req(isinstance(expression,str) and expression and not re.search(r'\bWITH\b|LicenseRef-',expression),'license declaration missing or not yet reviewed')
 seen=set(re.findall(r'[0-9A-Za-z.-]+',expression))-{'AND','OR'}
 req(bool(seen) and seen<=SAFE_SPDX and bool(re.fullmatch(r'[A-Za-z0-9 .()\-/]+',expression)),'unreviewed Rust SPDX term: '+expression)
 return sorted(seen)
def closure(q, lock):
 root=q['resolve']['root']; nodes={x['id']:x for x in q['resolve']['nodes']}; pkgs={x['id']:x for x in q['packages']}
 req(root in nodes and pkgs[root]['name']=='anon' and pkgs[root]['version']=='3.4.0' and pkgs[root]['source'] is None,'wrong Cargo root')
 out={}; todo=[(root,False)]; seen=set()
 while todo:
  n,b=todo.pop()
  if (n,b) in seen:continue
  seen.add((n,b)); node=nodes[n]; p=pkgs[n]; k=(p['name'],p['version'])
  req(k in lock and p['source']==lock[k].get('source'),'resolved package outside lock or wrong registry: '+repr(k))
  if n!=root:out.setdefault(k,dict(p=p,role=set()))['role'].add('build' if b else 'normal')
  for link in node['deps']:
   for kind in link['dep_kinds']:
    t=kind['kind']
    req(t in ('build','dev',None),'unsupported Cargo dependency edge')
    if t!='dev':todo.append((link['pkg'],b or t=='build'))
 req(out and len(out)<=346,'wrong non-dev Cargo graph')
 return out
def cargo_graph(root,major):
 cmd=['cargo','metadata','--locked','--format-version','1','--filter-platform',TARGET,'--no-default-features','--features',f'pg{major}']
 p=subprocess.run(cmd,cwd=root,check=True,capture_output=True,timeout=400)
 return json.loads(p.stdout)
def lookup(p):
 # Cargo's first-party crates.io archive cache, not downloaded source from another host.
 p=Path(p['manifest_path']).resolve(strict=True).parent
 req(p.parent.parent.name=='src' and p.parent.parent.parent.name=='registry','unexpected Cargo archive origin')
 name=p.parent.parent.parent/'cache'/p.parent.name/(p.name+'.crate')
 req(name.is_file() and not name.is_symlink() and name.stat().st_size<64*1024**2,'pinned crate archive not safely available')
 return name
def canonical(o):
 return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
def proof_fingerprint(o):
 return H(canonical(o))
def reuse_id(rel):
 p=PurePosixPath(rel); idx=len(p.parts)-2
 if idx<0 or p.parts[idx].casefold()!='licenses':
  return None
 m=REUSE_BASENAME.fullmatch(p.name)
 return m[1] if m else None
def license_terms_covered(expr, ids):
 tokens=re.findall(r"[A-Za-z0-9.-]+|[()]",expr)
 i=0;match={k.casefold() for k in ids}
 def term():
  nonlocal i
  req(i<len(tokens),'unexpected end of SPDX declaration')
  t=tokens[i];i+=1
  if t=='(':
   v=disj();req(i<len(tokens) and tokens[i]==')','missing SPDX parenthesis');i+=1;return v
  req(t not in (')','AND','OR') and t in SAFE_SPDX,'SPDX term not reviewed')
  return t.casefold() in match
 def conj():
  nonlocal i
  acc=term()
  while i<len(tokens) and tokens[i]=='AND':
   i+=1;rhs=term();acc=bool(acc and rhs)
  return acc
 def disj():
  nonlocal i
  acc=conj()
  while i<len(tokens) and tokens[i]=='OR':
   i+=1;rhs=conj();acc=bool(acc or rhs)
  return acc
 result=disj();req(i==len(tokens),'unexpected SPDX syntax')
 return result
def exact_upstream_license(archive,k,expression):
 # Explicit fallback only: matching locked registry archive and the exact commit
 # the crate publisher recorded. No moving tags, substitutions, or remote lookups.
 base=Path(__file__).resolve().parent.parent
 pin_path=base/'metadata/f19-crate-license-fallbacks.json'
 if not pin_path.is_file():
  return {}
 db=json.loads(pin_path.read_bytes())['crates']; entry=db.get(k[0]+'/'+k[1])
 if not entry: return {}
 req(entry['registryArchiveSHA256']==hfile(archive),'fallback crate bytes differ')
 req(expression==entry['spdxExpression'],'fallback Cargo license expression mismatch')
 crate=k[0]+'-'+k[1]
 with tarfile.open(archive,'r:gz') as z:
  vcs=json.load(z.extractfile(crate+'/.cargo_vcs_info.json'))
  cargo=tomllib.loads(z.extractfile(crate+'/Cargo.toml').read().decode())['package']
 req(vcs.get('git',{}).get('sha1')==entry['upstreamCommit'] and not vcs.get('git',{}).get('dirty',False)
     and vcs.get('path_in_vcs','')==entry['pathInVcs'],'fallback does not match official crate VCS origin')
 req((cargo.get('repository') or '').rstrip('/')==(entry['declaredRepository'] or '').rstrip('/')
     and cargo.get('name')==k[0] and cargo.get('version')==k[1] and cargo.get('license')==expression,
     'fallback does not match official Cargo.toml')
 if entry['declaredRepository'] is None:
  witness=entry['officialManifest'];path=base/witness['repositoryPath'];b=path.read_bytes()
  req(H(b)==witness['sha256'],'fallback official manifest evidence mismatch')
  d=tomllib.loads(b.decode())['package']
  req(d['name']==k[0] and d['version']==k[1],'fallback Git source does not identify the same crate and version')
 out={};ids=set()
 mode=entry.get('method','same-commit-original')
 standard=mode in ('standard-text-with-explicit-original-attribution','standard-text-with-verified-original-source-attribution')
 req(mode=='same-commit-original' or standard,'unrecognized notice evidence method')
 if mode=='standard-text-with-verified-original-source-attribution':
  # Narrow, version-specific evidence. The original authorship and MIT
  # declaration are retained; attribution is not a copyright-holder assertion.
  req(k==('seahash','4.1.0') and expression=='MIT' and entry['pathInVcs']=='',
      'source-attribution substitute is not reviewed for this exact crate version')
  publication=entry['officialRelease']
  req(publication['tag']=='v4.1.0' and publication['commit']==entry['upstreamCommit'] and publication['verifiedCommitPGP'] is True
      and len(publication['releaseReadback'])==5,'verified official release witness missing')
  a=entry['sourceAttribution']
  req(a['registryMember']=='src/helper.rs','wrong official SeaHash attribution source')
  with tarfile.open(archive,'r:gz') as z:
   decl=z.extractfile(crate+'/Cargo.toml.orig').read()
   b=z.extractfile(crate+'/'+a['registryMember']).read()
  manifest=tomllib.loads(decl.decode())['package']
  req(H(decl)==publication['officialCargoSHA256']
      and manifest['repository']==entry['declaredRepository'] and manifest['name']==k[0] and manifest['version']==k[1]
      and manifest['license']==expression and manifest['authors']==cargo['authors'] and len(manifest['authors'])==2,
      'original SeaHash version, authorship or MIT declaration differs')
  req(H(b)==a['registryMemberSHA256'],'exact original SeaHash source acknowledgement differs')
  t=b[a['byteOffset']:a['byteOffset']+a['bytes']]
  req(H(t)==a['sourceExcerptSHA256'] and b"PCG RNG's round" in t and b'@Veedrac' in t,
      'original SeaHash source acknowledgement missing')
  out['.PGEXTWIN-STANDARD/ORIGINAL-UPSTREAM-SOURCE-ACKNOWLEDGEMENT.txt']=t
 if mode=='standard-text-with-explicit-original-attribution':
  a=entry['sourceAttribution']
  with tarfile.open(archive,'r:gz') as z:
   b=z.extractfile(crate+'/'+a['registryMember']).read()
  req(H(b)==a['registryMemberSHA256'],'exact original copyright source differs')
  t=b[a['byteOffset']:a['byteOffset']+a['bytes']]
  req(H(t)==a['sourceExcerptSHA256'] and bytes((194,169)) in t,'missing explicit original copyright attribution')
  out['.PGEXTWIN-STANDARD/ORIGINAL-UPSTREAM-COPYRIGHT-NOTICE.md']=t
 for x in entry['notices']:
  p=PurePosixPath(x['repositoryPath']);req(p.parts[:2]==('metadata','f19-crate-licenses') and '..' not in p.parts,'unsafe fallback notice path')
  b=(base/p).read_bytes()
  req(len(b)>=150 and H(b)==x['sha256'] and x['licenseId'] in SAFE_SPDX and x['originURL'].startswith('https://'),
      'upstream original license bytes or location differ')
  ids.add(x['licenseId'])
  prefix='.PGEXTWIN-STANDARD/' if standard else '.PGEXTWIN-UPSTREAM/'
  out[prefix+x['licenseId']+'-'+p.name]=b
 req(bool(out) and license_terms_covered(expression,ids),'no reviewed upstream original for selected license terms')
 out['.PGEXTWIN-NOTICE-SOURCE.json']=canonical(dict(name=k[0],version=k[1],evidenceMethod=mode,**entry))+b'\n'
 return out
def read_notices(archive,k,licfile,expression=None):
 # Select original notice files, including REUSE SPDX names and per-file attribution.
 # Nothing in the archive is extracted to the filesystem.
 root=k[0]+'-'+k[1]
 want=set();out={};seen={};attr=[];reuse=set();full_plain=set();layout=[]
 if licfile:
  a=PurePosixPath(licfile);req(not a.is_absolute() and '..' not in a.parts and '\\' not in str(licfile),'unsafe Cargo license-file path')
  want.add(a.as_posix())
 with tarfile.open(archive,'r|gz') as z:
  for i,m in enumerate(z):
   req(i<30000,'crate roster too large')
   p=PurePosixPath(m.name)
   req(len(p.parts)>0 and p.parts[0]==root and not p.is_absolute() and '..' not in p.parts and '\\' not in m.name,'invalid original crate path')
   rel=PurePosixPath(*p.parts[1:]).as_posix()
   if m.isdir():continue
   ri=reuse_id(rel)
   plain=bool(re.fullmatch(NOTICE,p.name))
   explicit=(rel in want)
   meta=(p.name.casefold()=='reuse.toml' or p.as_posix().lower().endswith('/.reuse/dep5') or rel in ('Cargo.toml.orig','.cargo_vcs_info.json'))
   if explicit or plain or ri or meta:
    req(m.isfile() and 0<m.size<=1024**2 and rel.casefold() not in seen,'invalid crate notice member')
    seen[rel.casefold()]=rel; b=z.extractfile(m).read()
    if ri:
     req(ri in DEPS_APPROVED_REUSE and len(b)>=150,'unreviewed or short REUSE SPDX notice: '+rel)
     reuse.add(ri)
    elif (explicit or (plain and re.fullmatch(LICENSE,p.name))) and not meta and len(b)>=150:
     full_plain.add(rel)
    out[rel]=b
   elif (m.isfile() and 0<m.size<=512*1024 and len(attr)<4000 and
         p.suffix.casefold() in ('.rs','.c','.h','.hpp','.cc','.toml','.py','.sh','.md','.txt','.yaml','.yml','.json')):
    b=z.extractfile(m).read()
    for n, row in enumerate(b.splitlines(),1):
     if SPDX_ATTR.search(row) and len(row)<=2048 and len(attr)<4000:
      attr.append(dict(path=rel,line=n,originalLineB64=base64.b64encode(row).decode('ascii')))
 req(want<=set(out),'manifest-specified crate license file missing: '+str(k))
 if expression is None:
  req(bool(full_plain or reuse),'genuine crate license file missing: '+str(k))
 elif not (full_plain or reuse and license_terms_covered(expression,reuse)):
  fixed=exact_upstream_license(archive,k,expression)
  req(bool(fixed),'genuine terms missing for Cargo license expression: '+str(k)+' '+expression)
  req(not (set(fixed)&set(out)),'overlapping source notice paths')
  out.update(fixed)
 # REUSE often keeps a license template without a holder name. Preserve the
 # distribution's exact REUSE data and the original SPDX attribution lines too.
 if reuse:
  candidates={'reuse.toml','.reuse/dep5'}
  req(bool(attr or set(a.casefold() for a in out)&candidates),
      'REUSE text has no original file-level copyright attribution: '+str(k))
  if attr:
   name='.PGEXTWIN-ORIGINAL-SPDX-ATTRIBUTIONS.json'
   req(name.casefold() not in seen,'overlapping attribution report path')
   out[name]=canonical(sorted(attr,key=lambda x:(x['path'],x['line'])))+b'\n'
 return out

def analyze(root,major):
 req(major in range(15,20),'unsupported PG')
 lock=(root/'Cargo.lock').read_bytes(); l=locked(lock); coll=closure(cargo_graph(root,major),l)
 blocks=bytearray();pkgs=[]; audit=[]
 for k, d in sorted(coll.items()):
  p=d['p']; roles=sorted(d['role']); notice=[]; expr=p.get('license')
  row=dict(name=k[0],version=k[1],roles=roles,licenseExpression=expr,lockedArchiveSHA256=l[k]['checksum'])
  try:
   a=lookup(p); h=hfile(a)
   req(h==l[k]['checksum'],'official crate bytes SHA differs: '+str(k))
   temp=[]
   if 'normal' in roles:
    reviewed(expr)
    temp=sorted(read_notices(a,k,p.get('license_file'),expr).items())
   for name,b in temp:
    title=f"\n----- {k[0]} {k[1]} / {name} -----\n".encode()
    blocks.extend(title);off=len(blocks);blocks.extend(b);blocks.extend(b'\n');req(len(blocks)<=MAX_NOTICE,'notice byte cap exceeded')
    notice.append(dict(path=name,offset=off,bytes=len(b),sha256=H(b)))
   pkgs.append(dict(name=k[0],version=k[1],roles=roles,source=REG,archiveSHA256=h,licenseExpression=expr,notices=notice))
   review_status='reviewed-source-attribution' if any(x[0].startswith('.PGEXTWIN-STANDARD/') for x in temp) else 'reviewed-original'
   row.update(status=review_status if 'normal' in roles else 'build-checksum-only',
              reusableLicenseIds=sorted({i for i in (reuse_id(q) for q,b in temp) if i}),
              originalNotices=[dict(path=n['path'],bytes=n['bytes'],sha256=n['sha256']) for n in notice])
  except (ValueError,KeyError,TypeError,OSError,tarfile.TarError,json.JSONDecodeError) as ex:
   row.update(status='unresolved',reason=str(ex))
  audit.append(row)
 req((root/'Cargo.lock').read_bytes()==lock,'Cargo.lock changed while collecting evidence')
 value=dict(schema='pgextwin.anon-rust-notices/v2',pgMajor=major,target=TARGET,lockSHA256=LOCK_SHA,
            licenseTextSHA256=H(blocks),packages=pkgs)
 return value,bytes(blocks),audit
def read_cargo_host():
 cargo=subprocess.check_output(['cargo','--version'],text=True,timeout=20).strip()
 rust=subprocess.check_output(['rustc','-vV'],text=True,timeout=20)
 fields={}
 for line in rust.splitlines():
  k,sep,v=line.partition(': ')
  if sep and k in ('host','release','commit-hash'):
   req(k not in fields,'duplicate rustc host property');fields[k]=v
 req(set(fields)=={'host','release','commit-hash'} and re.fullmatch('[0-9a-f]{40}',fields['commit-hash'])
     and re.fullmatch(r'cargo [A-Za-z0-9 ._()+:-]{1,180}',cargo),'unexpected rustc host or Cargo version readback')
 return dict(system=platform.system(),rustcHost=fields['host'],cargoVersion=cargo,
             rustcRelease=fields['release'],rustcCommit=fields['commit-hash'])
def audit_all(root,report):
 v=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True,timeout=20).strip()
 req(v==SOURCE_COMMIT,'not the pinned anon upstream checkout')
 changes=subprocess.check_output(['git','-C',str(root),'status','--porcelain=v1','--untracked-files=all'],timeout=20)
 req(not changes,'official audit checkout has modifications')
 by_pg={};blockers=[]
 for major in (15,16,17,18,19):
  try:
   v, data, audit=analyze(root,major)
   bad=[x for x in audit if x['status']=='unresolved']
   by_pg[str(major)]=dict(normalCount=sum('normal' in q['roles'] for q in audit),
     buildOnlyCount=sum(q['roles']==['build'] for q in audit),unresolved=len(bad),noticeBytes=len(data),
     fingerprintSHA256=proof_fingerprint(v) if not bad else None,packages=audit)
   blockers.extend(dict(pgMajor=major,**q) for q in bad)
  except (ValueError,KeyError,TypeError,OSError,tarfile.TarError,subprocess.SubprocessError) as e:
   by_pg[str(major)]=dict(fingerprintSHA256=None,unresolved=None,error=str(e))
   blockers.append(dict(pgMajor=major,reason=str(e),stage='metadata-or-lock'))
 host={}
 try:
  host=read_cargo_host()
 except (ValueError,OSError,subprocess.SubprocessError) as e:
  blockers.append(dict(reason=str(e),stage='resolver-host-readback'))
 native=host.get('system')=='Windows' and host.get('rustcHost')==TARGET
 result=dict(schema='pgextwin.anon-locked-preaudit/v1',sourceCommit=SOURCE_COMMIT,assessmentRule=ASSESSMENT_RULE,
  lockSHA256=LOCK_SHA,target=TARGET,preauditHost=host,nativeWindowsHost=native,
  resolutionAndNoticesPassed=not blockers,approved=(native and not blockers),blocked=blockers,lanes=by_pg)
 writej(report,result)
 for k,p in by_pg.items():print(f"PG{k} normal={p.get('normalCount')} buildOnly={p.get('buildOnlyCount')} unresolved={p.get('unresolved')} SHA={p['fingerprintSHA256']}",flush=True)
 for a in blockers:print(f"NOTICE_UNRESOLVED PG{a.get('pgMajor','*')}: {a.get('name','resolver')} {a.get('version','')}: {a['reason']}",file=sys.stderr)
 if not native: print('A real Windows x64 MSVC audit host is mandatory for dispatch; this report is diagnostic only.',file=sys.stderr)
 return result['approved']
def fingerprint(root,major,output,record,comparing=None,expected=None):
 value,blocks,audit=analyze(root,major)
 bad=[q for q in audit if q['status']=='unresolved']
 for a in bad:
  print(f"NOTICE_UNRESOLVED PG{major}: {a['name']} {a['version']}: {a['reason']}",file=sys.stderr)
 req(not bad,f'{len(bad)} unresolved crate(s); complete Windows notice inventory checked')
 req(isinstance(expected,str) and re.fullmatch('[a-f0-9]{64}',expected) and proof_fingerprint(value)==expected,
     'unreviewed or changed Windows Cargo dependency/notice preaudit fingerprint')
 if comparing is not None:
  req(value==json.loads(comparing.read_bytes()),'runtime release dependency closure or notice bytes changed during build')
 output.write_bytes(blocks);writej(record,value)
 print('Locked anon normal/build dependency and notice closure: PG'+str(major)+' / '+str(len(value['packages']))+' crates, '+str(len(blocks))+' notice bytes.')
def package_proof(meta, notices, lock, major, expected):
 p=json.loads(meta);l=locked(lock)
 req(isinstance(expected,str) and re.fullmatch('[a-f0-9]{64}',expected) and proof_fingerprint(p)==expected,
     'rehearsal package notice proof does not match pinned Windows preaudit')
 req(p['schema']=='pgextwin.anon-rust-notices/v2' and p['pgMajor']==major and p['target']==TARGET and p['lockSHA256']==LOCK_SHA and
       0<len(notices)<=MAX_NOTICE and p['licenseTextSHA256']==H(notices),'invalid anon notice/proof or PG major')
 seen=set();end=0;norm=0
 for row in p['packages']:
  k=(row['name'],row['version'])
  req(k not in seen and k in l and row['source']==l[k].get('source')==REG and row['archiveSHA256']==l[k]['checksum'],'wrong crate identity in package evidence')
  seen.add(k)
  if 'normal' not in row['roles']:
   req(row['roles']==['build'] and not row['notices'],'unreviewed end-use license roles');continue
  req(set(row['roles']) in ({'normal'},{'normal','build'}) and row['notices'],'empty static dependency notices')
  reviewed(row['licenseExpression']);norm+=1
  for n in row['notices']:
   off,size=n['offset'],n['bytes'];desc=f"\n----- {k[0]} {k[1]} / {n['path']} -----\n".encode('utf-8')
   req(notices[end:off]==desc and isinstance(size,int) and size>0 and notices[off+size:off+size+1]==b'\n'
        and H(notices[off:off+size])==n['sha256'],'lost/changed exact crate notice')
   end=off+size+1
 req(0<norm<=len(seen)<=346 and end==len(notices),'incomplete crate notice roster')
 return norm
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__)
 a.add_argument('--root',type=Path,required=True);a.add_argument('--major',type=int)
 a.add_argument('--notice',type=Path);a.add_argument('--report',type=Path,required=True)
 a.add_argument('--compare',type=Path); a.add_argument('--expected-fingerprint'); a.add_argument('--all-pg',action='store_true');p=a.parse_args()
 try:
  if p.all_pg:
   req(p.major is p.notice is p.compare is p.expected_fingerprint is None, 'audit and packaging modes must not be combined')
   raise SystemExit(0 if audit_all(p.root.resolve(),p.report) else 2)
  req(p.major is not None and p.notice is not None,'per-PG package mode needs major and notice paths')
  fingerprint(p.root.resolve(),p.major,p.notice,p.report,p.compare,p.expected_fingerprint)
 except (ValueError,KeyError,TypeError,OSError,tarfile.TarError,subprocess.SubprocessError) as e:sys.exit('DENIED: '+str(e))
