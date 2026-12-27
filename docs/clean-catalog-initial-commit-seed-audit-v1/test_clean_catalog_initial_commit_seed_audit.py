import json
import pathlib
import unittest


PACK_DIR = pathlib.Path(__file__).resolve().parent
AUDIT_PATH = PACK_DIR / "clean-catalog-initial-commit-seed-audit.json"
README_PATH = PACK_DIR / "README.md"
RUNBOOK_PATH = PACK_DIR / "verification-and-abort-runbook.md"


class TestCleanCatalogInitialCommitSeedAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audit = json.loads(AUDIT_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.runbook = RUNBOOK_PATH.read_text(encoding="utf-8")

    def test_repo_pins_and_parentless_root_commit(self):
        target = self.audit["target_repository"]
        companion = self.audit["companion_repository"]
        self.assertEqual(target["full_name"], "pgextwin/catalog-clean-candidate")
        self.assertEqual(target["id"], 1512723737)
        self.assertTrue(target["private"])
        self.assertEqual(target["live_head_sha"], "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7")
        self.assertEqual(target["commit_count"], 1)
        self.assertEqual(target["parent_count"], 0)
        self.assertEqual(target["tree_blob_count"], 57)
        self.assertFalse(target["tree_truncated"])
        self.assertEqual(companion["full_name"], "pgextwin/build-clean-candidate")
        self.assertEqual(companion["id"], 1512723678)
        self.assertEqual(companion["live_head_sha"], "aadcc6230ae7fe091911a60e540c5bc1b0620034")

    def test_reconciliation_math_and_zero_forbidden_paths(self):
        rec = self.audit["reconciliation_against_pr_1186"]
        self.assertEqual(rec["live_blob_count"], 57)
        self.assertEqual(rec["pr_1186_allowlist_count"], 58)
        self.assertEqual(rec["exact_sha256_match_count"] + rec["updated_sha256_count"], rec["live_blob_count"])
        self.assertEqual(len(rec["updated_files"]), rec["updated_sha256_count"])
        self.assertEqual(rec["only_in_live"], [])
        self.assertEqual(rec["only_in_pr_1186"], ["docs/cli-install-candidate-ja.md"])
        self.assertEqual(rec["forbidden_path_matches"], [])
        for entry in rec["updated_files"]:
            self.assertNotEqual(entry["live_sha256"], entry["pr_1186_sha256"])
            self.assertEqual(len(entry["live_sha256"]), 64)
            self.assertEqual(len(entry["pr_1186_sha256"]), 64)

    def test_not_included_projection_and_pr_1186_pins(self):
        pr1186 = self.audit["prerequisite_pr_1186"]
        pins = self.audit["upstream_input_pins"]
        live_ni = self.audit["live_not_included_verification"]
        self.assertEqual(pr1186["pr_number"], 1186)
        self.assertEqual(pr1186["head_sha"], "21ed25cdaec66757631df97301deeadb342410fe")
        self.assertEqual(live_ni["item_count"], 29)
        self.assertEqual(live_ni["bytes"], pins["pr_1073_projection_bytes"])
        self.assertEqual(live_ni["sha256"], pins["pr_1073_projection_sha256"])
        self.assertTrue(live_ni["matches_pr_1073_projection_sha256"])

    def test_numerator_abort_guard_and_governance(self):
        num = self.audit["numerator"]
        self.assertEqual(num["before"], "0/1")
        self.assertEqual(num["after"], "1/1")
        self.assertEqual(num["status"], "verified_live_on_main")
        self.assertTrue(self.audit["abort_guard"]["do_not_reinitialize_catalog_clean_candidate"])
        gov = self.audit["governance"]
        self.assertTrue(gov["draft_pr_only"])
        for forbidden_flag in [
            "pushed_to_catalog_clean_candidate",
            "formal_inclusion",
            "public_release",
            "signing",
            "merge",
            "mark_ready",
            "workflow_dispatch",
            "upstream_submission",
            "notice_930_restarted",
        ]:
            self.assertFalse(gov[forbidden_flag], f"{forbidden_flag} must be False")
        self.assertIn("0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7", self.readme)
        self.assertIn("0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7", self.runbook)


if __name__ == "__main__":
    unittest.main()
