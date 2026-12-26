import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

m = json.loads(Path(__file__).with_name("manifest.json").read_text())
s = m["surfaces"]
assert set(s) == set("authority build jobs artifacts catalog legacy fixed candidates".split())
assert m["checked"] == m["total"] == len(s) == 8
assert m["decision"] == "HOLD" and m["signing"] == m["publication"] == 0
assert len(m["proposed_sequence"]) == 7 and all(owner and gate for owner, gate in m["proposed_sequence"])
assert set(m["hold_build_prs"]) == {1053,1052,1051,1040} and m["blockers"] and m["rollback"]
j, a = s["jobs"], s["artifacts"]
assert j["success"] + j["failure"] + len(j["skips"]) == j["total"] == 512
assert j["skipped"] == len(j["skips"]) == 2 and j["failure"] == 1
assert a["central-signed"] == a["central-unsigned"] == a["expected_legacy"] - len(a["missing_signed"]) == 254
assert 2*a["central-signed"] + a["central-signed-main-intent-nonpublishing"] == a["total"] == 509
assert a["central-claims"] == 0 and len(s["legacy"]["assets"]) == len(s["fixed"]["missing"]) == 2
assert s["fixed"]["http"] == 404 and s["fixed"]["available"] == 0
assert s["build"]["runs_newest_first"][0] == [51933854311,"schedule","failure"]
assert s["catalog"]["completed_newest_first"][0][2] == "gate only"
assert s["candidates"]["catalog_releases"] == 0
p = s["authority"]
def date(value):
    return datetime.fromisoformat(value.replace("Z","+00:00"))
def live(t):
    return p["epoch"] not in p["revoked"] and date(p["start"]) <= t < date(p["end"])
start, end = date(p["start"]), date(p["end"])
tick = timedelta(seconds=1)
assert p["epoch"] == 3 and p["next"] == 4 and not p["publication"]
assert end == date(p["renew_before"]) == date("2027-01-06T00:00:00+09:00")
assert not live(start-tick) and live(start) and live(date(m["as_of"]))
assert live(end-tick) and not live(end) and not live(end+tick)
print("PASS 8/8 surfaces, counts and Epoch 3 boundaries, signing 0 publication 0")
