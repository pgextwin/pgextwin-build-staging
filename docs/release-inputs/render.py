"""Render a review appendix from local public manifests and a historical v4 snapshot."""
import hashlib
import json
from pathlib import Path
import re
import sys

root, snapshot = map(Path, sys.argv[1:])
raw = snapshot.read_bytes()
feed = json.loads(raw)
if feed['schemaVersion'] != 'pgextwin-signed-catalog-feed/v4':
    raise ValueError('Expected historical v4 data')
plan = {}
for path in sorted(root.glob('extensions/*/extension.json')):
    ext = json.loads(path.read_bytes())
    name = ext['name']
    majors = sorted(ext['postgresql']['majors'])
    if (name != path.parent.name or name in plan or not majors
            or len(set(majors)) != len(majors) or set(majors) - set(range(15, 20))):
        raise ValueError(path)
    u = ext['upstream']
    versions = {m: u.get('perPostgresql', {}).get(str(m), u)['version'] for m in majors}
    plan[name] = versions, majors
keys = {(n, m) for n, (_, majors) in plan.items() for m in majors}
if (len(plan), len(keys)) != (63, 296):
    raise ValueError('Unexpected scope')
latest = {}
for ext in feed['extensions']:
    if ext['origin'] != 'central':
        continue
    for release in ext['releases']:
        for p in release['packages']:
            if release['origin'] != 'central' or p['origin'] != 'central' or not p['isLatest']:
                continue
            key = ext['extension'], int(p['pgMajor'])
            if (key in latest or release['releaseTag'] != ext['latestReleaseTag']
                    or not re.fullmatch('[0-9a-f]{64}', p['sha256'])
                    or not p['assetId'] or not p['downloadUrl'].endswith('/' + p['asset'])):
                raise ValueError(key)
            latest[key] = p['version']
common = keys & latest.keys()
same = {k for k in common if latest[k] == plan[k[0]][0][k[1]]}
print('# Windows x64 release notes · unpublished draft appendix\n')
print('Planned scope covers 63 extensions and 296 PostgreSQL combinations.')
print('Versions come from build manifests. Historical matches convey no release eligibility.\n')
print('CLI feed source: https://pgextwin.github.io/catalog/feed/v1/current.json\n')
print('Historical catalog commit', feed['catalogCommit'], '· JSON SHA-256', hashlib.sha256(raw).hexdigest())
print()
print(f'{len(latest)} historical latest central packages. {len(common)}/296 keys overlap, '
      f'{len(same)}/296 also match version text. {len(keys-common)} absent, '
      f'{len(common-same)} version differences, {len(latest.keys()-keys)} outside scope.\n')
print('| Extension | Planned upstream | Planned PG | Historical PG at same version | Other version | Absent PG |')
print('|---|---|---|---|---|---|')
for n, (versions, majors) in sorted(plan.items()):
    version = ', '.join(dict.fromkeys(versions.values())) if len(set(versions.values())) == 1 else ', '.join(f'PG{m} {v}' for m, v in versions.items())
    def column(group):
        return ', '.join(str(m) for m in majors if (n, m) in group) or '—'
    print(f'| `{n}` | {version} | {column(keys)} | {column(same)} | {column(common-same)} | {column(keys-common)} |')
