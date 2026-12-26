"""Aggregate consistency only. Requires no private inputs."""
import json
from pathlib import Path
import unittest


class Summary(unittest.TestCase):
    data = json.loads(Path(__file__).with_name("summary.json").read_bytes())

    def test_scope(self):
        d = self.data
        self.assertEqual(d["candidate"], "095ebfc6f48b97d6163b190e1e4e95f8feb2608f")
        self.assertEqual(d["extensions"], 63)
        self.assertEqual([d["pg"][str(i)] for i in range(15, 20)], [59, 61, 61, 62, 53])
        self.assertEqual(d["classes"], dict(priority=45, ordinary=241, q3c=5, plpgsql_check=5))
        self.assertEqual(sum(d["pg"].values()), d["recipeRow"])
        self.assertEqual(sum(d["classes"].values()), 296)
        for key in ("jsonlSha256", "indexSha256", "planSha256", "rosterSha256"):
            self.assertRegex(d[key], r"^[a-f0-9]{64}$")

    def test_frames(self):
        d = self.data
        self.assertEqual(d["framesByClass"], dict(priority=33, ordinary=61, q3c=5, plpgsql_check=5))
        self.assertEqual(sum(d["framesByClass"].values()), d["checks"]["makeFrame"])
        self.assertEqual(d["checks"], dict(makeFrame=104, providerRequired=12, noRoute=180))
        self.assertEqual(sum(d["checks"].values()), 296)
        self.assertEqual(d["rosters"], 296 - d["checks"]["noRoute"])

    def test_holds(self):
        for key in ("missing", "duplicate", "extra", "formalBindingCount",
                    "formalPlpgsql", "approved", "dispatches", "envelopes"):
            self.assertEqual(self.data[key], 0)


if __name__ == "__main__":
    unittest.main()
