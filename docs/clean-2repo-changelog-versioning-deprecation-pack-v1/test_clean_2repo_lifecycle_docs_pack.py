import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestClean2RepoLifecycleDocsPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "lifecycle-docs-manifest.json").read_text(encoding="utf-8")
        )

    def test_switch_reason_and_baselines(self):
        sw = self.manifest["switch_reason"]
        self.assertEqual(sw["primary_already_completed_pr"]["pr_number"], 1322)
        self.assertEqual(sw["duplicate_prs_for_switched_scope"], 0)
        self.assertEqual(sw["referenced_only_legacy_changelog_pr"]["pr_number"], 1123)
        base = self.manifest["measured_baselines"]
        self.assertEqual(base["build_clean_candidate"]["id"], 1512723678)
        self.assertEqual(base["build_clean_candidate"]["existing_lifecycle_docs"], [])
        self.assertEqual(base["catalog_clean_candidate"]["id"], 1512723737)
        self.assertEqual(base["catalog_clean_candidate"]["existing_lifecycle_docs"], [])

    def test_six_draft_files_exist_and_nonempty(self):
        drafts = self.manifest["draft_files"]
        self.assertEqual(len(drafts), 6)
        for rel in drafts:
            p = PACK_DIR / rel
            self.assertTrue(p.is_file(), f"Missing draft: {rel}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 200)

    def test_placeholders_null_and_zero_fabrication(self):
        ph = self.manifest["undetermined_placeholders"]
        self.assertFalse(ph["fabricated"])
        for k, v in ph.items():
            if k != "fabricated":
                self.assertIsNone(v, f"Undetermined placeholder {k} must be None")
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{8,}\b")
        for rel in self.manifest["draft_files"]:
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(email_re.search(txt), f"Fabricated email in {rel}")
            self.assertIsNone(sha256_re.search(txt), f"Unexpected 64-hex hash in {rel}")
            self.assertIsNone(ga4_re.search(txt), f"Fabricated GA4 ID in {rel}")

    def test_changelog_has_placeholders_and_cli_contract_alignment(self):
        for rel in ("drafts/CHANGELOG_en.md", "drafts/CHANGELOG_ja.md"):
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("{{RELEASE_TAG}}", txt)
            self.assertIn("{{RELEASE_DATE}}", txt)
            self.assertIn("{{CLI_VERSION}}", txt)

    def test_numerator_and_governance(self):
        num = self.manifest["numerator_state"]
        self.assertEqual(num["new_public_docs_ready"], 6)
        self.assertEqual(num["phase_b_numerator"], "0/2")
        self.assertEqual(num["this_pr_phase_b_delta"], 0)
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        self.assertFalse(gov["formal_inclusion"])
        self.assertFalse(gov["public_release"])
        self.assertFalse(gov["workflow_dispatch"])
        self.assertFalse(gov["repo_mutation"])
        self.assertEqual(gov["new_gates_added"], 0)
        self.assertEqual(gov["new_denominators_added"], 0)


if __name__ == "__main__":
    unittest.main()
