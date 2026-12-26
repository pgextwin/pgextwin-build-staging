import hashlib
import json
from collections import Counter
from pathlib import Path
import re
import sys

if not __debug__:
    raise SystemExit('Run without -O')
m = json.loads(Path(__file__).with_name('manifest.json').read_bytes())
assert m['frozen'] == '095ebfc6f48b97d6163b190e1e4e95f8feb2608f'
assert m['verified'] == [2,2] and m['ready'] == [1,1] and m['catalogCommitsCreated'] == 0
b,c = m['build'],m['catalog']
for r, name, rid in [(b,'build',1512723678),(c,'catalog',1512723737)]:
    assert r['repo'] == name+'-clean-candidate' and r['id'] == rid
    assert r['private'] is True and r['visibility'] == 'private' and r['default_branch'] == 'main'
assert b['head'] == 'aadcc6230ae7fe091911a60e540c5bc1b0620034' and b['branches'] == ['main']
assert b['commits'] == 1 and b['parents'] == [] and b['stagingAncestors'] == b['tags'] == 0
assert not b['truncated'] and sum(b['layout'].values()) == b['files'] == 521
assert b['layout']['extensions'] == 474 and b['extensions'] == 63
assert c['size'] == c['files'] == c['commits'] == 0 and c['head'] is c['parents'] is None
assert c['branches'] == [] and c['commitsHTTP'] == c['treeHTTP'] == 409
assert m['nameMatches'] == dict(staging=[], permissionWait=[], privatePrep=[], secretLike=[])
matrix = m['matrix']
assert len(matrix) == 63 and all(v and sorted(set(v)) == v for v in matrix.values())
slots = Counter(int(i) for v in matrix.values() for i in v)
assert slots == {15:59,16:61,17:61,18:62,19:53} and sum(slots.values()) == 296
assert len(set(m['excluded'])) == len(m['excluded']) == 29 and set(matrix).isdisjoint(m['excluded'])
assert len(set(m['watch'])) == len(m['watch']) == 5 and set(m['watch']) <= set(matrix)
assert set(m['review']) == {'928','1073'} and len(m['inputSHA256']) == 3
files = {r['path']:r['sha256'] for r in m['files'] if r['source']}
assert len(files) == len(m['files']) == 58
assert all(re.fullmatch('[0-9a-f]{64}', h) for h in [*files.values(), *m['inputSHA256']])
assert files['site/data/not-included.json'] == m['inputSHA256'][2]
assert all(not Path(p).is_absolute() and '..' not in Path(p).parts and
           not p.startswith(('.github/', 'registry/', 'feed/', 'site/feed/')) for p in files)
views = ['README.md','README_ja.md','site/en/index.html','site/ja/index.html']
assert set(views + ['LICENSE','THIRD-PARTY-NOTICES.md','tools/registry-v1/compile_feed.py',
                    'site/data/central-preview.json','site/data/official-watch.json']) <= files.keys()
if len(sys.argv) > 1:
    root = Path(sys.argv[1])
    assert {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file()} == files
    for p in views:
        body = (root/p).read_text(encoding='utf8')
        assert all('('+i+')' in body for i in m['excluded'] + m['watch'])
        if p.endswith('.html'):
            assert 'noindex' in body
    print('Local hashes 58/58, bilingual views 4/4')
print('PASS pair 2/2, input 1/1, extensions 63/63, slots 296/296, exclusions 29/29, watch 5/5')
