import json
from pathlib import Path

folder = Path(__file__).parent
data = json.loads((folder / "manifest.json").read_text())
readme = (folder / "README.md").read_text()
rows = [[s.strip() for s in line.strip("|").split("|")]
        for line in readme.splitlines() if line.startswith("| ")][1:]
assert data["ready"] == data["total"] == len(rows) == len(data["queue"]) == 4
assert "Queue ready 4/4" in readme
for i, (entry, row, decision, count) in enumerate(
        zip(data["queue"], rows, ["D5", "D11", "D1", "D3"], [1, 2, 1, 1]), 1):
    assert entry["order"] == i and entry["decision"] == decision
    assert row == [f"{i} · {decision}", entry["output"], entry["requires"], entry["target"]]
    assert entry["output"] and "#" in entry["requires"]
    assert entry["target"].endswith(f"0/{count} → {count}/{count}")
assert data["reserve_percent"] == 20 and "before and after each item" in readme
assert data["other_lanes"] == {"dot": "old-ZIP recovery", "Gemini": "Windows safety packs"}
for lane, work in data["other_lanes"].items():
    assert f"{lane} owns {work}" in readme
print("PASS queue ready 4/4")
