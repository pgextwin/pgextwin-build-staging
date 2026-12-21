#!/usr/bin/env python3
"""Build and verify the complete corresponding source carried in every Q3C ZIP."""
import argparse,hashlib,io,json,re,zipfile,sys
from pathlib import Path,PurePosixPath

MEMBER='q3c-2.0.6/'
GENERATED={'generated/q3c-version.h','generated/dump.c','generated/q3c.c'}
VERSION=b'#define Q3C_VERSION "2.0.6"\n'
MAX=8*1024**2
MAX_EXPANDED=16*1024**2
def h(x):return hashlib.sha256(x).hexdigest()
def req(v,msg):
 if not v:raise ValueError(msg)
def safe(n):
 p=PurePosixPath(n)
 return not p.is_absolute() and p.as_posix()==n and all(x not in ('..','.') for x in p.parts) and re.fullmatch(r'[A-Za-z0-9._/-]+',n) is not None
def member_ok(i):
 mode=(i.external_attr>>16)&0o170000
 return not i.is_dir() and mode in (0,0o100000) and not i.flag_bits&1
def raw_dump(b,m):
 # Windows CRT text output may use CRLF. Generator structure and every integer are fixed.
 b=b.replace(b'\r\n',b'\n')
 req(h(b)==m['dumpRawLfSHA256'],'generated table source differs from independently reproduced fixed upstream generator')
 # Insert whitespace only at the boundary of the constant macro arguments.
 return b.replace(b'),Q3C_CONST(',b'),\nQ3C_CONST(')
def reverse_dump(b,m):
 original=b.replace(b'),\nQ3C_CONST(',b'),Q3C_CONST(')
 req(h(original)==m['dumpRawLfSHA256'] and raw_dump(original,m)==b,'altered generated compiler input')
 return original
def export_glue(source,sql,functions):
 names={s.encode() for s in functions}
 official=set(re.findall(rb"'MODULE_PATHNAME',\s*'(\w+)'",sql))
 req(names==official and len(names)==22 and names==set(re.findall(rb'PG_FUNCTION_INFO_V1\(\s*(\w+)\s*\)',source)), 'unexpected upstream SQL entry-point roster')
 hit=set()
 def fix(m):
  f=m.group(1)
  if f not in names:return m.group()
  req(f not in hit,'duplicate Q3C forward declaration')
  hit.add(f)
  return b'PGDLLEXPORT '+m.group()
 out=re.sub(rb'(?m)^Datum ([A-Za-z0-9_]+)\(PG_FUNCTION_ARGS\);$',fix,source)
 req(hit==names,'missing Q3C forward declaration')
 return out

def layout(m):
 names={f'upstream/{p}' for p in m['upstreamFilesSHA256']}|{f'windows-build/{p}' for p in m['correspondingBuildFiles']}|GENERATED
 req(all(safe(p) for p in names) and len(names)==len({p.casefold() for p in names}), 'unsafe or colliding corresponding-source paths')
 return names
def verify(r,m,data):
 req(0<len(data)<=MAX,'corresponding source archive out of bounds')
 expected=layout(m)
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  members=z.infolist()
  by={i.filename.removeprefix(MEMBER):i for i in members if i.filename.startswith(MEMBER)}
  req(set(by)==expected and len(by)==len(members) and all(member_ok(i) for i in by.values()) and sum(i.file_size for i in members)<=MAX_EXPANDED and z.testzip() is None,'incomplete/mismatched corresponding-source archive')
  for p,d in m['upstreamFilesSHA256'].items():req(h(z.read(by['upstream/'+p]))==d,'mismatched original corresponding file: '+p)
  for p in m['correspondingBuildFiles']:req(z.read(by['windows-build/'+p])==(r/p).read_bytes(),'different corresponding build script: '+p)
  req(z.read(by['generated/q3c-version.h'])==VERSION,'different generated compiler version header')
  c=export_glue(z.read(by['upstream/q3c.c']),z.read(by['upstream/scripts/q3c--2.0.6.sql']),json.loads((r/'extensions/q3c/exports.json').read_bytes())['functions'])
  req(z.read(by['generated/q3c.c'])==c,'changed Q3C export glue')
  b=z.read(by['generated/dump.c']);reverse_dump(b,m)
  req(max(map(len,b.splitlines()))<4096,'unsafe C source line length')
def make(r,m,u,out,dump,ver,native):
 b=dump.read_bytes()
 req(ver.read_bytes()==VERSION,'unexpected compiler version header')
 reverse_dump(b,m)
 files={f'upstream/{k}':(u/k).read_bytes() for k in m['upstreamFilesSHA256']}
 files.update({f'windows-build/{k}':(r/k).read_bytes() for k in m['correspondingBuildFiles']})
 files.update({'generated/dump.c':b,'generated/q3c-version.h':VERSION,'generated/q3c.c':native.read_bytes()})
 req(set(files)==layout(m) and sum(map(len,files.values()))<=MAX_EXPANDED,'source archive too large or incomplete')
 with zipfile.ZipFile(out,'x') as z:
  for k,v in sorted(files.items()):
   i=zipfile.ZipInfo(MEMBER+k,(2026,12,21,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
   z.writestr(i,v,zipfile.ZIP_DEFLATED,compresslevel=9)
 verify(r,m,out.read_bytes())
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=('normalize','prepare-c','bundle','inspect'));p.add_argument('--root',type=Path,default=Path('.')); p.add_argument('--upstream',type=Path);p.add_argument('--raw',type=Path);p.add_argument('--dump',type=Path);p.add_argument('--version',type=Path);p.add_argument('--zip',type=Path);p.add_argument('--native',type=Path)
 x=p.parse_args(); m=json.loads((x.root/'metadata/q3c-rehearsal.json').read_bytes())
 if x.mode=='normalize':
  b=raw_dump(x.raw.read_bytes(),m)
  req(b.count(b'),\nQ3C_CONST(')>260000,'generated C boundary count differs')
  with x.dump.open('xb') as f:f.write(b)
  print('Q3C_GENERATOR_OK normalizedSHA256='+h(b))
 elif x.mode=='prepare-c':
  c=export_glue((x.upstream/'q3c.c').read_bytes(),(x.upstream/'scripts/q3c--2.0.6.sql').read_bytes(),json.loads((x.root/'extensions/q3c/exports.json').read_bytes())['functions'])
  with x.native.open('xb') as f:f.write(c)
  print('Q3C_MSVC_SOURCE_OK declarations=22 sha256='+h(c))
 elif x.mode=='bundle':
  make(x.root,m,x.upstream,x.zip,x.dump,x.version,x.native)
  print(f'Q3C_CORRESPONDING_SOURCE_OK upstream={len(m["upstreamFilesSHA256"])} buildInputs={len(m["correspondingBuildFiles"])} sha256={h(x.zip.read_bytes())}')
 else:verify(x.root,m,x.zip.read_bytes());print('Q3C_CORRESPONDING_SOURCE_VERIFIED sha256='+h(x.zip.read_bytes()))
if __name__=='__main__':
 try:main()
 except (OSError,ValueError,TypeError,KeyError,zipfile.BadZipFile) as e:sys.exit('DENIED: '+str(e))
