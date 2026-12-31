import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

CANDIDATE_DIR = Path(__file__).resolve().parent
INPUT_PATH = CANDIDATE_DIR / "catalog-display-copy-input.json"
VERIFIER_PATH = CANDIDATE_DIR / "verify_display_copy_input.py"


class WrappersCatalogDisplayCopyInputTest(unittest.TestCase):
    def setUp(self):
        self.spec = json.loads(INPUT_PATH.read_text(encoding="utf-8"))

    def test_boundary_flags_and_no_preemption(self):
        self.assertTrue(self.spec["candidateOnly"])
        self.assertFalse(self.spec["ownerSelectionConfirmed"])
        self.assertFalse(self.spec["productAcceptance"])
        self.assertFalse(self.spec["formalInclusion"])
        self.assertFalse(self.spec["formalRedistribution"])
        self.assertTrue(self.spec["decisionPremise"]["ownerApprovalRequired"])
        self.assertFalse(self.spec["decisionPremise"]["touchesNoticeOriginalGeneration"])

    def test_fixed_counts_not_bumped_while_in_progress(self):
        counts = self.spec["catalogBaseline"]["measuredCounts"]
        self.assertEqual(counts["centralExtensions"], 78)
        self.assertEqual(counts["centralSlots"], 347)
        self.assertEqual(counts["externalAndStandalonePackages"], 7)
        self.assertEqual(counts["totalCatalogPackages"], 85)
        self.assertEqual(counts["nonIncludedItems"], 23)
        self.assertEqual(counts["inProgressItems"], 2)
        for row in self.spec["fixedCountAudit"]:
            self.assertFalse(row["changeRequiredWhileInProgress"])
            self.assertGreaterEqual(len(row["locations"]), 1)

    def test_apply_order_and_copy_invariants(self):
        steps = self.spec["applyOrder"]
        self.assertEqual([s["step"] for s in steps], [1, 2, 3])
        reps = steps[0]["replacements"]
        self.assertEqual([r["line"] for r in reps], [364, 367, 368])
        en_after = [r["after"] for r in reps if r["field"].endswith(".en")][0]
        ja_after = [r["after"] for r in reps if r["field"].endswith(".ja")][0]
        self.assertIn("pending owner decision", en_after)
        self.assertIn("auth0_fdw", en_after)
        self.assertNotIn("formally included", en_after.lower())
        self.assertIn("オーナー判断待ち", ja_after)
        self.assertIn("未収録", ja_after)
        self.assertIn("auth0_fdw", ja_after)
        derived_files = [c["file"] for c in steps[1]["expectedDerivedChanges"]]
        self.assertEqual(
            derived_files,
            [
                "site/en/in-progress.html",
                "site/ja/in-progress.html",
                "site/en/not-included.html",
                "site/ja/not-included.html",
            ],
        )

    def test_no_overlap_with_notice_original_generation(self):
        touched = {self.spec["applyOrder"][0]["file"]} | {
            c["file"] for c in self.spec["applyOrder"][1]["expectedDerivedChanges"]
        }
        for path in touched:
            self.assertNotIn("THIRD_PARTY_NOTICES", path)
            self.assertNotIn("THIRD-PARTY-NOTICES", path)
            self.assertNotIn("adapter.ps1", path)

    def test_verifier_cli_static_and_optional_catalog_dry_run(self):
        r = subprocess.run([sys.executable, "-B", str(VERIFIER_PATH)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d["staticCheck"], "PASS")

        cat_dir = os.environ.get("PGEXTWIN_CATALOG_DIR")
        if cat_dir and Path(cat_dir).is_dir():
            r2 = subprocess.run(
                [sys.executable, "-B", str(VERIFIER_PATH), "--catalog-dir", cat_dir],
                capture_output=True,
                text=True,
            )
            self.assertEqual(r2.returncode, 0, r2.stderr)
            d2 = json.loads(r2.stdout)
            self.assertEqual(d2["catalogDryRun"], "PASS")


if __name__ == "__main__":
    unittest.main()
