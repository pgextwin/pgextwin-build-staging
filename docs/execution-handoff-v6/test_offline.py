"""Offline snapshot and optional source report checks."""
import hashlib
import json
from pathlib import Path
import sys

base = Path(__file__).resolve().parent
data = json.loads((base / 'manifest.json').read_text())
readme = (base / 'README.md').read_text()
numbers = [1186,1188,1191,1194,1195,1198,1200,1202,1205,1207,1209,1211,1213,1216,1219,1221,1224]
pins = data['drafts']
assert [p['number'] for p in pins] == numbers
assert hashlib.sha256(''.join(p['headRefOid'] for p in pins).encode()).hexdigest() == '52b4b3ec37ab64f2e2018f05f5fc016fceee12fbb1e195b382db5bae882b11df'
# Literal anchors from each numbered report, in item order.
anchors = [
    '2/2 1/1 0/1', '0/5 5/5', '0/180 180/180', '0/12 12/12',
    '0/83 6/83', '8 21 29/29', '0/4 4/4', '296/296 5/296 0/296 1/1',
    '68/79 0/6 0/79', '16/16', '7/7 26/26 18/19', '0/80 62/62',
    '189|66|255 212 1,080', '296/296', '8/8 254/255 Signing publication',
    '15/15 222/1080 194/250', '8/29 52/63 0/4 92/92 250/296'
]
for i, p in enumerate(pins, 1):
    assert p['item'] == i and p['state'] == 'OPEN' and p['isDraft'] is True
    if len(sys.argv) > 1:
        report = (Path(sys.argv[1]) / f'RESULT-{i}.md').read_text()
        assert f"/pull/{p['number']})" in report and p['headRefOid'] in report
        for token in anchors[i-1].split():
            assert token in report, (i, token)

expected = """1:2/2 7:0/4 12:0/80 9:68/79 13:189/255 13:212/1080 16:15/15
14:296/296 8:296/296 2:0/5 10:16/16 4:0/12 5:0/83 3:0/180 8:1/1
8:5/296 5:0/83 8:0/296 1:1/1 6:8/29 17:52/63 11:7/7 15:8/8
15:0/1 16:null/2 15:0/1 16:null/5 17:0/4 9:0/6 11:26/26 9:0/79 9:0/79""".split()
assert data['integrated'] == [32,32] and len(data['steps']) == len(expected) == 32
assert {s['item'] for s in data['steps']} == set(range(1,18))
for n, s in enumerate(data['steps'], 1):
    count = f"{json.dumps(s['current'])}/{s['total']}"
    assert s['order'] == n and expected[n-1] == f"{s['item']}:{count}"
    assert s['lane'] in {'Muse','owner','administrator','dot'}
    line, = [r for r in readme.splitlines() if r.startswith(f'|{n}|')]
    assert f"|{s['lane']}|{count} {s['metric']}|" in line
    assert all(s[k] and s[k] in line for k in ('blocker','next','gate'))
    assert f"/pull/{numbers[s['item']-1]})" in line
assert [d['id'] for d in data['decisions']] == list(range(1,14))
assert all(d['decision'] is None and d['recommendation'] in readme for d in data['decisions'])
assert 5 + 16 == 21 and 12 + 83 + 180 == 275 and 21 + 275 == 296
assert 189 + 3*5 + 1 + 2 + 5 == 212 and 212 + 10 == 222
print('PASS 17 draft pins, 32 ordered steps, 13 decisions', 'and 17 reports' if len(sys.argv)>1 else '')
