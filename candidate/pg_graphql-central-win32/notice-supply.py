#!/usr/bin/env python3
"""Export and recover the existing exact Windows-generated license text."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile

HERE = Path(__file__).resolve().parent
BODY = 'THIRD_PARTY_NOTICES.txt'
BINDING = 'notice-binding.json'
RECEIPT = 'candidate-probe-receipt.json'
EVIDENCE = 'notice-supply-evidence.json'
CONFIG = json.loads((HERE / 'central-input.json').read_bytes())
PIN = json.loads((HERE / 'static-license-input.json').read_bytes())
PRIOR_HEAD = 'ee4a424872d8625ebfd20a40782be5dc676cad16'
PRIOR_RUN = 52436396402

def need(value, msg):
    if not value:
        raise ValueError(msg)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2) + '\n').encode()

def binding(r, body, head, run):
    need(re.fullmatch('[0-9a-f]{40}', head) and int(run) > 0, 'dispatch identity missing')
    need(r['candidateCommit'] == head and r['sourceCommit'] == CONFIG['sourceCommit'] and
         r['extension'] == 'pg_graphql' and r['pgMajor'] == 18 and r['arch'] == 'x64' and
         r['stage'] == 'complete' and r['success'] is True and r['candidateOnly'] is True and
         r['formalInclusion'] is False and r['signature'] is False, 'existing candidate identity differs')
    c, e, n, s, lock = (r[k] for k in ('centralContract','centralEntry','notices','staticLicenseSupply','lock'))
    need(lock['sha256'] == CONFIG['lockSha256'] and lock['packages'] == CONFIG['lockPackages'],
         'fixed Cargo.lock differs')
    need(n['licenseTexts'] == CONFIG['noticeTexts'] and n['licenseJsonSha256'] == CONFIG['aboutJsonSha256'] and
         n['noticeSha256'] == s['aggregateSha256'] == sha(body) == PIN['aggregate']['sha256'],
         'exact historical aggregate bytes differ')
    need(s['sameRunnerReferences'] == s['exactPayloadReferences'] == c['verifiedLicenseReferences'] == 14 and
         s['scratchRemoved'] is True and s['persistentAggregateSupplied'] is False and
         c['existingK4'] is True and c['existingCentralMap'] is True and c['smokePassed'] is True and
         c['functionalScenarios'] == 3 and c['exactZipPlacements'] == r['zip']['members'] == 17 and
         c['exactInstallPlacements'] == 3 and c['actualDriverStageMembers'] == 18 and
         e['adapterBoundaryUsed'] is True and e['smokeBoundaryUsed'] is True and
         r['zip']['uploaded'] is False and c['formalPackageReady'] is False,
         'existing same-run K4, placement or smoke is incomplete')
    return {'kind':'generated-license-text-only','candidateOnly':True,'head':head,'runId':int(run),
            'sourceCommit':CONFIG['sourceCommit'],'pgMajor':18,'lockSha256':lock['sha256'],
            'lockPackages':lock['packages'],'noticeSha256':sha(body),'noticeBytes':len(body),
            'licenseTexts':n['licenseTexts'],'licenseJsonSha256':n['licenseJsonSha256'],
            'sameRunVerifiedLicenseRefs':14,'priorSuccessfulRun':PRIOR_RUN,'priorSuccessfulHead':PRIOR_HEAD,
            'persistentAggregateSupplied':False,'formalInclusion':False,'signature':False}

def export(root, payload, out, r, head, run):
    root, payload = root.resolve(), payload.resolve()
    need(root.name == 'bounded-probe-pg_graphql' and
         payload == (HERE / 'build').resolve() and
         out.parent.resolve() == root.parent and out.name == 'pg-graphql-notice-supply' and not out.exists(),
         'incorrect or occupied export scope')
    a = payload / 'licenses' / BODY
    b = root / 'central-mapped-payload/licenses' / BODY
    need(a.is_file() and b.is_file() and not a.is_symlink() and not b.is_symlink(), 'aggregate missing')
    body = a.read_bytes()
    need(body == b.read_bytes(), 'adapter/verified package bytes differ')
    meta = binding(r, body, head, run)
    # Only two explicit members, never raw executable, package, database, or source archive.
    out.mkdir()
    (out / BODY).write_bytes(body)
    (out / BINDING).write_bytes(encoded(meta))
    return meta

def archive(raw, members, expected):
    need(sha(raw) == expected, 'artifact digest differs')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(sorted(z.namelist()) == sorted(members) and z.testzip() is None, 'artifact roster or CRC differs')
        return {n:z.read(n) for n in members}

def recover(artifact, receipt, head, run, archive_sha, receipt_sha, output=HERE):
    data = archive(artifact, [BODY,BINDING], archive_sha)
    r = json.loads(archive(receipt, [RECEIPT], receipt_sha)[RECEIPT].decode('utf-8-sig'))
    need(r['cleanup'] is True and r['noticeSupply']['generatedBodyExported'] is True,
         'successful cleanup and explicit export required')
    meta = binding(r, data[BODY], head, run)
    need(json.loads(data[BINDING]) == r['noticeSupply']['binding'] == meta,'artifact/receipt binding mismatch')
    evidence = dict(meta, persistentAggregateSupplied=True,
                    artifactSha256=archive_sha,receiptArtifactSha256=receipt_sha)
    files = [(output / BODY, data[BODY]),(output/EVIDENCE,encoded(evidence))]
    for p, raw in files:
        if p.exists():
            need(p.is_file() and not p.is_symlink() and p.read_bytes() == raw,'refusing different existing original')
    for p, raw in files:
        if not p.exists():
            with p.open('xb') as f:
                f.write(raw)
    return evidence

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='command',required=True)
    e=sub.add_parser('export')
    for k in ('owned-root','payload','export-dir','result-json'):
        e.add_argument('--'+k,type=Path,required=True)
    m=sub.add_parser('materialize')
    for k in ('artifact-zip','receipt-zip'):
        m.add_argument('--'+k,type=Path,required=True)
    for k in ('artifact-sha256','receipt-sha256'):
        m.add_argument('--'+k,required=True)
    for o in (e,m):
        o.add_argument('--head',required=True)
        o.add_argument('--run-id',type=int,required=True)
    a=p.parse_args()
    if a.command=='export':
        result=export(a.owned_root,a.payload,a.export_dir,json.loads(a.result_json.read_bytes()),a.head,a.run_id)
    else:
        result=recover(a.artifact_zip.read_bytes(),a.receipt_zip.read_bytes(),a.head,a.run_id,a.artifact_sha256,a.receipt_sha256)
    print(json.dumps(result,sort_keys=True))

if __name__=='__main__':
    main()
