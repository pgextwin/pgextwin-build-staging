"""Fixture only. Rehearse ledger recovery without generating live inputs."""
import graphlib
import json
from collections import Counter
from simulate import HERE, run, verify_order

data = run()
assert json.dumps(data, ensure_ascii=False, indent=2) + '\n' == (HERE/'result.json').read_text()
slots = data['slots']
assert data['counts'] == dict(priority=12, ordinary=180, notice=83, **{'simulation-pass': 21})
assert data['blocked'] == 275 and data['verifiedEdges'] == 111
assert sum(r['diagnosticOnly'] for r in slots) == 18
assert Counter(r['noticeHold'] for r in slots if r['noticeHold']) == dict(
    DIAGNOSTIC_ONLY=6, NO_FROZEN_RECEIPT=77)
assert all(not (r['approval'] or r['envelope'] or r['genuineFormalEvidence']) for r in slots)
assert len({r['key'] for r in slots}) == len(slots) == 296

for reason in data['inclusive']:
    stop = next(i for i, r in enumerate(slots) if r['first'] == reason)
    ledger = {r['key']: r for r in slots[:stop]}
    resumed = []
    for r in slots + slots:
        if r['key'] not in ledger:
            ledger[r['key']] = r
            resumed.append(r)
    assert resumed == slots[stop:] and list(ledger.values()) == slots

for edges, error in [([('x', 'b')], AssertionError), ([('b', 'a')], AssertionError),
                     ([('a', 'b'), ('b', 'a')], graphlib.CycleError)]:
    try:
        verify_order(['a', 'b'], set(), edges)
    except error:
        continue
    raise AssertionError(edges)
print('PASS 296 slots, 111 edges, 3 resumptions, 3 graph negatives')
