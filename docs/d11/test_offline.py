"""Recount the two static reports without network access."""
import json
from pathlib import Path

if not __debug__:
    raise SystemExit("Assertions required")
root = Path(__file__).parent
data = json.loads((root / "manifest.json").read_text())
rows = data["rows"]
assert len(rows) == len({r["id"] for r in rows}) == 92
central = [r for r in rows if r["kind"] == "central"]
excluded = [r for r in rows if r["kind"] == "excluded"]
assert (len(central), len(excluded)) == (63, 29)
assert all(r["separatePageLink"] is None for r in rows)
assert all(r["livePG"] in (None, r["seedPG"]) for r in central)
assert sum(len(r["seedPG"]) for r in central) == 296
assert sum(len(r["livePG"] or []) for r in central) == 250
assert all(r["en"] == r["ja"] for r in rows)
listed = (root / "README.md").read_text().split("each language.\n\n    ")[-1].split("\n\n")[0].split()
for lang in ("en", "ja"):
    for key in ("inlineExcluded", "readmeExcluded"):
        missing = [r["id"] for r in excluded if not r[lang][key]]
        assert missing == listed and len(missing) == 21
    assert all(r[lang]["search"] == bool(r["livePG"]) for r in rows)
    assert sum(r[lang]["search"] for r in central) == 52
    assert [(r["id"], len(r["livePG"])) for r in excluded
            if r[lang]["search"]] == [("sslutils", 5)]
    print(lang, "HTML and README 8/29 each, search 52/63, pairs 250/296")
assert (data["reports"], data["checked"], data["ready"]) == (2, 6, 0)
assert data["status"] == "HOLD"
assert data["ownerSwitchDecision"] is data["windowsResults"] is None
print("PASS D11")
