#!/usr/bin/env python3
"""Apply a reviewed definition only with the actual recovered NOTICE in an isolated Build checkout."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
CENTRAL = HERE.parent / 'pg_graphql-central-win32'
INPUT = json.loads((HERE/'execution-input.json').read_bytes())
spec = importlib.util.spec_from_file_location('static_supply', CENTRAL/'materialize_static_license_inputs.py')
supply = importlib.util.module_from_spec(spec)
spec.loader.exec_module(supply)

def need(value,msg):
    if not value:
        raise ValueError(msg)

def git(root,*args):
    return subprocess.check_output(['git','-C',str(root),*args],text=True).strip()

def read_json(path):
    return json.loads(path.read_bytes())

def write_json(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8',newline='\n')

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def verify_reference(central=CENTRAL):
    body = central / 'THIRD_PARTY_NOTICES.txt'
    evidence = read_json(central/'notice-supply-evidence.json')
    raw = supply.checked_bytes(body, {'sha256':INPUT['noticeSha256']})
    need(evidence['persistentAggregateSupplied'] is True and evidence['kind']=='generated-license-text-only' and
         evidence['sourceCommit']==INPUT['sourceCommit'] and evidence['sameRunVerifiedLicenseRefs']==14 and
         evidence['noticeSha256']==sha(raw) and evidence['noticeBytes']==len(raw) and
         evidence['formalInclusion'] is False and evidence['signature'] is False,
         'recovered true source/receipt binding differs')
    return body,evidence

def production_adapter(raw):
    text=raw.decode('utf-8')
    old='# Same exact successful candidate generator; never persist/export the aggregate.'
    need(old in text,'measured adapter preimage differs')
    text=text.replace(old,'# Reproduce the measured dependency license closure; keep the exact supplied original in packaging.',1)
    # The existing shared host captures Windows text using the platform decoder.
    # Keep child-native diagnostics on that boundary ASCII while retaining exit status.
    n='function N([string]$Exe,[string[]]$Argv) { & $Exe @Argv | Out-Host; if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" } }'
    need(n in text,'measured native invocation preimage differs')
    text=text.replace(n,'''function N([string]$Exe,[string[]]$Argv) {
    & $Exe @Argv 2>&1 | ForEach-Object { [regex]::Replace([string]$_, '[^\\x00-\\x7F]', '?') } | Out-Host
    if ($LASTEXITCODE -ne 0) { throw "$Exe exit $LASTEXITCODE" }
}''',1)
    marker=" $notices=@{licenseTexts="
    need(text.count(marker)==1,'measured NOTICE generator preimage differs')
    apply=""" # Compare content and crate identities, not absolute runner-path metadata.
 N python.exe @('-B',(Join-Path $PSScriptRoot 'compare-notice-closure.py'),(Join-Path $PSScriptRoot 'licenses/THIRD_PARTY_NOTICES.txt'),$notice)
"""
    text=text.replace(marker,apply+marker,1)
    return text.encode('utf-8')

def apply(build,upstream,expected_head,central=CENTRAL):
    head=git(build,'rev-parse','HEAD')
    need(head==expected_head,'Build HEAD differs from supplied current checkout identity')
    for path,want in INPUT['buildInterfaceBlobs'].items():
        need(git(build,'rev-parse','HEAD:'+path)==want,'Build interface changed: '+path)
    dest=build/INPUT['targetPath']
    need(not dest.exists(),'refusing existing extension definition')
    aggregate,evidence=verify_reference(central)
    with tempfile.TemporaryDirectory() as tmp:
        out=Path(tmp)/'candidate'
        status=supply.materialize(upstream,out,aggregate,refs=central/'static-license-references')
        need(status['completeStaticLicenseInputs'] and status['referenceBytesAvailable']==14,
             'existing K4 source supply incomplete')
        decl=read_json(out/'extension.template.with-static-licenses.json')
        rows=decl['license']['files']
        committed=next(x for x in rows if x['repositoryPath']=='licenses/THIRD_PARTY_NOTICES.txt')
        # Existing K4 packaging-origin: use the exact committed original bytes.
        # The adapter still checks generated texts/identities against that original.
        committed['origin']='packaging'
        committed.pop('generatedSource')
        committed.pop('generatedPath')
        need(len(rows)==14 and len(decl['packaging']['files'])==17 and decl['postgresql']['majors']==[15,16,17,18],
             'existing package roster or scope differs')
        # The formal finalizer already requires these six compatibility fields.
        decl['packaging']['packageInfo'] = [
            "pg_graphql {version}",
            "Upstream repository: {upstreamRepository}",
            "Upstream ref: {upstreamRef}",
            "Upstream commit: {upstreamCommit}",
            "PostgreSQL major: {pgMajor}",
            "PostgreSQL tested: {pgTested}",
            "Architecture: {architecture}",
        ]
        dest.mkdir()
        shutil.copytree(out/'licenses',dest/'licenses')
        shutil.copytree(central/'tests',dest/'tests')
        shutil.copyfile(central/'central-input.json',dest/'central-input.json')
        shutil.copyfile(HERE/'compare-notice-closure.py',dest/'compare-notice-closure.py')
        (dest/'adapter.ps1').write_bytes(production_adapter((central/'adapter.ps1').read_bytes()))
        (dest/'.gitattributes').write_text('licenses/* -text\n/licenses/THIRD_PARTY_NOTICES.txt -diff\n',encoding='utf-8',newline='\n')
        write_json(dest/'extension.json',decl)
        write_json(dest/'notice-supply-evidence.json',evidence)
        for row in rows:
            if 'sha256' in row:
                need(sha((dest/row['repositoryPath']).read_bytes())==row['sha256'],'K4 placement differs')
    return {'candidateOnly':True,'buildBase':head,'targetPath':INPUT['targetPath'],'licenseReferences':14,
            'installMembers':3,'packageMapMembersBeforePackageInfo':17,'productionDispatchPerformed':False}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--build-root',type=Path,required=True)
    p.add_argument('--upstream-dir',type=Path,required=True)
    p.add_argument('--expected-build-head',required=True)
    a=p.parse_args()
    print(json.dumps(apply(a.build_root.resolve(),a.upstream_dir.resolve(),a.expected_build_head),sort_keys=True))
if __name__=='__main__':
    main()
