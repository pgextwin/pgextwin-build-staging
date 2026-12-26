"""Check the recorded snapshot without network access."""
import json
from collections import Counter
from pathlib import Path

if not __debug__:
    raise SystemExit("Enable assertions")
data = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf8"))
rows = data["rows"]
central, excluded = ([r for r in rows if r["kind"] == k] for k in ("central", "excluded"))
assert len(rows) == len({r["id"] for r in rows}) == 92
assert (len(central), len(excluded)) == (63, 29)
assert Counter(r["referenceClass"] for r in central) == dict(C=33,N=15,D=6,R=8,P=1)
assert sum(len(r["seedPG"]) for r in central) == 296
assert sum(bool(r["limitReview"]) for r in central) == 7
assert [r["id"] for r in excluded if r["livePG"]] == ["sslutils"]
assert sum(len(r["livePG"] or []) for r in central) == 250
assert sum(len(r["livePG"] or []) for r in rows) == 255
assert [sum(bool(r["cliLandscape"]) for r in group) for group in (central, excluded)] == [53,12]
for r in rows:
    assert r["nextAction"] and r["proposedOwner"] == "Muse"
    assert all(r[k] is None for k in ("liveClass","liveStructuredLimits","liveReviewDate","separatePageLink"))
    if r in central:
        assert r["liveLicense"] == r["referenceLicense"]
        assert r["livePG"] in (None, r["seedPG"])
    else:
        assert r["exclusion"]["id"] == r["id"] and r["seedPG"] is None
for lang in ("en", "ja"):
    shown = set()
    for r in rows:
        s = r["surfaces"][lang]
        assert s["seedIndex"] and s["seedReadme"] and s["readmeDetail"] is None
        assert s["search"] == bool(s["detail"]) == bool(r["livePG"]) == bool(r["liveLicense"])
        if s["detail"]:
            assert s["detail"].endswith(f"/{lang}/extensions/{r['id']}/")
            assert data["hashes"][f"web17/{lang}-{r['id']}"] and s["licenseInText"]
        assert s["inlineExcluded"] == s["readmeExcluded"]
        if s["inlineExcluded"]:
            assert r in excluded
            shown.add(r["id"])
    assert shown == set("pgroonga pg_lockout pg_prohibit_commands pgagent edb_language_pack asp_bluefin postgresql_minor_updates edb_commercial_tools".split())
    assert sum(r["surfaces"][lang]["search"] for r in central) == 52
    print(lang, "seed index/README 92 each, live central detail/search/PG/license 52, inline/README exclusions 8")
print("PASS 63 + 29 unique, PG 250/296, live class/structured limits 0, separate links 0")
