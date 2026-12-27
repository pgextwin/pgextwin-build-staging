import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestClean2RepoCocTemplatesPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "templates-manifest.json").read_text(encoding="utf-8")
        )

    def test_baselines_and_duplicate_check(self):
        dup = self.manifest["duplicate_check"]
        self.assertGreaterEqual(dup["checked_up_to_pr"], 1319)
        self.assertEqual(dup["duplicate_prs_found"], 0)
        self.assertEqual(dup["existing_in_clean_build"], [])
        self.assertEqual(dup["existing_in_clean_catalog"], [])
        base = self.manifest["measured_baselines"]
        self.assertEqual(base["build_clean_candidate"]["id"], 1512723678)
        self.assertEqual(base["catalog_clean_candidate"]["id"], 1512723737)

    def test_eight_draft_files_exist_and_nonempty(self):
        drafts = self.manifest["draft_files"]
        self.assertEqual(len(drafts), 8)
        for rel in drafts:
            p = PACK_DIR / rel
            self.assertTrue(p.is_file(), f"Missing draft: {rel}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 150)

    def test_issue_templates_have_yaml_frontmatter(self):
        for rel in (
            "drafts/ISSUE_TEMPLATE/bug_report_en.md",
            "drafts/ISSUE_TEMPLATE/bug_report_ja.md",
            "drafts/ISSUE_TEMPLATE/feature_request_en.md",
            "drafts/ISSUE_TEMPLATE/feature_request_ja.md",
        ):
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertTrue(txt.startswith("---\n"), f"Missing YAML frontmatter in {rel}")
            self.assertIn("name:", txt)
            self.assertIn("labels:", txt)

    def test_no_fabricated_emails_or_hashes(self):
        ph = self.manifest["undetermined_placeholders"]
        self.assertFalse(ph["fabricated"])
        self.assertIsNone(ph["CONDUCT_CONTACT_EMAIL"])
        self.assertIsNone(ph["CLI_VERSION"])
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        for rel in self.manifest["draft_files"]:
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(email_re.search(txt), f"Fabricated email in {rel}")
            self.assertIsNone(sha256_re.search(txt), f"Unexpected 64-hex hash in {rel}")

    def test_numerator_and_governance(self):
        num = self.manifest["numerator_state"]
        self.assertGreaterEqual(num["new_public_docs_ready"], 6)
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
