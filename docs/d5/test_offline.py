import json
from pathlib import Path

m = json.loads(Path(__file__).with_name("manifest.json").read_text())
assert m["status"] == "HOLD" and m["decision"] is None
assert m["ready"] == [0, 12] and m["report"] == [1, 1]
assert m["majors"] == [4, 4] and m["requirements"] == [20, 20]
rows = {r["row"]: r for r in m["rows"]}
assert len(rows) == len(m["rows"]) == 12
fixed = set()
matches = []
for offset, pg in enumerate(("16.16", "15.20", "17.12", "18.7")):
    suffix = "|" + pg.split(".")[0]
    cron = []
    for start, name, other in [(20, "pgfr_record", None),
                               (38, "pgfr_analyze", "pgfr_record"),
                               (42, "timeseries", "pg_partman")]:
        r = rows[start + offset]
        assert r["postgres"] == pg and r["consumer"] == name + suffix
        edges = r["providers"]
        expected = ["pg_cron"] + ([other] if other else [])
        assert [e["provider"] for e in edges] == [x + suffix for x in expected]
        cron.append(edges[0])
        for e in edges:
            if other:
                assert e["pin"] == e["observed"]
                fixed.add(tuple(e["pin"]))
            else:
                assert e["pin"] is None
            if r["row"] == 20:
                assert e["commit"] == m["frozen"] and e["recipe"] == e["observedRecipe"]
                matches.append(e["observed"])
            else:
                assert e["commit"] != m["frozen"] and e["recipe"] != e["observedRecipe"]
    assert cron[1] == cron[2]
    assert len({(e["version"], e["recipe"]) for e in cron}) == 1
assert len(fixed) == 12 and matches == [[51957702269, 17916195161]]
assert tuple(matches[0]) not in fixed
print("PASS D5 4/4 majors, 20/20 requirements, 0/12 ready")
