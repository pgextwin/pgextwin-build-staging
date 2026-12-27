"""Offline snapshot regression. Optional argument is a clean build checkout."""
import csv
import json
import sys
from pathlib import Path

rows = list(csv.DictReader(Path(__file__).with_name('manifest.csv').open()))
deps = {'pgfr_record': ['pg_cron','sdk'], 'timeseries': ['pg_cron','pg_partman'],
        'pgfr_analyze': ['pg_cron','pgfr_record','sdk']}
expected = [(c,str(m),p) for c in deps for m in range(15,19) for p in deps[c]]
assert [(r['extension'],r['pg_majors'],r['dependency']) for r in rows] == expected
seen = set()
for r in rows:
    c,m,p = r['extension'],r['pg_majors'],r['dependency']
    assert r['dependency_major'] == m
    if p in deps:
        assert (p,m) in seen
    seen.add((c,m))
    assert r['producer1194'] == ('absent' if (c,m)==('pgfr_record','16') else 'mismatched')
    assert r['gap'] == ('no SDK host receipt evidenced' if p=='sdk' else 'no clean package observed')
    assert r['consumer'] == 'DEPENDENCY_RUNTIME_HOLD' and r['dispatch_ready']=='false'
    if len(sys.argv)>1:
        root = Path(sys.argv[1])/'extensions'
        for name in {p,c}-{'sdk'}:
            recipe = json.loads((root/name/'extension.json').read_text())
            assert recipe['name']==name and int(m) in recipe['postgresql']['majors']
        assert "throw 'DEPENDENCY_RUNTIME_HOLD:" in (root/c/'tests/smoke-test.ps1').read_text()
print('PASS 28 ordered edges, 0 dispatch-ready')
