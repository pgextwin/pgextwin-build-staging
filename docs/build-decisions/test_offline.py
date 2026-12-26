import json
from pathlib import Path

packet = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
rows = packet["candidates"]
assert len(rows) == packet["ready"] == 4
assert {r["pr"] for r in rows} == {1053, 1052, 1051, 1040}
assert len({r["name"] for r in rows}) == 4
assert packet["decisions"] == packet["merges"] == 0
for row in rows:
    assert row["state"] == "OPEN" and row["decision"] is None
    assert all(row[k] for k in ("decisionOwner", "proven", "blockers", "licenseDiff",
                                "files", "checks", "headRefOid", "summary", "run"))
    assert [o["number"] for o in row["options"]] == [1, 2]
    assert row["recommended"] in (1, 2)
    for option in row["options"]:
        assert all(option[k].strip() for k in ("choice", "nextAction", "nextOwner", "effect"))
print("PASS 4 unique decision packets, 0 decisions, 0 merges")
