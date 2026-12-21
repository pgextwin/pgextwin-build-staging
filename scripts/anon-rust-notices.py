#!/usr/bin/env python3
"""Collect/check actual official redistributable dependency notice bytes for the fixed anon build.

Does not install or execute a fetched dependency itself; uses cargo's locked metadata.
Build and normal dependencies are each traced, keeping dev-only packages out of the shipped notices.
"""
from pathlib import Path,PurePosixPath
import argparse, hashlib,json,re,subprocess,sys,tarfile,tomllib

LOCK_SHA="f962f2c218d431eb1c1cc882b2115cdb0114c1b4e6e798cc9e3a4695fc2a15eb"
REG='registry+https://github.com/rust-lang/crates.io-index'
TARGET='x86_64-pc-windows-msvc'
SAFE_SPDX={'0BSD','Apache-2.0','BSD-2-Clause','BSD-3-Clause','BSL-1.0','CC0-1.0','ISC','MIT','Unicode-3.0','Unicode-DFS-2016','Unlicense','Zlib'}
NOTICE=r'(?i)(?:licen[sc]e|licensing|copying|copyright|notices?|authors|patents|unlicense)(?:[ ._-].+)?'
LICENSE=r'(?i)(?:licen[sc]e|licensing|copying|copyright|unlicense)(?:[ ._-].+)?'
MAX_NOTICE=6*1024**2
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
def read_notices(archive,k,licfile):
 # Read only notice members; no archive members are extracted or executed.
 root=k[0]+'-'+k[1]
 want=set(); out={}
 if licfile:
  a=PurePosixPath(licfile);req(not a.is_absolute() and '..' not in a.parts,'unsafe Cargo license-file path')
  want.add(a.as_posix())
 with tarfile.open(archive,'r|gz') as z:
  for i,m in enumerate(z):
   req(i<30000,'crate roster too large')
   p=PurePosixPath(m.name)
   req(len(p.parts)>0 and p.parts[0]==root and not p.is_absolute() and '..' not in p.parts and '\\' not in m.name,'invalid original crate path')
   rel=PurePosixPath(*p.parts[1:]).as_posix()
   # Full nested copies cover bundled C archives and preserved notices, not just the top README.
   if not (rel in want or re.fullmatch(NOTICE,p.name) and not m.isdir()):continue
   req(m.isfile() and 0<m.size<=1024**2 and rel.casefold() not in {a.casefold() for a in out},'invalid crate notice member')
   out[rel]=z.extractfile(m).read()
 req(want<=set(out) and any(re.fullmatch(LICENSE,PurePosixPath(x).name) for x in out),'genuine crate license file missing: '+str(k))
 return out
def fingerprint(root,major,output,record,comparing=None):
 req(major in range(15,20),'unsupported PG')
 lock=(root/'Cargo.lock').read_bytes(); l=locked(lock); coll=closure(cargo_graph(root,major),l)
 blocks=bytearray();pkgs=[]
 for k, d in sorted(coll.items()):
  p=d['p']; a=lookup(p); h=hfile(a)
  req(h==l[k]['checksum'],'official crate bytes SHA differs: '+str(k))
  roles=sorted(d['role']); notice=[]; expr=p.get('license')
  if 'normal' in roles:
   reviewed(expr)
   for name, b in sorted(read_notices(a,k,p.get('license_file')).items()):
    title=f"\n----- {k[0]} {k[1]} / {name} -----\n".encode('utf-8')
    blocks.extend(title);off=len(blocks);blocks.extend(b);blocks.extend(b'\n');req(len(blocks)<=MAX_NOTICE,'notice byte cap exceeded')
    notice.append(dict(path=name,offset=off,bytes=len(b),sha256=H(b)))
  pkgs.append(dict(name=k[0],version=k[1],roles=roles,source=REG,archiveSHA256=h,licenseExpression=expr,notices=notice))
 req((root/'Cargo.lock').read_bytes()==lock,'Cargo.lock changed while collecting evidence')
 value=dict(schema='pgextwin.anon-rust-notices/v1',pgMajor=major,target=TARGET,lockSHA256=LOCK_SHA,
            licenseTextSHA256=H(blocks),packages=pkgs)
 if comparing is not None:
  req(value==json.loads(comparing.read_bytes()),'runtime release dependency closure or notice bytes changed during build')
 output.write_bytes(blocks);writej(record,value)
 print('Locked anon normal/build dependency and notice closure: PG'+str(major)+' / '+str(len(pkgs))+' crates, '+str(len(blocks))+' notice bytes.')
def package_proof(meta, notices, lock, major):
 p=json.loads(meta);l=locked(lock)
 req(p['schema']=='pgextwin.anon-rust-notices/v1' and p['pgMajor']==major and p['target']==TARGET and p['lockSHA256']==LOCK_SHA and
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
 a.add_argument('--root',type=Path,required=True);a.add_argument('--major',type=int,required=True)
 a.add_argument('--notice',type=Path,required=True);a.add_argument('--report',type=Path,required=True)
 a.add_argument('--compare',type=Path);p=a.parse_args()
 try:fingerprint(p.root.resolve(),p.major,p.notice,p.report,p.compare)
 except (ValueError,KeyError,TypeError,OSError,tarfile.TarError,subprocess.SubprocessError) as e:sys.exit('DENIED: '+str(e))
