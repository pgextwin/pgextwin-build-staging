import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent


class TestCleanBuildCatalogPublicDocsPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (PACK_DIR / "public-docs-draft-manifest.json").read_text(encoding="utf-8")
        )

    def test_switch_reason_references_pr1291_and_baselines(self):
        sw = self.manifest["switch_reason"]
        self.assertEqual(sw["duplicate_pr_found"]["pr_number"], 1291)
        self.assertEqual(sw["duplicate_pr_found"]["head_sha"], "ef5755bb")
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

    def test_all_seven_draft_files_exist_and_nonempty(self):
        drafts = self.manifest["draft_files"]
        self.assertEqual(len(drafts), 7)
        for rel in drafts:
            p = PACK_DIR / rel
            self.assertTrue(p.is_file(), f"Missing draft: {rel}")
            self.assertGreater(len(p.read_text(encoding="utf-8").strip()), 100)

    def test_undetermined_placeholders_are_null_and_not_fabricated(self):
        ph = self.manifest["undetermined_placeholders"]
        self.assertFalse(ph["fabricated"])
        for key in (
            "SITE",
            "RELEASE_TAG",
            "RELEASE_DATE",
            "CLI_VERSION",
            "CLI_EXE_URL",
            "CLI_SHA256",
            "SIGNED_CATALOG_SHA256",
            "PUBLISHED_COMBINATION_COUNT",
        ):
            self.assertIsNone(ph[key], f"Placeholder {key} must be None")

    def test_draft_contents_have_no_fabricated_hashes_or_ga_ids(self):
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{8,}\b")
        for rel in self.manifest["draft_files"]:
            txt = (PACK_DIR / rel).read_text(encoding="utf-8")
            self.assertIsNone(sha256_re.search(txt), f"Unexpected 64-hex hash in {rel}")
            self.assertIsNone(ga4_re.search(txt), f"Unexpected GA4 ID in {rel}")
        rn = (PACK_DIR / "drafts/release-notes/release-notes-en-ja.md").read_text(encoding="utf-8")
        for token in ("{{RELEASE_TAG}}", "{{RELEASE_DATE}}", "{{CLI_VERSION}}", "{{CLI_SHA256}}", "{{SIGNED_CATALOG_SHA256}}"):
            self.assertIn(token, rn)

    def test_governance_and_zero_execution(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        self.assertFalse(gov["wave1_3_numerator_changed_in_this_pr"])
        self.assertFalse(gov["formal_inclusion"])
        self.assertFalse(gov["public_release"])
        self.assertFalse(gov["workflow_dispatch"])
        self.assertFalse(gov["repo_mutation"])
        self.assertEqual(gov["new_gates_added"], 0)
        self.assertEqual(gov["new_denominators_added"], 0)


if __name__ == "__main__":
    unittest.main()
