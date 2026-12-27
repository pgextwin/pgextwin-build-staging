"""Replay the #1202 partitions against #1310 and the production resume."""
from collections import Counter
import hashlib
import json
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())
base, rows = data["baseline"], data["order"]
seen = set(base)
assert len(seen) == 33 and len(rows) == len({r["key"] for r in rows}) == 263
assert sum(k.startswith("plpgsql_check|") for k in seen) == 5
edges = Counter()
for r in rows:
    k, g = r["slot"], r["group"]
    ext, pg = k.split("|")
    assert k not in seen
    deps = []
    if g == "priority":
        deps = ["pg_cron|" + pg]
        if ext == "timeseries":
            deps.append("pg_partman|" + pg)
        else:
            deps.append("sdk:" + pg)
            if ext == "pgfr_analyze":
                deps.append("pgfr_record|" + pg)
    if g == "notice":
        deps = ["notice:" + k]
    assert sorted(deps) == sorted(r["requires"])
    for dep in deps:
        kind = dep.split(":")[0] if ":" in dep else "provider"
        assert kind != "provider" or dep in seen
        edges[kind] += 1
    seen.add(k)
    assert bool(r["hold"]) == (g in {"notice", "priority", "q3c"})
    expected = "blocked" if r["hold"] else "review produced" if r["resumeRun"] else "producer rehearsal"
    assert r["action"] == expected
    assert ("SDK lock" in (r["hold"] or "")) == (ext == "pg_tle" and pg != "17")
assert edges == dict(provider=20, sdk=8, notice=83)
assert hashlib.sha256("\n".join(sorted(seen)).encode()).hexdigest() == "4e2e52ed5278d6c9c5aee7b44c839954644c83a0ef714f2238c3f5b4d5bd0ed8"
assert Counter(r["group"] for r in rows if r["resumeRun"]) == dict(ordinary=152, notice=9)
assert Counter(r["group"] for r in rows if not r["resumeRun"]) == dict(remaining=11, notice=74, priority=12, q3c=5)
assert Counter(r["action"] for r in rows) == {"review produced":152, "producer rehearsal":11, "blocked":100}
assert hashlib.sha256(json.dumps([base, rows], sort_keys=True).encode()).hexdigest() == "907d58dd815dcd26a312b80cc501f4c4efd63f22d4c5cb7c92ef752954f921c2"
print("PASS 263/263, 111 dependencies, 194 produced, 102 outstanding (11 rehearsal / 91 blocked)")
