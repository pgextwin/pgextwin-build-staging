"""Offline repair inventory only. Never writes a reviewed lock."""
import hashlib, json, pathlib, re, sys
root = pathlib.Path(sys.argv[1])
def read(path):
    return (root / path).read_bytes()
def digest(path):
    return hashlib.sha256(read(path)).hexdigest()
q = 'extensions/q3c/'
recipe = json.loads(read(q+'extension.json'))
profile = json.loads(read(q+'corresponding-source.json'))
assert recipe['postgresql']['majors'] == list(range(15,20))
assert recipe['upstream']['commit'] == profile['upstreamCommit']
assert digest(q+'licenses/COPYING') == profile['upstreamFilesSHA256']['COPYING']
files = recipe['packaging']['files']
assert len({f['destination'] for f in files if 'install' in f['targets']}) == 22
src = 'SOURCES/q3c-2.0.6-corresponding-source.zip'
for dest, path in [(src,src.split('/')[1]),('LICENSE','licenses/COPYING'),('NOTICE','licenses/NOTICE')]:
    assert [(f['path'],f['targets']) for f in files if f['destination']==dest] == [(path,['zip'])]
for path in [q+'licenses/NOTICE','THIRD-PARTY-NOTICES.md',q+'extension.json']:
    assert src.encode() in read(path) and b'GPL-2.0-or-later' in read(path)
controls = set(profile['correspondingBuildFiles'])
workflow = read('.github/workflows/build-extension.yml').decode()
calls = set(re.findall(r'scripts/[\w.-]+\.(?:ps1|py)\b',workflow))
missing = sorted(p for p in controls if not (root/p).is_file())
inputs = sorted(calls-controls)
assert len(controls)==34 and len(missing)==2
assert inputs==['scripts/fetch-pinned-supply.py','scripts/upstream_source.py']
assert 'PGEXTWIN_Q3C_' not in workflow and 'post-finalize' not in workflow
print(json.dumps(dict(missing=missing,unlistedWorkflowScripts={p:digest(p) for p in inputs},
    recipeSHA256=digest(q+'extension.json'),slots=['q3c|'+str(i) for i in recipe['postgresql']['majors']]),indent=2))
