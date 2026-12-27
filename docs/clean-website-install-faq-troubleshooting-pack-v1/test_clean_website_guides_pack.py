import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestCleanWebsiteGuidesPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "website-guides-manifest.json").read_text(encoding="utf-8")
        )

    def test_baselines_and_duplicate_check(self):
        self.assertGreaterEqual(self.manifest["duplicate_check"]["checked_up_to_pr"], 1317)
        self.assertEqual(self.manifest["duplicate_check"]["duplicate_prs_found"], 0)
        cat = self.manifest["measured_baselines"]["catalog_clean_candidate"]
        self.assertEqual(cat["id"], 1512723737)
        self.assertEqual(cat["head_sha"], "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7")
        self.assertEqual(cat["cli_contract_git_sha"], "74edabec2c13")

    def test_six_draft_files_exist_and_nonempty(self):
        drafts = self.manifest["draft_files"]
        self.assertEqual(len(drafts), 6)
        for rel in drafts:
            p = PACK_DIR / rel
            self.assertTrue(p.is_file(), f"Missing draft: {rel}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 200)

    def test_install_guides_match_cli_1_0_contract(self):
        for rel in ("drafts/website/install-en.md", "drafts/website/install-ja.md"):
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("pgextwin list", txt)
            self.assertIn("pgextwin download", txt)
            self.assertIn("pgextwin verify", txt)
            self.assertNotIn("pgextwin install", txt)

    def test_no_fabricated_hashes_emails_or_ga_ids(self):
        ph = self.manifest["undetermined_placeholders"]
        self.assertFalse(ph["fabricated"])
        for k, v in ph.items():
            if k != "fabricated":
                self.assertIsNone(v, f"Undetermined placeholder {k} must be None")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{8,}\b")
        for rel in self.manifest["draft_files"]:
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(sha256_re.search(txt), f"Unexpected 64-hex hash in {rel}")
            self.assertIsNone(email_re.search(txt), f"Unexpected email in {rel}")
            self.assertIsNone(ga4_re.search(txt), f"Unexpected GA4 ID in {rel}")

    def test_numerator_and_governance(self):
        num = self.manifest["numerator_state"]
        self.assertEqual(num["website_docs_ready_count"], 6)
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
