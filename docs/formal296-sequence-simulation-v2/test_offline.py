"""Replay the direct gates in frozen order with only the bundled snapshot."""
from collections import Counter
import json
from pathlib import Path

m = json.loads(Path(__file__).with_name("manifest.json").read_text())
rows = m["slots"]
slots = {r["slot"] for r in rows}
assert len(rows) == len(slots) == len({r["key"] for r in rows}) == m["coverage"] == 296
e = m["evidence"]
assert Counter(e["priority"].values()) == {"absent": 1, "mismatched": 11}
assert Counter(map(tuple, e["notice"].values())) == {
    ("DIAGNOSTIC_ONLY", True, False): 6, ("NO_FROZEN_RECEIPT", False, False): 77}
assert all(pair == [False, False] for pair in e["ordinary"].values())
groups = {g: set(e[g]) for g in ("priority", "notice", "ordinary")}
blocked = set.union(*groups.values())
for name in ("plpgsql_check", "q3c"):
    groups[name] = {f"{name}|{pg}" for pg in range(15, 20)}
groups["remaining"] = slots - set.union(*groups.values())
assert list(map(len, groups.values())) == [12, 83, 180, 5, 5, 11]
assert sum(map(len, groups.values())) == len(set.union(*groups.values())) == 296
assert len(e["production"]) == m["componentReady"] == 5
assert set(e["production"]) == groups["plpgsql_check"]
assert m["judgments"] == m["cliExecuted"] == m["formalBound"] == 0
seen = set()
edges = Counter()
for row in rows:
    k = row["slot"]
    assert k in groups[row["group"]]
    assert row["prior"] == (row["group"] if k in blocked else "simulation-pass")
    assert row["simulation"] == ("blocked" if k in blocked else "pass")
    assert len(set(row["requirements"])) == len(row["requirements"])
    for dep in row["requirements"]:
        if dep.startswith("notice:"):
            assert dep == "notice:" + k and k in groups["notice"]
            edges["notice"] += 1
        elif dep.startswith("sdk:"):
            assert dep == "sdk:" + k.split("|")[1]
            edges["sdk"] += 1
        else:
            assert dep in seen
            edges["provider"] += 1
    seen.add(k)
assert edges == {"notice": 83, "sdk": 8, "provider": 20}
assert len(blocked) == m["blocked"] == 275 and len(slots - blocked) == m["passed"] == 21
print("PASS 296 unique, overlap 0, 111 ordered edges, simulation 21 pass / 275 blocked")
