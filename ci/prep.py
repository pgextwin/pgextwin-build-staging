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
    need(len(z)==8 and z[:2]==['v2',pin['diagnosticScope']] and z[2]==os.environ.get('GITHUB_SHA') and
         re.fullmatch('[0-9a-f]{40}',z[2]) and re.fullmatch('[1-9][0-9]{9}',z[3]) and -60<=now-int(z[3])<=900 and
         re.fullmatch('[0-9a-f]{64}',z[4]) and z[5]==s['expectedSHA256'] and
         z[6]==s['basebackupPin']['sha256'] and z[7]==str(s['basebackupPin']['bytes']),
         'fresh individual approvals and exact PG15 basebackup pin required')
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
        raw=z.read(pin['packageName'])
    url=sdk['officialURL']; size=sdk['expectedBytes']; dest=base/sdk['fileName']
    need(url=='https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip' and
         (size,sdk['expectedSHA256'])==(376090444,'7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911'),'SDK origin/size pin drift')
    cmd=['curl.exe','-q','--fail','--silent','--show-error','--proto','=https','--connect-timeout','15','--max-time','180',
         '--max-filesize',str(size),'--write-out','%{http_code}|%{url_effective}','-o',str(dest),url]
    log=subprocess.run(cmd,check=True,timeout=185,capture_output=True,text=True)
    need(log.stdout=='200|'+url and dest.stat().st_size==size and sha(dest)==sdk['expectedSHA256'],'exact no-redirect SDK transfer mismatch')
    policy=sdk['runtimeMemberPolicy']
    fixed=dict(sdk['oldTrustedRuntimeAtoms']); fixed['bin/pg_basebackup.exe']=sdk['basebackupPin']
    need(set(policy['pinned'])==set(fixed),'wrong independent pins')
    names=set(policy['pinned']+policy['derivedFromExactArchive'])
    atom={}
    with zipfile.ZipFile(dest) as z:
        entries=list(files(z))
        for n,m in entries:
            if n.casefold() in {'pgsql/'+k for k in names}:
                k=n[6:].lower()
                body=z.read(m)
                match={'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'peMachine':amd64_pe(body, k.endswith('.dll'))}
                if k in fixed:
                    need((match['bytes'],match['sha256'])==(fixed[k]['bytes'],fixed[k]['sha256']),'SDK known runtime member drift '+k)
                atom[k]=match
            if n.startswith(('pgsql/bin/','pgsql/share/','pgsql/lib/')):
                w=base/n;w.parent.mkdir(parents=True,exist_ok=True)
                with z.open(m) as f,w.open('xb') as o:shutil.copyfileobj(f,o)
    need(set(atom)==names,'SDK runtime member roster mismatch')
    for n,x in atom.items():
        f=base/'pgsql'/n
        need(f.stat().st_size==x['bytes'] and sha(f)==x['sha256'],'SDK archive-versus-extracted member mismatch '+n)
    bbPE=atom['bin/pg_basebackup.exe']['peMachine']
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        name='lib/pg_failover_slots.dll';destdll=base/'pgsql'/name
        with destdll.open('xb') as o:o.write(z.read(name))
        need(sha(destdll)==pin['museKnownPhysicalOriginalMemberSHA256'],'installed DLL mismatch')
    detail.update(sdkReadbackCoveredByThisScript=True,sdkArchiveSHA256=sdk['expectedSHA256'],sdkRuntimeBinarySHA256={k:v['sha256'] for k,v in atom.items()},
                  sdkRuntimeMemberDetails=atom, sdkRuntimeMemberPolicy=policy, sdkReceipt=c,sdkToolsEvidence=sdk['sdkToolsReadback'],basebackupPE=bbPE,
                  receiptChecksUTC={'first':first,'second':second},windowsRuntimeMeasured=False)
    (base/'staged.json').write_text(json.dumps(detail,indent=2))
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]).resolve())
