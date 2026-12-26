import hashlib
import json
from collections import Counter
from pathlib import Path

m = json.loads(Path(__file__).with_name("manifest.json").read_text())
rows = m["slots"]
assert len(rows) == len({r["slot"] for r in rows}) == 83
pins = [[r["slot"], r["zipSha256"], r["diagnosticRun"]] for r in rows]
data = json.dumps(pins, separators=(",", ":")) + "\n"
assert hashlib.sha256(data.encode()).hexdigest() == "dd727f232e51201e8e4e9d1a418754bdb2798686f71b3f7861a5fb9ce70d7e7e"
assert set(map(int, m["prHeads"])) == set(range(1100, 1195))
verdicts = Counter(r["verdict"] for r in rows)
assert sum(verdicts.values()) == 83
assert verdicts == {"DIAGNOSTIC_ONLY": 6, "NO_FROZEN_RECEIPT": 77}
assert set(verdicts) == set(m["nextSupply"])
assert m["counts"] == dict(verdicts, searched=83, individual=6, formal=0, real=0)
assert m["status"] == "FINAL_PRODUCER_HOLD"
overlaps = 0
for r in rows:
    assert r["individualJudgment"] is (r["verdict"] == "DIAGNOSTIC_ONLY")
    assert r["individualJudgment"] is bool(r["diagnosticRun"])
    assert r["formalClosed"] is False and r["zipHits"] == []
    assert r["producer"] == dict.fromkeys("run attempt workflow commit artifact".split())
    if r["oldReleaseAt1193"]:
        overlaps += 1
        assert r["oldReleaseAt1193"]["zipSha256"] != r["zipSha256"]
assert overlaps == 53
print("PASS 83 unique, 6 diagnostic, 77 missing/mismatched, 6 individual, 0 formal")
