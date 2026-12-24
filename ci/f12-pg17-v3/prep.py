"""Public-safe diagnostic staging. These two explicitly approved reads only."""
import hashlib, io, json, os, re, shutil, stat, subprocess, time, zipfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from intake import describe, amd64_pe
pin=json.loads(Path(__file__).with_name('pin.json').read_text())

def need(c,s):
    if not c: raise ValueError(s)
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get_capsule(expected,pin,epoch=None):
    z=expected.split(':')
    s=pin['sdkMetadata']
    now=int(time.time()) if epoch is None else epoch
    need(len(z)==8 and z[:2]==['v1',pin['diagnosticScope']] and z[2]==os.environ.get('GITHUB_SHA') and
         re.fullmatch('[0-9a-f]{40}',z[2]) and re.fullmatch('[1-9][0-9]{9}',z[3]) and -60<=now-int(z[3])<=900 and
         re.fullmatch('[0-9a-f]{64}',z[4]) and z[5]==s['expectedSHA256'] and
         z[6]==s['basebackupPin']['sha256'] and z[7]==str(s['basebackupPin']['bytes']),
         'fresh individual approvals and exact PG17 basebackup pin required')
    return {'preflightEpoch':int(z[3]),'authorizationSHA256':z[4],'basebackupSHA256':z[6],'basebackupBytes':int(z[7])}
def gh_api(path,out=None):
    a=['gh','api','--method','GET','-H','X-GitHub-Api-Version: 2022-11-28',path]
    if out:
        with out.open('xb') as f:subprocess.run(a,stdout=f,check=True,timeout=60)
    else:
        return json.loads(subprocess.check_output(a,timeout=30))
def files(z):
    seen=set();size=0;nfiles=0
    for m in z.infolist():
        n=m.filename.rstrip('/') if m.is_dir() else m.filename
        parts=n.split('/')
        need(n and not any(x in ('','.','..') or any(ord(c)<32 or c in ':\\*?"<>|' for c in x) or x.endswith((' ','.')) or x.split('.')[0].upper() in ('CON','NUL','AUX','PRN',*[f'COM{i}' for i in '123456789¹²³'],*[f'LPT{i}' for i in '123456789¹²³']) for x in parts),'unsafe archive path')
        fmode=stat.S_IFMT(m.external_attr>>16)
        need(fmode in (0,stat.S_IFDIR,stat.S_IFREG) and not m.flag_bits&1 and n.casefold() not in seen,'archive collision/type')
        seen.add(n.casefold());size+=m.file_size;nfiles+=1
        need(size<=3<<30 and nfiles<=30000,'expanded SDK bounds')
        if not m.is_dir():yield n,m
def main(base):
    c=get_capsule(os.environ.get('F12_SDK_PREFLIGHT',''),pin)
    need(os.environ.get('F12_ALLOW_EDB')=='true' and os.environ.get('F12_ALLOW_PRIOR')=='true','two approvals required before reads')
    second=int(time.time()); first=int(os.environ['F12_FIRST_CHECK_EPOCH']); issued=c['preflightEpoch']
    need(issued-60<=first<=second<=issued+900,'freshness interval including guard and prep')
    sdk=pin['sdkMetadata']; repo='repos/'+pin['repo']; aid=pin['artifactId']; aid_path=f'{repo}/actions/artifacts/{aid}'
    j=gh_api(aid_path); prov=j['workflow_run']
    need((j['id'],j['name'],j['size_in_bytes'],j['digest'],j['expired'])==(aid,pin['artifactName'],pin['outerBytes'],pin['digest'],False) and
         (prov['id'],prov['repository_id'],prov['head_sha'],prov['head_branch'])==(pin['run'],pin['repoId'],pin['head'],pin['ref']),'artifact metadata drift')
    run=gh_api(f"{repo}/actions/runs/{pin['run']}/attempts/1")
    need((run['id'],run['run_attempt'],run['head_sha'],run['event'],run['status'],run['conclusion'])==(pin['run'],1,pin['head'],'workflow_dispatch','completed','success'),'prior run provenance drift')
    orig=base/'F12-original.zip';gh_api(aid_path+'/zip',orig)
    detail=describe(pin,orig.read_bytes())
    need(detail['packageMemberSHA256AndSizes']['lib/pg_failover_slots.dll']['bytes']==pin['observedDllBytes'],'Muse DLL size mismatch')
    with zipfile.ZipFile(orig) as z:
        need(z.getinfo(pin['spdxName']).file_size==pin['knownSpdxBytes'],'Muse SPDX size mismatch')
        package_bytes=z.read(pin['packageName'])
    url=sdk['officialURL']; size=sdk['expectedBytes']; dest=base/sdk['fileName']
    need(url=='https://get.enterprisedb.com/postgresql/postgresql-17.12-4-windows-x64-binaries.zip' and
         (size,sdk['expectedSHA256'])==(386261230,'a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08'),'SDK origin/size pin drift')
    cmd=['curl.exe','-q','--fail','--silent','--show-error','--proto','=https','--connect-timeout','15','--max-time','180',
         '--max-filesize',str(size),'--write-out','%{http_code}|%{url_effective}','-o',str(dest),url]
    log=subprocess.run(cmd,check=True,timeout=185,capture_output=True,text=True)
    need(log.stdout=='200|'+url and dest.stat().st_size==size and sha(dest)==sdk['expectedSHA256'],'exact no-redirect SDK transfer mismatch')
    with zipfile.ZipFile(dest) as z:
        for n,m in files(z):
            if n.startswith(('pgsql/bin/','pgsql/share/','pgsql/lib/')):
                w=base/n;w.parent.mkdir(parents=True,exist_ok=True)
                with z.open(m) as f,w.open('xb') as o:shutil.copyfileobj(f,o)
    atom=dict(sdk['oldTrustedRuntimeAtoms']); atom['bin/pg_basebackup.exe']=sdk['basebackupPin']
    for n,x in atom.items():
        f=base/'pgsql'/n;need(f.stat().st_size==x['bytes'] and sha(f)==x['sha256'],'SDK executable pin mismatch '+n)
    observed={}
    for n in sdk['fullRuntimeAtoms']:
        f=base/'pgsql'/n
        need(f.is_file() and not f.is_symlink(),'missing runtime SDK executable '+n)
        tool_bytes=f.read_bytes()
        observed[n]={'path':str(f),'bytes':len(tool_bytes),'sha256':sha(f),'machine':amd64_pe(tool_bytes,False)}
    libpq=base/'pgsql/bin/libpq.dll'
    need(libpq.is_file() and not libpq.is_symlink(),'missing fixed archive libpq.dll')
    libpq_detail={'path':str(libpq),'bytes':libpq.stat().st_size,'sha256':sha(libpq),'machine':amd64_pe(libpq.read_bytes(),True)}
    bbPE=observed['bin/pg_basebackup.exe']['machine']
    need(set(observed)==set(sdk['fullRuntimeAtoms']),'runtime atoms incomplete')
    with zipfile.ZipFile(io.BytesIO(package_bytes)) as z:
        name='lib/pg_failover_slots.dll';destdll=base/'pgsql'/name
        with destdll.open('xb') as o:o.write(z.read(name))
        need(sha(destdll)==pin['museKnownPhysicalOriginalMemberSHA256'],'installed DLL mismatch')
    orig.unlink();dest.unlink()
    detail.update(sdkReadbackCoveredByThisScript=True,sdkArchiveSHA256=sdk['expectedSHA256'],sdkRuntimeBinarySHA256={k:v['sha256'] for k,v in observed.items()},sdkRuntimeDetails=observed,sdkLibpqDetails=libpq_detail,
                  sdkReceipt=c,sdkToolsEvidence=sdk['sdkToolsReadback'],basebackupPE=bbPE,
                  receiptChecksUTC={'first':first,'second':second},windowsRuntimeMeasured=False)
    (base/'staged.json').write_text(json.dumps(detail,indent=2))
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]).resolve())
