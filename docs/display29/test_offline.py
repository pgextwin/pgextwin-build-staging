"""Check captured observations offline. Optionally inspect a generated #1186 tree."""
import hashlib
import html
import json
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

if not __debug__:
    raise SystemExit("Assertions required")
m = json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf8"))
entries = m["entries"]
rows = [e["seed"] for e in entries]
ids = [x["id"] for x in rows]
live = ("pgroonga pg_lockout pg_prohibit_commands pgagent edb_language_pack "
        "asp_bluefin postgresql_minor_updates edb_commercial_tools").split()
assert len(ids) == len(set(ids)) == 29 and ids[:8] == live
assert len(set(m["watch"])) == 5 and set(ids).isdisjoint(m["watch"])
raw = (json.dumps({"items": rows}, ensure_ascii=False, indent=2) + "\n").encode()
assert hashlib.sha256(raw).hexdigest() == m["seedSHA256"] == (
    "9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c")
assert m["counts"] == dict(displayed=8, pending=21, complete=29, incomplete=0)
paths = {"README.md", "README_ja.md", "site/en/index.html", "site/ja/index.html"}
assert set(m["surfaces"]) == paths
for e, x in zip(entries, rows):
    shown = x["id"] in live
    assert e["status"] == ("displayed" if shown else "pending")
    assert e["owner"] and x["id"] in e["cutoverStep"]
    assert e["missingFields"] == [] and e["legacyLastReviewedOn"] is None
    assert date.fromisoformat(x["lastReviewedOn"]) <= date.fromisoformat(m["checkedUTC"])
    url = urlsplit(x["officialUrl"])
    assert url.scheme == "https" and url.hostname
    assert all(x[k][l].strip() for k in ("reason", "displayName") for l in ("ja", "en"))
    assert set(e["surfaces"]) == paths
for path, source in m["surfaces"].items():
    assert source["currentIds"] == live
    states = [e["surfaces"][path] for e in entries]
    assert [i for i, s in zip(ids, states) if s["current"]] == live
    assert sum(s["previewReady"] for s in states) == source["previewCount"] == 29
    page = path.endswith(".html")
    assert all(s["remaining"] == ["show date"] + (["link URL"] if page else [])
               for s in states)
    if len(sys.argv) > 1:
        root = Path(sys.argv[1])
        assert (root / m["seedPath"]).read_bytes() == raw
        data = (root / path).read_bytes()
        assert hashlib.sha256(data).hexdigest() == source["previewSHA256"]
        lines = (html.unescape(data.decode()) if page else data.decode()).splitlines()
        lang = "ja" if "ja" in path else "en"
        for x in rows:
            line = (f"- {x['displayName'][lang]} ({x['id']}) — "
                    f"{x['reason'][lang]} <{x['officialUrl']}>")
            assert lines.count(line) == 1
print("PASS 29 unique, 8 displayed + 21 pending, 29 complete, 4 surfaces at 8 current / 29 preview")
