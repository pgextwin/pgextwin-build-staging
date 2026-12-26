"""Offline, pinned snapshot only. Never consumes grants or issues a verdict."""
import hashlib
import json
import sys
from pathlib import Path

HEAD = '095ebfc6f48b97d6163b190e1e4e95f8feb2608f'
PINS = {
    'verifier': '9d4e83c02fcde6ab1be65fc00cb458350bedd5fe7732cc858f4d102c05166e77',
    'spec': '3e2f30c7fb0d9fc896aff8c9117688943ab00cdca3a28419d2d06f09eb1d0734',
    'closure': '5bb969c22d2f6603b805f253b20d96a1162b19aafb547ca2f8a9d641fe051593',
    'recipes': '2a5fac1c554522f33a35c33d7e997040bb8c70a1bc3b04a155fad7698fb497c1',
    'corrected': '3402040e0159abe6854d132a3cae6f48e964b752f70ebcb7ecd682ec2ae5c645',
}
ABSENT = ('producer', 'recipeBinding', 'licenseVerificationBinding',
          'correctedSpdxAdoption', 'ownerApproval', 'cleanRepoReceipt')


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, key):
    raw = path.read_bytes()
    require(sha(raw) == PINS[key], key)
    return raw


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def generate(root, selected, recipes, inventory):
    fixed = root / 'fixed-commits'
    pairs = root / 'final-83-pairs'
    verifier = pinned(fixed / 'verify-notice-final-closure.py', 'verifier')
    api = {'__name__': 'offline664'}
    exec(compile(verifier, 'fixed664', 'exec'), api)
    groups = json.loads(pinned(fixed / 'spec-input-lock.json', 'spec'))['groups']
    blobs = {g['extension']: g['manifestBlob'] for g in groups}
    plan = [json.loads(line) for line in pinned(recipes, 'recipes').splitlines()]
    by_slot = {r['slot']: r for r in plan}
    lines = pinned(inventory / 'corrected.sha256', 'corrected').decode().splitlines()
    hashes = {name: digest for digest, name in map(str.split, lines)}
    rows = []
    for item in json.loads(pinned(root / 'closure-83-slots.json', 'closure')):
        slot, ext, pg = item['slot'], item['extension'], item['pgMajor']
        proof = item['closureProof']
        require(proof['finalNoticeComponentMatched'] and not proof['fixtureOnly']
                and not proof['finalProductionZipClosed'], slot)
        recipe = by_slot.pop(slot)
        require(recipe['dispatchTarget']['expected_commit'] == HEAD, slot)
        raw = (selected / (ext + '.json')).read_bytes()
        require(api['git_blob_sha1'](raw) == blobs[ext], slot)
        manifest = json.loads(raw)
        stem = f'{ext}-pg{pg}'
        archive = (pairs / (stem + '.zip')).read_bytes()
        digest = sha(archive)
        require(digest == item['zip']['outer']['sha256'], slot)
        members = api['read_zip_entries'](archive)
        name = stem + '.spdx.json'
        spdx = (inventory / 'corrected' / name).read_bytes()
        require(sha(spdx) == hashes.pop(name), slot)
        status = api['verify_checksum_and_spdx'](
            (pairs / (stem + '.zip.sha256')).read_bytes(), spdx, digest,
            stem + '.zip', ext, pg, manifest, members)
        require(status['sha256SidecarOk'] and status['sbomSidecarLinked'], slot)
        files = json.loads(spdx)['files']
        require(len(files) == len(members) and
                {f['fileName'] for f in files} == set(members), slot)
        for f in files:
            data = members[f['fileName']]
            checks = {c['algorithm']: c['checksumValue'] for c in f['checksums']}
            require(checks['SHA256'] == sha(data) and
                    checks['SHA1'] == hashlib.sha1(data).hexdigest(), slot)
        notices = api['zip_only_notices'](api['manifest_files_for_pg'](manifest, pg))
        require(len(notices) == item['declarations']['zipOnlyTotal'] > 0, slot)
        roster = {n: sha(members[n]) for n in notices}
        rows.append(dict(slot=slot, zipSha256=digest, correctedSpdxSha256=sha(spdx),
                         recipeSha256=recipe['frozenRecipeAndSourcePins']['effectiveRecipeSha256'],
                         licenseSetSha256=sha(encode(roster)), fileCount=len(files),
                         noticeCount=len(roster), **dict.fromkeys(ABSENT)))
    require(len(rows) == len(plan) == len(lines) == 83 and not by_slot and not hashes, 'scope')
    return rows


def check(rows, expected):
    require(encode(rows) == encode(expected), 'snapshot mismatch')
    require(all(r[k] is None for r in rows for k in ABSENT), 'unsupported evidence')
    keys = ('zipSha256', 'correctedSpdxSha256', 'recipeSha256', 'licenseSetSha256')
    return dict(head=HEAD, pins=PINS, manifestSha256=sha(encode(rows)),
                slots=len(rows), componentMatched=len(rows),
                inputs={k: sum(bool(r[k]) for r in rows) for k in keys},
                formalEvidence={k: sum(r[k] is not None for r in rows) for k in ABSENT},
                files=sum(r['fileCount'] for r in rows),
                notices=sum(r['noticeCount'] for r in rows),
                priorFinalProductionZipClosed=0, priorExit=2, status='HOLD')


if __name__ == '__main__':
    if len(sys.argv) != 7 or sys.argv[1] not in ('generate', 'check'):
        sys.exit('binding.py generate|check ROOT SELECTED RECIPES INVENTORY MANIFEST')
    expected = generate(*map(Path, sys.argv[2:6]))
    target = Path(sys.argv[6])
    if sys.argv[1] == 'generate':
        target.write_bytes(encode(expected))
    else:
        require(target.read_bytes() == encode(expected), 'noncanonical or altered manifest')
        print(json.dumps(check(json.loads(target.read_bytes()), expected), indent=2))
