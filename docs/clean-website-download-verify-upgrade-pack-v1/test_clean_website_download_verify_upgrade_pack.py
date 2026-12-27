import json
import re
import unittest
from pathlib import Path


PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-download-verify-upgrade-manifest.json"


class TestCleanWebsiteDownloadVerifyUpgradePack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_baselines_and_duplicate_check(self):
        baselines = self.manifest["clean_baselines"]
        self.assertEqual(
            baselines["build_clean_candidate"]["repo_id"], 1512723678
        )
        self.assertEqual(
            baselines["build_clean_candidate"]["head_sha"],
            "01b8be6266b5054ec5f5f695828309f8c1e22beb",
        )
        self.assertEqual(
            baselines["catalog_clean_candidate"]["repo_id"], 1512723737
        )
        self.assertEqual(
            baselines["catalog_clean_candidate"]["head_sha"],
            "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7",
        )
        self.assertEqual(
            self.manifest["cli_contract_ref"]["git_sha"], "74edabec2c13"
        )
        dup = self.manifest["duplicate_check"]
        self.assertFalse(dup["overlap_found"])
        self.assertGreaterEqual(dup["checked_up_to_pr"], 1324)
        for pr_num in (1120, 1224, 1291, 1312, 1317, 1319, 1321, 1322, 1324):
            self.assertIn(pr_num, dup["existing_public_doc_prs"])
        self.assertIn(1129, dup["cross_referenced_non_overlapping_prs"])
        self.assertEqual(self.manifest["ready_count"], 6)

    def test_six_bilingual_drafts_exist_and_non_empty(self):
        docs = self.manifest["documents"]
        self.assertEqual(len(docs), 6)
        topics = {"download": set(), "verify": set(), "upgrade-uninstall": set()}
        for doc in docs:
            path = PACK_DIR / doc["draft_path"]
            self.assertTrue(path.is_file(), f"Missing draft: {path}")
            content = path.read_text(encoding="utf-8").strip()
            self.assertGreater(len(content), 200)
            self.assertTrue(doc["ready_on_muse_apply"])
            topics[doc["topic"]].add(doc["language"])
        for topic, langs in topics.items():
            self.assertEqual(langs, {"en", "ja"}, f"Incomplete languages for {topic}")

    def test_cli_contract_alignment_and_no_fabricated_commands(self):
        forbidden_commands = (
            "pgextwin install",
            "pgextwin upgrade",
            "pgextwin uninstall",
            "pgextwin remove",
        )
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            lower = text.lower()
            for bad in forbidden_commands:
                self.assertNotIn(bad, lower, f"Forbidden command {bad} in {doc['id']}")
            if doc["topic"] == "download":
                self.assertIn("pgextwin list", text)
                self.assertIn("pgextwin download", text)
                self.assertIn("--output", text)
                self.assertIn("--json", text)
            elif doc["topic"] == "verify":
                self.assertIn("pgextwin verify DIR [--json]", text)
            elif doc["topic"] == "upgrade-uninstall":
                self.assertIn("pgextwin download", text)
                self.assertIn("pgextwin verify", text)
                self.assertIn("ALTER EXTENSION", text)
                self.assertIn("DROP EXTENSION", text)

    def test_no_fabricated_values_or_placeholders_violated(self):
        self.assertFalse(self.manifest["fabricated"])
        for key, val in self.manifest["undetermined_placeholders"].items():
            self.assertIsNone(val, f"Undetermined placeholder {key} must be null")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{8,}\b")
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            self.assertIsNone(sha256_re.search(text), f"Fabricated SHA-256 in {doc['id']}")
            self.assertIsNone(ga4_re.search(text), f"Fabricated GA4 ID in {doc['id']}")
            self.assertIsNone(email_re.search(text), f"Hardcoded email in {doc['id']}")

    def test_phase_b_and_governance_guards(self):
        self.assertEqual(
            self.manifest["phase_b_progress"],
            {"current": "0/2", "delta": 0, "post_g1_target": "2/2"},
        )
        gov = self.manifest["governance"]
        self.assertTrue(gov["draft_pr_only"])
        for key in (
            "formal_inclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repo_mutation",
            "external_submission",
            "upstream_submission",
            "new_gates_or_denominators",
        ):
            self.assertFalse(gov[key], f"Governance flag {key} must be False")


if __name__ == "__main__":
    unittest.main()
