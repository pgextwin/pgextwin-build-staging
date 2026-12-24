#!/usr/bin/env python3
"""Offline readback of already-supplied ZIP. Does not download, extract or execute anything."""
import argparse, hashlib, io, json, re, stat, struct, sys, zipfile
from pathlib import Path

def need(ok,reason):
    if not ok: raise ValueError(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def j(b):
    def unique(rows):
        x={}
        for k,v in rows:
            need(k not in x,'duplicate JSON key')
            x[k]=v
        return x
    return json.loads(b,object_pairs_hook=unique)
def zip_members(b,names,cap):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        info=z.infolist()
        need(len(info)==len(names)==len(set(i.filename.casefold() for i in info)) and {i.filename for i in info}==set(names),
             'not exact fixed ZIP roster')
        need(sum(i.file_size for i in info)<=cap and all(not i.is_dir() and not (i.flag_bits&1) and
            stat.S_IFMT(i.external_attr>>16) in {0,stat.S_IFREG} for i in info),'bounds/type/encryption')
        need(z.testzip() is None,'ZIP member CRC')
        return {n:z.read(n) for n in names}
def amd64_pe(b,dll):
    need(64<=len(b) and b[:2]==b'MZ','DOS PE stub missing')
    q=int.from_bytes(b[0x3c:0x40],'little')
    need(64<=q<=len(b)-26 and b[q:q+4]==b'PE\0\0','PE signature or position')
    machine=int.from_bytes(b[q+4:q+6],'little')
    flags=int.from_bytes(b[q+22:q+24],'little')
    magic=int.from_bytes(b[q+24:q+26],'little')
    need(machine==0x8664 and magic==0x20b and bool(flags&0x2000)==dll and flags&0x2,'not expected AMD64 DLL/EXE')
    return 'AMD64'
def describe(p,b):
    need(len(b)==p['outerBytes'] and 'sha256:'+sha(b)==p['digest'],'outer artifact bytes or SHA mismatch')
    package,spdx=p['packageName'],p['spdxName']
    outer=zip_members(b,[package,spdx,'SHA256SUMS.txt'],8<<20)
    hashed={n:sha(outer[n]) for n in (package,spdx)}
    need(sorted(outer['SHA256SUMS.txt'].decode('ascii').splitlines())==sorted(h+'  '+n for n,h in hashed.items()),'embedded SHA256SUMS does not bind package/SPDX')
    for n,k in ((package,'knownPackageSHA256'),(spdx,'knownSpdxSHA256')):
        need(p[k] is None or hashed[n]==p[k],n+' previous fixed digest mismatch')
    need(p['knownPackageBytes'] is None or len(outer[package])==p['knownPackageBytes'],'inner package byte mismatch')
    need(j(outer[spdx]).get('spdxVersion')=='SPDX-2.3','SPDX version mismatch')
    members=zip_members(outer[package],p['requiredMembers'],32<<20)
    actual={n:{'sha256':sha(s),'bytes':len(s)} for n,s in sorted(members.items())}
    need(sha(outer['SHA256SUMS.txt'])==p['knownChecksumManifestSHA256'] and len(outer[spdx])==p['knownSpdxBytes'],'manifest/SPDX changed')
    need(all(actual[n]['bytes']==nbytes for n,nbytes in p['fixedMemberSizes'].items()),'inner member sizes changed')
    for member,variants in p['fixedMemberSHA256Options'].items():
        need(actual[member]['sha256'] in variants,'pinned original member mismatch '+member)
    sp=j(outer[spdx])
    dll='lib/pg_failover_slots.dll'
    need(sum(x['fileName']==dll and any(ch['algorithm']=='SHA256' and ch['checksumValue']==actual[dll]['sha256'] for ch in x.get('checksums',[])) for x in sp.get('files',[]))==1,'SPDX DLL digest')
    for member in p['nativeMembers']:
        actual[member]['peMachine']=amd64_pe(members[member],member.endswith('.dll'))
    for n,digest in p['expectedNoticeSHA256'].items():
        need(actual[n]['sha256']==digest,'notice SHA mismatch '+n)
    info=j(members['PACKAGE-INFO.json'])
    need(info['package']['name']==p['upstream']['repository'].split('/')[-1] or f"share/extension/{info['package']['name']}.control" in members,
         'PACKAGE-INFO package name not backed by bytes')
    # Canonical Windows naming plus exact package roster handles all three source repos.
    need(package.startswith(info['package']['name']+'-') and info['package']['platform']=='windows' and info['package']['architecture']=='x64' and
         info['upstream']==p['upstream'] and info['postgresql']['major']==p['major'] and info['postgresql']['testedVersion']==p['pgVersion'] and
         info['source']['packagingRepository']==p['repo'] and info['source']['packagingCommit']==p['head'] and
         info['workflowRun']['id']==p['run'] and info['workflowRun']['attempt']==p['attempt'] and
         info['workflowRun']['ref']=='refs/heads/'+p['ref'],'PACKAGE-INFO provenance/PG mismatch')
    return {'scope':'LOCAL_PRESERVED_WINDOW_PACKAGE_BYTES_ONLY','artifactId':p['artifactId'],'repo':p['repo'],
        'run':p['run'],'job':p['job'],'attempt':p['attempt'],'ref':p['ref'],'head':p['head'],
        'verbatimOuterSHA256':sha(b),'outerBytes':len(b),'archiveCRCOk':True,'spdxAndZipDigests':hashed,
        'sha256sumsFileSHA256':sha(outer['SHA256SUMS.txt']),'packageMemberSHA256AndSizes':actual,
        'nativeExportsAndImportsCheckedHere':False,'standaloneSpdxSemanticValidationHere':False,
        'sdkReadbackCoveredByThisScript':False,'windowsRuntimeMeasured':False,'productAcceptance':False}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('original_zip',type=Path)
    args=ap.parse_args()
    try:
        p=j(Path(__file__).with_name('pin.json').read_bytes())
        print(json.dumps(describe(p,args.original_zip.read_bytes()),indent=2))
    except (OSError,KeyError,TypeError,ValueError,RuntimeError,zipfile.BadZipFile) as e:
        print('DENIED: '+str(e),file=sys.stderr)
        return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
