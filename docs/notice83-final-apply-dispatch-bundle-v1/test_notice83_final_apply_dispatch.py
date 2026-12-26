#!/usr/bin/env python3
"""Offline integrity check for NOTICE 83-slot final apply & dispatch bundle (#885 + #886)."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
HEAD_PREP = "3525b403ee04f0a4150b42670fbd0a0f23b75715"
HEAD_885 = "8a696bd6f7c0a60f85e5b853e516b21581326828"
HEAD_886 = "b9a4a0dbf395bb06f12e1809bc500e4fe7a2ec1b"


class TestNotice83FinalApplyDispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(l)
            for l in (BASE / "notice83-final-apply-dispatch.jsonl").read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        cls.summary = json.loads((BASE / "summary.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_83_unique_slots_and_cross_hash_match(self):
        self.assertEqual(len(self.rows), 83)
        self.assertEqual(len({r["slot"] for r in self.rows}), 83)
        self.assertEqual([r["unifiedOrder"] for r in self.rows], list(range(1, 84)))
        for r in self.rows:
            self.assertEqual(r["verdict"], "READY")
            c = r["componentAcceptancePr885"]
            b = r["liveRecipeAndNativePairPr883"]
            self.assertEqual(c["nativeSha256"], b["verifiedNativePairEvidence"]["innerZipSha256"])
            self.assertEqual(len(c["componentZipSha256"]), 64)

    def test_02_component_categories_5_to_83(self):
        cats = {k: sum(1 for r in self.rows if r["componentAcceptancePr885"]["category"] == k) for k in ("unchanged", "crlf_only", "readme_only", "both")}
        self.assertEqual(cats, {"unchanged": 5, "crlf_only": 38, "readme_only": 10, "both": 30})
        self.assertEqual(sum(cats.values()), 83)

    def test_03_dispatch_static_fields_and_zero_fabrication(self):
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["routeTier"] == "notice_61"), 61)
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["routeTier"] == "priority_45"), 22)
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["needsWinflex"]), 8)
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["needsCurl"]), 5)
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["adapterExternalFetchKind"] == "h3-core-cmake-fetchcontent"), 5)
        self.assertEqual(sum(1 for r in self.rows if r["dispatchStaticInputsPr886"]["adapterExternalFetchKind"] == "meson-ninja-pypi-wheels"), 10)
        for r in self.rows:
            d = r["dispatchStaticInputsPr886"]
            self.assertEqual(d["expected_commit"], HEAD_PREP)
            self.assertIs(d["allow_pinned_get"], True)
            self.assertTrue(d["planned_scope"].startswith("build-final-"))
            self.assertTrue(d["source_intake_mode"].startswith("SAME_RUN_PINNED_"))
            op = r["operatorSuppliedAtDispatch"]
            self.assertIs(op["fabricated"], False)
            self.assertIsNone(op["sdk_preflight"])
            self.assertIsNone(op["private_input_envelope"])

    def test_04_governance_and_readme_sync(self):
        c = self.summary["counts"]
        self.assertEqual(c["formalNoticeCount"], 0)
        self.assertEqual(c["formalBindingCount"], 0)
        self.assertEqual(c["missingSlots"], 0)
        self.assertEqual(c["overlapSlots"], 0)
        for k, v in self.summary["governance"].items():
            self.assertIs(v, True, f"governance.{k} must be True")
        self.assertIn(HEAD_885, self.readme)
        self.assertIn(HEAD_886, self.readme)
        for r in self.rows:
            self.assertIn(f"`{r['slot']}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
