"""Check locally generated catalog rows against public #1198."""
import hashlib
import json
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

manifest = Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(manifest).hexdigest() == "bc271e992f0678a29dba2f8e6aa4b2b06a53585346dddea10cb6361d685d6980"
seeds = [e["seed"] for e in json.loads(manifest)["entries"] if e["status"] == "displayed"]
assert len(seeds) == 8
for lang in ("en", "ja"):
    page = (Path(sys.argv[2]) / lang / "index.html").read_text(encoding="utf-8")
    tier = page.split('data-not-included-tier="cli-unsupported"')[1].split("</details>")[0]
    rows = ET.fromstring("<tbody>" + tier.split("<tbody>")[1].split("</tbody>")[0] + "</tbody>")
    assert len(rows) == len(seeds)
    for row, seed in zip(rows, seeds):
        key = seed["id"]
        assert row.get("data-not-included-id") == key, key
        assert row.findtext("th") == seed["displayName"][lang], key
        link, reason = row.findall("td")
        assert link.find("a").get("href") == link.findtext("a") == seed["officialUrl"], key
        assert reason.text == seed["reason"][lang], key
        date = reason.find(".//time")
        assert date.text == date.get("datetime") == seed["lastReviewedOn"], key
    print(lang, "8/8")
