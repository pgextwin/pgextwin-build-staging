"""Check the public snapshot only. No network or private inputs."""
import json
import unittest
from collections import Counter
from pathlib import Path

d = json.loads(Path(__file__).with_name("readiness.json").read_text())
packs = {p["pr"]: p for p in d["historicalPacks"]}
roster = Counter(range(1, 297))


class Snapshot(unittest.TestCase):
    def test_roster(self):
        groups = d["extensionOrdinals"]
        self.assertEqual(len(groups), 63)
        self.assertEqual(Counter(i for g in groups for i in g), roster)
        pg = d["majorByOrdinal"]
        self.assertEqual(Counter(pg), Counter(dict(zip("56789", [59, 61, 61, 62, 53]))))
        self.assertEqual([pg.count(m) for m in "56789"], d["pg15Through19"])
        for g in groups:
            self.assertTrue(g)
            self.assertEqual(len({pg[i-1] for i in g}), len(g))

    def test_packs(self):
        self.assertEqual(len(packs), 57)
        self.assertEqual(packs[686]["ordinals"], list(range(1, 46)))
        self.assertEqual(packs[697]["ordinals"], list(range(290, 295)))
        self.assertEqual(packs[723]["ordinals"], list(range(247, 252)))
        self.assertIn(packs[723]["ordinals"], d["extensionOrdinals"])
        base = Counter(i for n, p in packs.items() if n <= 799 for i in p["ordinals"])
        self.assertEqual(base, roster)
        for old, new in zip([732, 733, 734, 736, 737], [803, 804, 805, 806, 808]):
            self.assertEqual(packs[old]["ordinals"], packs[new]["ordinals"])
        self.assertEqual(len({p["head"] for n, p in packs.items() if n >= 732}), 20)
        for n, p in packs.items():
            if n in (686, 697):
                self.assertIsNone(p["head"])
            else:
                self.assertRegex(p["head"], r"^[a-f0-9]{40}$")
                self.assertNotEqual(p["head"], d["candidate"])

    def test_overlays(self):
        n, b = d["notice"], d["bridge"]
        ids = set(n["ordinals"])
        self.assertEqual(len(ids), n["templates"])
        self.assertEqual(len(ids), 83)
        self.assertTrue(ids <= roster.keys())
        self.assertEqual(len(ids.intersection(packs[686]["ordinals"])), 22)
        self.assertEqual(len(set(b["consumerOrdinals"])), 12)
        self.assertEqual(b["technicalEdges"], 28)
        self.assertFalse(ids.intersection(b["consumerOrdinals"] + packs[723]["ordinals"]))

    def test_snapshot(self):
        self.assertEqual(d["candidate"], "095ebfc6f48b97d6163b190e1e4e95f8feb2608f")
        self.assertEqual(d["recipeIndexSha256"], "a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63")
        p = d["plpgsql"]
        self.assertEqual(p["lockedProducers"], 5)
        self.assertIsNone(p["expectedCommit"])
        self.assertEqual(len({d["candidate"], p["readyHead"], p["producerHead"]}), 3)
        self.assertFalse(any([d["formalBindingCount"], d["formalPlpgsql"], d["ownerApproval"],
                              d["immediateFormalInputsVerified"], p["matchingFrozenRecipes"],
                              p["formalMetadataPass"], d["bridge"]["formalEdges"],
                              d["notice"]["spdx"], d["notice"]["closure"]]))


if __name__ == "__main__":
    unittest.main()
