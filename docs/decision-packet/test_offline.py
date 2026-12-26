import json
from pathlib import Path

root = Path(__file__).parent
data = json.loads((root / 'manifest.json').read_text())
items = data.pop('items')
assert data == dict(source=1227, frozen='095ebfc6', baseline='1/1',
                    production='5/296', ready='13/13', taken='0/13')
assert [r['id'] for r in items] == [f'D{i}' for i in range(1, 14)]
intro = """# What still needs a decision?

Keep the current release in place. The owner already confirmed the frozen version 095ebfc6 on 2026-12-27 at 00:46 JST (1/1). No repeat approval is needed.

**13/13 ready, 0/13 decided.** Production stays 5/296 and formal binding stays 0/296. Choosing a recommendation alone earns no build, review or delivery credit. All counts are snapshots from [handoff #1227](https://github.com/pgextwin/pgextwin-build-staging/pull/1227), audited in #1228.

Proposed routing counts each item once by who handles the next question. The owner has 10 choices. D1–D4 are independent of this release. The administrator has one readiness check and Muse has two. Those checks grant no permission to change versions, repositories or public links. dot continues ZIP recovery and Gemini continues Windows safety work.

Record the item ID, option and exact scope separately when decided. Keep private details out of staging. No action is authorized here.

Run `python3 test_offline.py` beside the manifest to verify this packet.
"""
parts = [intro]
for role, numbers in [('Owner', [1,2,3,4,6,7,8,10,12,13]),
                      ('Administrator', [9]), ('Lane', [5,11])]:
    parts.append(f'## {role} · {len(numbers)}\n')
    for n in numbers:
        r = items[n-1]
        assert r['role'] == role and r['decision'] is None
        assert r['recommendation'] == 1
        a, b = r['options']
        assert a.strip() and b.strip() and a != b
        assert all(r[k].strip() for k in ('meaning','reason','effect','deferred','executor'))
        parts.append(f"""### D{n} · {r['meaning']}

1. {a}
2. {b}

**Recommend 1.** {r['reason']}

**Counts.** {r['effect']}

**If deferred.** {r['deferred']}

**Follow-up.** {r['executor']}
""")
expected = '\n'.join(parts)
assert (root / 'README.md').read_text() == expected
print('PASS 13/13 ready, 0/13 decided, 10 owner, 1 administrator, 2 lane, README matches')
