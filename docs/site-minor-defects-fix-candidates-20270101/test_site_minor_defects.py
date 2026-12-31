import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


class TestSiteMinorDefectsFixCandidates(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((DIR / "mechanical-reconciliation.json").read_text(encoding="utf-8"))
        self.patch = (DIR / "site-minor-defects.patch").read_text(encoding="utf-8")

    def test_all_mechanical_assertions_pass(self):
        assertions = self.report["assertions"]
        self.assertTrue(assertions)
        for key, val in assertions.items():
            self.assertTrue(val, f"Assertion failed: {key}")

    def test_language_switcher_52_pages_zero_mismatches(self):
        sw = self.report["languageSwitcherVerification"]
        self.assertEqual(sw["enPagesChecked"], 26)
        self.assertEqual(sw["jaPagesChecked"], 26)
        self.assertEqual(sw["totalPagesChecked"], 52)
        self.assertEqual(sw["mismatches"], [])

    def test_counts_and_non_included_watch_separation(self):
        cd = self.report["countDisplayAfter"]
        self.assertIn("85", cd["en"])
        self.assertIn("78", cd["en"])
        self.assertIn("7", cd["en"])
        self.assertIn("85", cd["ja"])
        self.assertIn("78", cd["ja"])
        self.assertIn("7", cd["ja"])
        nw = self.report["nonIncludedVsOfficialWatch"]
        self.assertEqual(nw["nonIncludedCount"], 23)
        self.assertEqual(nw["officialWatchCount"], 5)
        self.assertEqual(nw["idOverlap"], [])
        self.assertTrue(nw["enWatchHeadingWithCount"])
        self.assertTrue(nw["jaWatchHeadingWithCount"])

    def test_patch_targets_expected_files_only(self):
        headers = [line for line in self.patch.splitlines() if line.startswith("diff --git ")]
        self.assertEqual(
            headers,
            [
                "diff --git a/.github/workflows/pages-deploy.yml b/.github/workflows/pages-deploy.yml",
                "diff --git a/tools/site/build_site.py b/tools/site/build_site.py",
            ],
        )


if __name__ == "__main__":
    unittest.main()
