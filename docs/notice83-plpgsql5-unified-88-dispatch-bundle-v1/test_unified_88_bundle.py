#!/usr/bin/env python3
"""Offline integrity check for NOTICE 83 + plpgsql_check 5 unified 88-slot dispatch bundle."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
EXPECTED_HEAD = "3525b403ee04f0a4150b42670fbd0a0f23b75715"
EXPECTED_PLPGSQL = [f"plpgsql_check|{n}" for n in (15, 16, 17, 18, 19)]


class TestUnified88DispatchBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(l)
            for l in (BASE / "slots-88.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        cls.summary = json.loads((BASE / "bundle-summary.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_88_unique_slots_83_notice_plus_5_plpgsql(self):
        self.assertEqual(len(self.rows), 88)
        slots = [r["slot"] for r in self.rows]
        self.assertEqual(len(set(slots)), 88)
        notice = [r for r in self.rows if r["cohort"] == "NOTICE_83"]
        plpgsql = [r for r in self.rows if r["cohort"] == "PLPGSQL_CHECK_5"]
        self.assertEqual(len(notice), 83)
        self.assertEqual(len(plpgsql), 5)
        self.assertEqual([r["slot"] for r in plpgsql], EXPECTED_PLPGSQL)
        self.assertTrue(all(r["verdict"] == "READY" for r in self.rows))
        self.assertEqual([r["unifiedOrder"] for r in self.rows], list(range(1, 89)))

    def test_02_source_pr_coverage_and_counts_match(self):
        self.assertEqual(self.summary["counts"]["totalSlots"], 88)
        self.assertEqual(self.summary["counts"]["noticeReady"], 83)
        self.assertEqual(self.summary["counts"]["plpgsqlCheckReady"], 5)
        self.assertEqual(self.summary["counts"]["overlapSlots"], 0)
        self.assertEqual(self.summary["counts"]["missingSlots"], 0)
        roster_sum = sum(x["slotCount"] for x in self.summary["sourcePrRoster"]["noticeReadyPrs"])
        self.assertEqual(roster_sum, 83)
        self.assertEqual(self.summary["sourcePrRoster"]["plpgsqlCheckReadyPr"]["slotCount"], 5)

    def test_03_live_head_pins_and_zero_fabrication(self):
        self.assertEqual(self.summary["targetCandidateHead"], EXPECTED_HEAD)
        for r in self.rows:
            dt = r["dispatchTarget"]
            self.assertEqual(dt["expected_commit"], EXPECTED_HEAD)
            self.assertEqual(dt["mode"], "build_compare")
            self.assertIs(dt["allow_pinned_get"], True)
            self.assertEqual(len(r["liveRecipePins"]["effectiveRecipeSha256"]), 64)
            op = r["operatorSuppliedAtDispatch"]
            self.assertIs(op["fabricated"], False)
            self.assertIsNone(op["sdk_preflight"])
            self.assertIsNone(op["private_input_envelope"])
            if r["cohort"] == "NOTICE_83":
                ev = r["verifiedNativePairEvidence"]
                self.assertEqual(len(ev["innerZipSha256"]), 64)
                self.assertEqual(len(ev["sha256SidecarSha256"]), 64)
                self.assertEqual(len(ev["spdxSidecarSha256"]), 64)
            else:
                self.assertEqual(len(r["requiredToolWheels"]), 2)

    def test_04_governance_and_readme_sync(self):
        c = self.summary["counts"]
        self.assertEqual(c["formalNoticeCount"], 0)
        self.assertEqual(c["formalPlpgsqlCheckCount"], 0)
        self.assertEqual(c["formalBindingCount"], 0)
        for k, v in self.summary["governance"].items():
            self.assertIs(v, True, f"governance.{k} must be True")
        self.assertIn(EXPECTED_HEAD, self.readme)
        for r in self.rows:
            self.assertIn(f"`{r['slot']}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
