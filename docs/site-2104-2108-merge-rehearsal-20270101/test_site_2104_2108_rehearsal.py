import hashlib
import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


class TestSite2104And2108MergeRehearsal(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((DIR / "mechanical-reconciliation.json").read_text(encoding="utf-8"))
        self.combined_patch = (DIR / "combined-2104-2108.patch").read_text(encoding="utf-8")
        self.rebased_patch = (DIR / "2108-after-2104.patch").read_text(encoding="utf-8")

    def test_all_mechanical_assertions_pass(self):
        assertions = self.report["assertions"]
        self.assertEqual(len(assertions), 18)
        for key, val in assertions.items():
            self.assertTrue(val, f"Assertion failed: {key}")

    def test_patch_hashes_and_no_conflict_markers(self):
        for label, fname, content in [
            ("combinedPatch", "combined-2104-2108.patch", self.combined_patch),
            ("rebased2108After2104Patch", "2108-after-2104.patch", self.rebased_patch),
        ]:
            meta = self.report["resolutionPatches"][label]
            actual_sha = hashlib.sha256((DIR / fname).read_bytes()).hexdigest()
            self.assertEqual(actual_sha, meta["sha256"])
            self.assertNotIn("<<<<<<<", content)
            self.assertNotIn("=======", content)
            self.assertNotIn(">>>>>>>", content)
            self.assertIn("diff --git a/tools/site/build_site.py b/tools/site/build_site.py", content)
            self.assertIn("diff --git a/.github/workflows/pages-deploy.yml b/.github/workflows/pages-deploy.yml", content)

    def test_combined_patch_contains_both_conflict_resolutions(self):
        self.assertIn("var origins=el.dataset.origins||el.dataset.origin||'';", self.combined_patch)
        self.assertIn("replace('{central}',String(shownC)).replace('{external}',String(shownE))", self.combined_patch)
        self.assertIn("{c['link_install']}", self.combined_patch)
        self.assertIn("{c['link_cliref']}", self.combined_patch)
        self.assertIn('chrome(lang,1,body,path=f"{lang}/cli.html")', self.combined_patch)

    def test_install_examples_and_proof_dir_and_external_counts(self):
        langs = self.report["verificationAfterCombinedApply"]["languages"]
        for lang in ("en", "ja"):
            d = langs[lang]
            self.assertEqual(d["index_install_total_count"], 79)
            self.assertEqual(d["pkg_install_examples_count"], 78)
            self.assertEqual(d["install_version_mismatches"], [])
            self.assertEqual(d["pg_hint_plan_pg19"], {"pg": "19", "version": "1.9.0", "revision": "1"})
            self.assertEqual(d["pgaudit_pg19"], {"pg": "19", "version": "19.0", "revision": "1"})
            self.assertEqual(d["index_proof_dir_count"], 0)
            self.assertEqual(d["cli_proof_dir_count"], 0)
            self.assertEqual(d["external_by_pg"], {"15": 5, "16": 5, "17": 5, "18": 6, "19": 2})

    def test_language_switcher_breakdown_and_369_links(self):
        v = self.report["verificationAfterCombinedApply"]
        self.assertEqual(v["languageSwitcher"]["enPagesChecked"], 26)
        self.assertEqual(v["languageSwitcher"]["jaPagesChecked"], 26)
        self.assertEqual(v["languageSwitcher"]["totalPagesChecked"], 52)
        self.assertEqual(v["languageSwitcher"]["mismatches"], [])
        self.assertEqual(v["jaUnlocalizedLinks"], [])
        self.assertTrue(v["rootIndex"]["hasStylesheet"])
        self.assertTrue(v["rootIndex"]["hasEnJaLinks"])
        self.assertFalse(v["rootIndex"]["pagesDeployOverwritesRoot"])
        self.assertEqual(v["nonIncludedVsOfficialWatch"], {"notIncludedCount": 23, "officialWatchCount": 5, "overlapCount": 0})
        for lang in ("en", "ja"):
            d = v["languages"][lang]
            self.assertEqual(d["default_counts"], {"shown": 85, "central": 78, "external": 7})
            self.assertEqual(d["official_first_links_present"], 369)
            self.assertEqual(d["official_first_links_missing"], 0)


if __name__ == "__main__":
    unittest.main()
