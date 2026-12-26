import json
from pathlib import Path

d = json.loads(Path(__file__).with_name("manifest.json").read_text())
cats = d["categories"]
expected = dict(zip=255, sbom=255, provenance_bundle=255, sbom_bundle=255,
                checksums=53, feed=2, cli=5)
assert {k: c["total"] for k, c in cats.items()} == expected
all_ids = []
credited = []
for k, c in cats.items():
    queued = [i for b in c["batches"] for i in b["ids"]]
    assert all(b["ids"] and not b["tag"].startswith("sslutils/") for b in c["batches"])
    pending = queued + c["sslutils"] + c["dotReserved"]
    assert len(c["sslutils"]) == {255: 5, 53: 1}.get(c["total"], 0)
    assert len(c["dotReserved"]) == (5 if k == "zip" else 0)
    assert len(pending) == c["remaining"]
    assert len(c["credited"]) == c["preserved"]
    assert c["preserved"] + c["remaining"] == c["total"]
    credited.extend(c["credited"])
    all_ids.extend(pending + c["credited"])
assert len(set(all_ids)) == len(all_ids) == sum(expected.values()) == 1080
assert sorted(credited) == sorted(i for ids in d["receipts"].values() for i in ids)
assert len(credited) == d["preserved"] == 1080 - d["remaining"]
critical = set(d["critical"])
assert len(critical) == 28 and critical <= set(credited)
z = set(cats["zip"]["credited"])
assert len(z & critical) == 5 and set(credited) == z | critical
assert d["conditional"] == dict(total=250, preserved=len(z-critical), remaining=255-len(z))
print("PASS 7/7 categories, 1080 unique IDs,", len(credited), "credited,", d["remaining"], "remaining")
