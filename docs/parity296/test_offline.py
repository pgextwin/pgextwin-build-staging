import hashlib
import json
import unittest
from collections import Counter
from pathlib import Path


class Audit(unittest.TestCase):
    def test_roster(self):
        data = json.loads(Path(__file__).with_name("manifest.json").read_text())
        rows = data["extensions"]
        self.assertEqual(len(rows), 63)
        self.assertEqual(len({r["extension"] for r in rows}), 63)
        self.assertEqual(Counter(r["parity"] for r in rows),
                         dict(C=33, N=15, D=6, R=8, P=1))
        pairs = [(r, s) for r in rows for s in r["slots"]]
        self.assertEqual(len(pairs), 296)
        self.assertEqual(len({(r["extension"], s["pg"]) for r, s in pairs}), 296)
        counts = Counter(r["parity"] for r, s in pairs)
        self.assertEqual(counts, dict(C=157, N=73, D=28, R=33, P=5))
        self.assertEqual(counts, data["observedSlots"])
        self.assertEqual(data["reportedSlots"], dict(C=161, N=66, D=29, R=35, P=5))
        self.assertEqual(sum(data["reportedSlots"].values()), 296)
        mapping = sorted((r["extension"], r["parity"], s["pg"], s["version"],
                          s["notation"]) for r, s in pairs)
        self.assertEqual(hashlib.sha256(json.dumps(mapping).encode()).hexdigest(),
                         "127a71adb9f67a1179a8dca031b870b2b2a93b87165b82d2a80dc55d8d3af016")
        self.assertEqual(sum(s["noticeHold"] for r, s in pairs), 83)
        self.assertEqual(sum(bool(s["catalogExactVersion"]) for r, s in pairs), 250)
        self.assertEqual(sum(not s["packageLines"] for r, s in pairs), 15)
        self.assertIn("timescaledb-tsl-*", data["deny"])
        for r, s in pairs:
            self.assertTrue(s["licenseFiles"] and r["nextAction"] and r["proposedOwner"])
            self.assertEqual(r["licenseStatus"], "formal receipt missing")
            if s["noticeHold"]:
                self.assertTrue(s["catalogExactVersion"])
            if r["extension"] == "timescaledb":
                self.assertEqual(s["notation"], "Apache-2.0")


if __name__ == "__main__":
    unittest.main()
