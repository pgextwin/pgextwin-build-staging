"""Recheck the public clean roster and staging partitions without network access."""
import hashlib
import json
from collections import Counter
from pathlib import Path

data = json.loads(Path(__file__).with_name('manifest.json').read_text())
rows = data['rows']
index = {r['slot']: r for r in rows}
assert len(rows) == len(index) == 296
assert len({k.split('|')[0] for k in index}) == 63
assert hashlib.sha256('\n'.join(sorted(index)).encode()).hexdigest() == '4e2e52ed5278d6c9c5aee7b44c839954644c83a0ef714f2238c3f5b4d5bd0ed8'
assert [r['stage'] for r in rows] == sorted(r['stage'] for r in rows)
assert Counter(r['group'] for r in rows if r['baselineRun']) == dict(ordinary=28, plpgsql_check=5)
pending = [r for r in rows if not r['baselineRun']]
assert len(pending) == 263
assert Counter(r['group'] for r in pending) == dict(
    ordinary=152, notice=83, remaining=11, priority=12, q3c=5)
assert Counter(r['producer1194'] for r in rows if r['producer1194']) == dict(mismatched=11, absent=1)
assert index['pgfr_record|16']['producer1194'] == 'absent'
assert Counter(r['supply1296'] for r in rows if r['supply1296']) == {
    'winflex': 8, 'curl': 5, 'pg-core:15.20': 1, 'pg-core:16.16': 1}
comparison = [r for r in rows if r['comparison809']]
assert Counter(r['group'] for r in comparison) == dict(notice=18, remaining=11)
assert Counter(r['slot'].split('|')[0] for r in comparison) == dict(
    rum=5, pg_partman=5, pg_bigm=1, pg_tle=5, pg_hint_plan=3, http=5, roaringbitmap=5)
providers = {'pgfr_record': ['pg_cron','sdk'], 'pgfr_analyze': ['pg_cron','pgfr_record','sdk'],
             'timeseries': ['pg_cron','pg_partman']}
edges = 0
for k, r in index.items():
    name, pg = k.split('|')
    deps = []
    assert bool(r['baselineRun']) == (r['stage'] == 0)
    assert (name in providers) == (r['group'] == 'priority') == bool(r['producer1194'])
    if name in providers:
        for p in providers[name]:
            dep = 'sdk:' + pg if p == 'sdk' else p + '|' + pg
            if p != 'sdk':
                assert index[dep]['stage'] < r['stage']
            deps.append(dep)
            edges += 1
    elif r['group'] == 'notice':
        deps.append('notice:' + k)
    assert sorted(deps) == sorted(r['requires'])
assert edges == 28
print('PASS 63/296, 33 produced + 263 pending, 28 ordered bridge edges, 29 comparison slots')
