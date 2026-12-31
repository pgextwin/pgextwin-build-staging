import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


class TestSiteGenerationFixCandidates(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((DIR / "mechanical-reconciliation.json").read_text(encoding="utf-8"))
        self.patch = (DIR / "build_site.py.patch").read_text(encoding="utf-8")

    def test_all_mechanical_assertions_pass(self):
        assertions = self.report["assertions"]
        self.assertTrue(assertions)
        for key, val in assertions.items():
            self.assertTrue(val, f"Assertion failed: {key}")

    def test_install_examples_before_and_after(self):
        for lang in ("en", "ja"):
            b = self.report["before"]["languages"][lang]
            a = self.report["after"]["languages"][lang]
            self.assertEqual(b["index_install_count"], 79)
            self.assertEqual(b["index_proof_dir_count"], 79)
            self.assertEqual(len(b["install_version_mismatches"]), 2)
            self.assertEqual(a["index_install_count"], 79)
            self.assertEqual(a["index_proof_dir_count"], 0)
            self.assertEqual(a["cli_proof_dir_count"], 0)
            self.assertEqual(a["install_version_mismatches"], [])
            self.assertEqual(a["spot_checked_examples"]["pg_hint_plan"]["version"], "1.9.0")
            self.assertEqual(a["spot_checked_examples"]["pgaudit"]["version"], "19.0")

    def test_external_slot_counts_pg15_to_19(self):
        for lang in ("en", "ja"):
            b = self.report["before"]["languages"][lang]
            a = self.report["after"]["languages"][lang]
            self.assertEqual(b["external_counts_pg15_to_19"], [4, 4, 4, 5, 2])
            self.assertEqual(a["external_counts_pg15_to_19"], [5, 5, 5, 6, 2])
            for pg in ("15", "16", "17", "18"):
                self.assertIn("pg_show_plans", a["external_by_pg"][pg])
            self.assertNotIn("pg_show_plans", a["external_by_pg"]["19"])
            self.assertEqual(a["central_counts_pg15_to_19"], b["central_counts_pg15_to_19"])

    def test_patch_touches_only_build_site_py(self):
        headers = [line for line in self.patch.splitlines() if line.startswith("diff --git ")]
        self.assertEqual(headers, ["diff --git a/tools/site/build_site.py b/tools/site/build_site.py"])
        self.assertIn("data-pg-external", self.patch)
        self.assertIn("data-pg-central", self.patch)
        self.assertIn("data-origins", self.patch)


if __name__ == "__main__":
    unittest.main()
