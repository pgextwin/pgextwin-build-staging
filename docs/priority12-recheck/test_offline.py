import json
from collections import Counter
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())
rows = data["slots"]
groups = {"pgfr_record": ["pg_cron"], "pgfr_analyze": ["pg_cron", "pgfr_record"],
          "timeseries": ["pg_cron", "pg_partman"]}
assert len(rows) == 12
assert {r["slot"] for r in rows} == {f"{g}|{m}" for g in groups for m in range(15, 19)}
assert Counter(r["verdict"] for r in rows) == Counter(data["counts"])
assert sum(data["counts"].values()) == 12
assert data["counts"] == dict(real=0, mismatched=11, absent=1)
assert len({r["run"] for r in data["frozenReadbacks"]}) == 18
for row in rows:
    group, major = row["slot"].split("|")
    assert row["owner"] and row["nextSupply"] and row["reason"]
    assert [p["provider"] for p in row["providers"]] == [f"{g}|{major}" for g in groups[group]]
    for provider in row["providers"]:
        f, q = provider["found"], provider["required"]
        assert f["attempt"] == q["attempt"] == 1 and f["workflow"] == q["workflow"]
        assert len(bytes.fromhex(f["outerZipSha256"])) == 32
        assert f["originalApproval"] is None and f["originalFrame"] is None
        if group != "pgfr_record":
            assert q["fixedRunArtifact"] == [f["run"], f["artifact"]]
        match = row["slot"] == "pgfr_record|16"
        assert (row["verdict"] == "absent") == match
        assert (f["commit"] == data["frozen"]) == match
        assert (f["effectiveRecipeSha256"] == q["effectiveRecipeSha256"]) == match
print("PASS 12 unique slots, 4+4+4, real 0, mismatched 11, absent 1")
