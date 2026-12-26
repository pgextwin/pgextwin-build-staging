"""Verify the audit snapshot without network access."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / "manifest.json").read_text())
rows = data["packs"]
numbers = [1186,1188,1191,1194,1195,1198,1200,1202,1205,1207,1209,1211,1213,1216,1219,1221,1224,1227]
totals = [2,5,180,12,83,29,4,296,85,16,33,62,7,296,8,15,92,32]
assert data["frozen"] == "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"
assert data["coverage"] == [len(rows),18] == [18,18]
assert [r["number"] for r in rows] == numbers
pins = "".join(r["headRefOid"] for r in rows)
assert sha256(pins.encode()).hexdigest() == "10de109340244587ffa6eed5200f062bdcdf153d5c468b9d3b25b26ed33c58d7"
counts = Counter(r["verdict"] for r in rows)
assert counts["sustained"] == data["sustained"] == 18
assert counts["corrected"] == data["corrected"] == 0
assert data["sustained"] + data["corrected"] == len(rows)
readme = (root / "README.md").read_text()
for i, (r, n) in enumerate(zip(rows, totals, strict=True), 1):
    assert r["item"] == i and r["state"] == "OPEN" and r["isDraft"] is True
    assert r["baseRefName"] == "main" and r["overlap"]
    assert r["claimed"] == [sum(r["parts"]), n] == [n,n]
    assert r["correctedNumerator"] is None
    assert f"|#{r['number']}|{r['unit']} {n}/{n}|{r['overlap']}|" in readme
assert sum(totals[i-1] for i in (2,3,4,5,10)) == totals[7] == 296
print("PASS 18/18 packs, 18 sustained, 0 corrected")
