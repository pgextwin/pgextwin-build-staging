import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestClean2RepoCommunityDocsPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "community-docs-manifest.json").read_text(encoding="utf-8")
        )

    def test_clean_baselines_and_zero_duplicates(self):
        dup = self.manifest["duplicate_check"]
        self.assertGreaterEqual(dup["checked_up_to_pr"], 1314)
        self.assertEqual(dup["duplicate_prs_found"], 0)
        self.assertEqual(dup["existing_community_docs_in_clean_build"], [])
        self.assertEqual(dup["existing_community_docs_in_clean_catalog"], [])

        base = self.manifest["measured_clean_baselines"]
        self.assertEqual(base["build_clean_candidate"]["id"], 1512723678)
        self.assertEqual(
            base["build_clean_candidate"]["head_sha"],
            "01b8be6266b5054ec5f5f695828309f8c1e22beb",
        )
        self.assertEqual(base["catalog_clean_candidate"]["id"], 1512723737)
        self.assertEqual(
            base["catalog_clean_candidate"]["head_sha"],
            "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7",
        )

    def test_twelve_draft_files_exist_and_cover_both_repos(self):
        build_files = self.manifest["draft_files"]["clean_build"]
        catalog_files = self.manifest["draft_files"]["clean_catalog"]
        self.assertEqual(len(build_files), 6)
        self.assertEqual(len(catalog_files), 6)
        for rel in build_files + catalog_files:
            p = PACK_DIR / rel
            self.assertTrue(p.is_file(), f"Missing draft file: {rel}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 150)

    def test_security_docs_require_private_reporting_and_no_fabricated_email(self):
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for rel in (
            "drafts/clean-build/SECURITY.md",
            "drafts/clean-build/SECURITY_ja.md",
            "drafts/clean-catalog/SECURITY.md",
            "drafts/clean-catalog/SECURITY_ja.md",
        ):
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("{{SECURITY_ADVISORY_URL}}", txt)
            self.assertIn("{{SECURITY_CONTACT_EMAIL}}", txt)
            self.assertIsNone(email_re.search(txt), f"Fabricated email found in {rel}")

    def test_placeholders_null_and_no_fabricated_hashes(self):
        ph = self.manifest["undetermined_placeholders"]
        self.assertFalse(ph["fabricated"])
        for k, v in ph.items():
            if k != "fabricated":
                self.assertIsNone(v, f"Undetermined placeholder {k} must be None")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        for rel in self.manifest["draft_files"]["clean_build"] + self.manifest["draft_files"]["clean_catalog"]:
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(sha256_re.search(txt), f"Unexpected 64-hex hash in {rel}")

    def test_numerator_and_governance(self):
        num = self.manifest["numerator_state"]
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
