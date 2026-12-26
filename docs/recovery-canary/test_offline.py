import json
from collections import Counter
from pathlib import Path

m = json.loads(Path(__file__).with_name('manifest.json').read_text())
rows = m['slots']
slots = {r['slot'] for r in rows}
assert len(rows) == len(slots) == len({r['key'] for r in rows}) == 296
assert len({s.split('|')[0] for s in slots}) == 63
lanes = Counter(r['pg'] for r in rows)
assert lanes == {'15.20':59,'16.16':61,'17.12':61,'18.7':62,'19.0':53}
for r in rows:
    name, major = r['slot'].split('|')
    assert r['pg'].split('.')[0] == major
    expected = {'pg_cron':['pgfr_analyze','pgfr_record','timeseries'],
                'pg_partman':['timeseries'],'pgfr_record':['pgfr_analyze']}
    consumers = expected.get(name, []) if major != '19' else []
    assert sorted(r['consumers']) == [x+'|'+major for x in consumers]
    assert set(r['consumers']) <= slots
    assert r['steps'] == 3 + bool(consumers)
    assert r['checks'] in (4,5) and r['triggers'] in (3,4,5)
assert sum(bool(r['consumers']) for r in rows) == 12
assert m['baseline'] == dict(total=250,preserved=184,remaining=66)
groups = [m['critical'],m['conditionalIds'],m['later']['1214'],m['later']['1218']]
assert list(map(len,groups)) == [28,184,5,5]
assert len(set().union(*groups)) == 222
assert len(set().union(*groups[1:])) == 194
assert m['windows'] == dict(authenticated=[51698860113,'skipped'],
    external=[51698822308,'skipped'],published=[50621375548,'success'],
    edb=[45346180103,'success'])
assert len(set(m['rollback'])) == 6 and len(lanes)+len(m['windows']) == 9
assert m['counts'] == dict(rollback=[6,6],windows=[9,9],total=[15,15])
assert m['execution'] == 0
print('PASS 15/15 surfaces, 296 slots, 12 providers, 184/250 baseline, execution 0')
