import json
import unittest
from collections import Counter
from pathlib import Path


class Sequence(unittest.TestCase):
    def test_inventory(self):
        raw = Path(__file__).with_name("sequence.json").read_text(encoding="utf8")
        self.assertNotIn("@", raw)
        data = json.loads(raw)
        rows = data["rows"]
        self.assertEqual(len(rows), 79)
        expected = {f"{kind.upper()}-{i:02}": kind
                    for kind, n in (("contribution", 25), ("permission", 54))
                    for i in range(1, n + 1)}
        self.assertEqual({r["id"]: r["type"] for r in rows}, expected)
        counts = Counter(r["status"] for r in rows)
        self.assertEqual(sum(counts.values()), 79)
        self.assertEqual(counts, dict(ready=24, defer=1, watch=6, hold=48))
        self.assertEqual((data["approved"], data["sent"], data["seoDone"]), (0, 0, 0))
        self.assertFalse(data["externalExecution"])
        order = [12, 22] + [i for i in range(1, 25) if i not in (4, 12, 22)] + [25]
        self.assertEqual([i for b in data["batches"] for i in b["ids"]],
                         [f"CONTRIBUTION-{i:02}" for i in order])
        self.assertEqual(len({r["publicDestination"] for r in rows if r["batch"]}), 24)
        for r in rows:
            self.assertTrue(r["reason"] and r["channel"])
            self.assertTrue(set(data["urls"]) | {"SEO_6_DONE", "OWNER_APPROVAL",
                            "PGPORT_RESOLVED", "DUPLICATE_CHECK"} <= set(r["dependencies"]))
            self.assertEqual("REPLY_REVIEW" in r["dependencies"], r["status"] == "watch")
            self.assertEqual(bool(r["batch"]), r["status"] == "ready")
            if r["batch"]:
                self.assertTrue(r["draftPR"] and r["publicDestination"].startswith("https://"))
                self.assertIn(r["id"], next(b["ids"] for b in data["batches"]
                                            if b["batch"] == r["batch"]))
            else:
                self.assertIsNone(r["publicDestination"])
        self.assertTrue(all(0 < len(b["ids"]) <= 3 for b in data["batches"]))
        perm = [r for r in rows if r["type"] == "permission"]
        self.assertEqual([int(r["id"][-2:]) for r in perm if r["status"] == "watch"],
                         [5, 20, 24, 34, 43, 45])
        self.assertEqual([r["receiptPR"] or 0 for r in perm], [
            1049,1051,0,1054,0,984,997,1019,1032,978,998,993,995,1015,992,1037,1017,1029,
            1007,0,1047,1023,970,0,974,1000,1010,1027,1035,1003,960,1012,1026,0,976,0,
            988,1057,990,1053,0,987,0,1004,0,981,963,1040,966,1042,1044,1046,968,0])
        refs = data["unverifiedPackReferencesOnly"]
        self.assertEqual([r["packLabel"] for r in refs], [r["id"] for r in perm])
        self.assertEqual(sum(bool(r["overlapsContribution"]) for r in refs), 22)
        self.assertEqual(len({n for r in refs for n in r["sourcePRs"]}), 55)


if __name__ == "__main__":
    unittest.main()
