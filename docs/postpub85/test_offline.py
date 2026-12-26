"""Validate the staging snapshot without network or register access."""
import json
import unittest
from pathlib import Path

data = json.loads(Path(__file__).with_name("manifest.json").read_text())


class Snapshot(unittest.TestCase):
    def test_order(self):
        self.assertEqual(data["order"], ["publication", "seo6", "PGPORT", "upstream79"])
        self.assertEqual(data["completed"], [])
        bindings = data["bindings"]
        self.assertEqual(set(bindings), set(
            "BUILD_NAME BUILD_ID BUILD_URL CATALOG_NAME CATALOG_ID CATALOG_URL "
            "RELEASE_URL SITE VERSION EXE SHA256 LICENSE GA_ID".split()))
        self.assertTrue(all(v is None for v in bindings.values()))
        channels = data["channels"]
        self.assertEqual([c["id"] for c in channels],
                         "search bing winget scoop awesome analytics".split())
        package = "CATALOG_URL SITE VERSION EXE SHA256 LICENSE"
        needs = ["CATALOG_ID CATALOG_URL SITE", "SITE", package, package,
                 "CATALOG_URL", "SITE GA_ID"]
        for i, c in enumerate(channels, 1):
            self.assertEqual(c, dict(id=c["id"], order=i, owner="owner",
                                     requires=needs[i-1].split(), submitted=False, checked=True))

    def test_roster_and_batches(self):
        batches = [[12, 22], [1, 2, 3], [5, 6, 7], [8, 9, 10], [11, 13, 14],
                   [15, 16, 17], [18, 19, 20], [21, 23, 24], [25]]
        slots = {n: (label, j) for label, group in zip(
            "A1 B1 B2 B3 B4 B5 B6 B7 C1".split(), batches)
                 for j, n in enumerate(group, 1)}
        rows = data["upstream"]
        self.assertEqual(len(rows), 79)
        for i, row in enumerate(rows, 1):
            contribution = i <= 25
            n = i if contribution else i - 25
            kind = "CONTRIBUTION" if contribution else "PERMISSION"
            batch, position = slots.get(n, (None, None)) if contribution else (None, None)
            if contribution:
                status, evidence = ("ready", "draft") if batch else ("defer", "deferred")
            else:
                watch = n in {5, 20, 24, 34, 43, 45}
                status = "watch" if watch else "hold"
                evidence = "missing" if watch or n in {3, 36, 41, 54} else "receipt"
            self.assertEqual(row, dict(id=f"{kind}-{n:02}", batch=batch, position=position,
                                       status=status, evidence=evidence, approved=False,
                                       sent=False, checked=True))


if __name__ == "__main__":
    unittest.main()
