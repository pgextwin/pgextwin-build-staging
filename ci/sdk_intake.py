#!/usr/bin/env python3
"""Read an already-held, exactly pinned Windows SDK. No extraction, installation, network, executable loading or CI."""
import sys,json,hashlib,re,zipfile,stat
from pathlib import Path
from collections import Counter
HERE=Path(__file__).resolve().parent
def require(v,reason):
 if not v:raise ValueError(reason)
def streamsha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def scan(path,row,required):
 require(path.name==row['archive'] and path.is_file(),'incorrect archive name or type')
 require(path.stat().st_size==row['bytes'] and streamsha(path)==row['archiveSha256'],'archive digest or size')
 result={};header={};generic_lf=None
 with zipfile.ZipFile(path) as z:
  byname={}
  for i in z.infolist():
   k=i.filename.replace('\\','/').casefold();byname.setdefault(k,[]).append(i)
  for rel in required:
   name='pgsql/'+rel; hits=byname.get(name.casefold(),[])
   require(len(hits)==1 and hits[0].filename==name and not hits[0].is_dir(),'missing, duplicate or aliased member: '+rel)
   inf=hits[0];require(not stat.S_ISLNK(inf.external_attr>>16) and inf.flag_bits & 1 == 0 and 0<inf.file_size<=64*1024*1024,'unexpected member type or size: '+rel)
   b=z.read(inf);digest=hashlib.sha256(b).hexdigest()
   if rel in row['preservedMemberDigests']:require(row['preservedMemberDigests'][rel]=={'bytes':len(b),'sha256':digest},'known member mismatch: '+rel)
   result[rel]=dict(bytes=len(b),sha256=digest)
   if rel.endswith('.h'):header[rel]=b.decode('latin1')
   if rel=='include/server/port/atomics/generic.h':generic_lf=hashlib.sha256(b.replace(b'\r\n',b'\n')).hexdigest()
   if rel.endswith('.exe'):
    require(b[:2]==b'MZ' and len(b)>=64,'bad PE')
    off=int.from_bytes(b[60:64],'little');require(off+26<=len(b) and b[off:off+6]==b'PE\0\0d\x86' and b[off+24:off+26]==b'\x0b\x02','not an AMD64 PE32+')
   if rel=='lib/postgres.lib':require(b.startswith(b'!<arch>\n'),'not an archive library')
 cfg=header['include/server/pg_config.h'];m=re.findall(r'(?m)^\s*#\s*define\s+PG_VERSION_NUM\s+([0-9]+)\s*$',cfg)
 require(m==[str(row['versionNum'])],'PG version header mismatch')
 typ=header['include/server/utils/typcache.h'];dom=re.findall(r'\bDomainHasConstraints\s*\(([^;{}]*)\)\s*;',typ)
 require(len(dom)==1,'no unique domain prototype')
 arr=header['include/server/utils/array.h']
 return dict(scope='OFFLINE_SDK_HEADER_EVIDENCE_ONLY',major=row['major'],archiveSHA256=row['archiveSha256'],versionNum=row['versionNum'],memberCount=len(result),members=result,features={'domainPrototype':' '.join(dom[0].split()),'bitmapDeclaresBits8':bool(re.search(r'\bbits8\s*\*\s*nullbitmap',arr)),'bitmapDeclaresUint8':bool(re.search(r'\buint8\s*\*\s*nullbitmap',arr)),'normalizedGenericAtomicsSHA256':generic_lf},readyForActions=False,productAcceptance=False)
