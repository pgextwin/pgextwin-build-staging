#!/usr/bin/env python3
"""Offline verification for plpgsql_check final 5-slot direct dispatch-ready input pack (v3)."""
import json
import pathlib
import unittest

BASE = pathlib.Path(__file__).resolve().parent
EXPECTED_HEAD = "3525b403ee04f0a4150b42670fbd0a0f23b75715"
EXPECTED_COMMIT = "12c9e748218eac6c04a5dd57b4a6974826fbbf6d"
EXPECTED_SLOTS = [f"plpgsql_check|{n}" for n in (15, 16, 17, 18, 19)]


class TestPlpgsqlCheckFinal5Ready(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [
            json.loads(line)
            for line in (BASE / "plpgsql-check-final-5-slots.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        cls.summary = json.loads((BASE / "plpgsql-check-final-5-summary.json").read_text(encoding="utf-8"))
        cls.readme = (BASE / "README.md").read_text(encoding="utf-8")

    def test_01_exact_five_slots_ready_and_zero_overlap(self):
        self.assertEqual([r["slot"] for r in self.rows], EXPECTED_SLOTS)
        self.assertTrue(all(r["verdict"] == "READY" for r in self.rows))
        self.assertEqual(self.summary["counts"]["targetSlots"], 5)
        self.assertEqual(self.summary["counts"]["readySlots"], 5)
        self.assertEqual(self.summary["counts"]["notReadySlots"], 0)
        self.assertEqual(self.summary["counts"]["overlapWithOpenPrs"], 0)
        checked_prs = {x["pr"] for x in self.summary["nonOverlapVerification"]}
        self.assertTrue({723, 802, 812, 818, 825, 826, 838}.issubset(checked_prs))

    def test_02_live_head_recipe_sdk_and_wheel_pins(self):
        self.assertEqual(self.summary["candidateHead"], EXPECTED_HEAD)
        seen_recipes = set()
        for r in self.rows:
            dt = r["dispatchTarget"]
            self.assertEqual(dt["expected_commit"], EXPECTED_HEAD)
            self.assertEqual(dt["mode"], "build_compare")
            self.assertIs(dt["allow_pinned_get"], True)
            self.assertEqual(r["recipeAndSourcePins"]["upstreamCommit"], EXPECTED_COMMIT)
            self.assertEqual(len(r["recipeAndSourcePins"]["effectiveRecipeSha256"]), 64)
            seen_recipes.add(r["recipeAndSourcePins"]["effectiveRecipeSha256"])
            self.assertEqual(len(r["sdkExpected"]["sha256"]), 64)
            self.assertEqual(len(r["requiredToolWheels"]), 2)
            wheel_names = [w["filename"] for w in r["requiredToolWheels"]]
            self.assertEqual(wheel_names, ["meson-1.8.3-py3-none-any.whl", "ninja-1.11.1.4-py3-none-win_amd64.whl"])
        self.assertEqual(len(seen_recipes), 5)

    def test_03_zero_fabrication_and_expected_verdict_contract(self):
        for r in self.rows:
            op = r["operatorSuppliedAtDispatch"]
            self.assertIs(op["fabricated"], False)
            self.assertIsNone(op["sdk_preflight"])
            self.assertIsNone(op["private_input_envelope"])
            exp = r["expectedPostRunVerdict"]
            self.assertEqual(exp["commit"], EXPECTED_HEAD)
            self.assertEqual(exp["formalBindingCount"], 0)
            self.assertEqual(exp["innerZipMemberCount"], 7)
            pinfo = exp["standardPackageInfoJsonRequiredFields"]
            self.assertEqual(pinfo["package"]["name"], "plpgsql_check")
            self.assertEqual(pinfo["upstream"]["commit"], EXPECTED_COMMIT)
            self.assertEqual(pinfo["candidateHead"], EXPECTED_HEAD)
            pb = r["priorVerifiedBaseline"]["buildComparePre829"]
            self.assertIs(pb["hasStandardPackageAndUpstreamFields"], False)
            self.assertIs(pb["outerCrcOk"], True)
            self.assertIs(pb["innerCrcOk"], True)
            prt = r["priorVerifiedBaseline"]["runtimeWitness2f31be10"]
            self.assertEqual(prt["result"]["status"], "PASS_PLPGSQL_CHECK_LINT_AND_OWNED_DLL_WITNESS")
            self.assertIs(prt["result"]["loadedDllMatched"], True)

    def test_04_governance_flags_and_readme_sync(self):
        self.assertEqual(self.summary["counts"]["formalPlpgsqlCheckCount"], 0)
        self.assertEqual(self.summary["counts"]["formalBindingCount"], 0)
        gov = self.summary["governance"]
        for k in (
            "noFormalInclusion",
            "noPublication",
            "noSigning",
            "noMerge",
            "noMarkReady",
            "noDispatchExecuted",
            "noFabricatedApprovalsOrEnvelopes",
            "existingPrsUntouched",
        ):
            self.assertIs(gov[k], True)
        self.assertIn(EXPECTED_HEAD, self.readme)
        for slot in EXPECTED_SLOTS:
            self.assertIn(f"`{slot}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
