import json
import re
import unittest
from pathlib import Path


PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-licensing-attribution-notices-manifest.json"


class TestCleanWebsiteLicensingAttributionNoticesPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_baselines_and_duplicate_check(self):
        baselines = self.manifest["clean_baselines"]
        self.assertEqual(baselines["build_clean_candidate"]["repo_id"], 1512723678)
        self.assertEqual(
            baselines["build_clean_candidate"]["head_sha"],
            "6d7e5e6d2511bb648e6062300570fb4b79b2553a",
        )
        self.assertEqual(baselines["catalog_clean_candidate"]["repo_id"], 1512723737)
        self.assertEqual(
            baselines["catalog_clean_candidate"]["head_sha"],
            "0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7",
        )
        self.assertEqual(self.manifest["cli_contract_ref"]["git_sha"], "74edabec2c13")
        dup = self.manifest["duplicate_check"]
        self.assertFalse(dup["overlap_found"])
        self.assertGreaterEqual(dup["checked_up_to_pr"], 1339)
        for pr_num in (930, 1120, 1224, 1291, 1308, 1309, 1312, 1317, 1319, 1321, 1322, 1324, 1326, 1327, 1328, 1329, 1331, 1332, 1335, 1336, 1337, 1338, 1339):
            self.assertIn(pr_num, dup["checked_existing_prs"])
        self.assertEqual(self.manifest["ready_count"], 6)

    def test_six_bilingual_drafts_headings_and_parity(self):
        docs = self.manifest["documents"]
        self.assertEqual(len(docs), 6)
        by_topic = {}
        heading_re = re.compile(r"^(#{1,3})\s+.+$", re.MULTILINE)
        for doc in docs:
            path = PACK_DIR / doc["draft_path"]
            self.assertTrue(path.is_file(), f"Missing draft: {path}")
            content = path.read_text(encoding="utf-8").strip()
            self.assertGreater(len(content), 200)
            self.assertTrue(doc["ready_on_muse_apply"])
            self.assertTrue(doc["target_placement_placeholder"].startswith("{{WEBSITE_"))
            headings = [m.group(1) for m in heading_re.finditer(content)]
            self.assertGreaterEqual(len(headings), 4, f"Expected H1+H2 headings in {doc['id']}")
            self.assertEqual(headings[0], "#", f"First heading must be H1 in {doc['id']}")
            by_topic.setdefault(doc["topic"], {})[doc["language"]] = headings
        self.assertEqual(set(by_topic.keys()), {"licensing", "attribution", "third-party-notices"})
        for topic, lang_map in by_topic.items():
            self.assertEqual(set(lang_map.keys()), {"en", "ja"}, f"Incomplete EN/JA pair for {topic}")
            self.assertEqual(lang_map["en"], lang_map["ja"], f"Heading structure mismatch for {topic}")

    def test_cli_contract_and_policy_content(self):
        forbidden = (
            "pgextwin install",
            "pgextwin upgrade",
            "pgextwin uninstall",
            "pgextwin remove",
            "pgextwin init",
        )
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            lower = text.lower()
            for bad in forbidden:
                self.assertNotIn(bad, lower, f"Forbidden command {bad} in {doc['id']}")
            if doc["topic"] == "licensing":
                self.assertIn("HOLD", text)
                self.assertIn("pgextwin verify DIR", text)
            elif doc["topic"] == "third-party-notices":
                self.assertIn("pgextwin verify DIR", text)
                self.assertIn("NOTICE", text)

    def test_no_fabricated_values_and_placeholder_format(self):
        self.assertFalse(self.manifest["fabricated"])
        for key, val in self.manifest["undetermined_placeholders"].items():
            self.assertIsNone(val, f"Undetermined placeholder {key} must be null")
        sha256_re = re.compile(r"\b[0-9a-fA-F]{64}\b")
        ga4_re = re.compile(r"\bG-[A-Z0-9]{8,}\b")
        email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
        placeholder_re = re.compile(r"\{\{([^}]+)\}\}")
        valid_token_re = re.compile(r"^[A-Z0-9_]+$")
        for doc in self.manifest["documents"]:
            text = (PACK_DIR / doc["draft_path"]).read_text(encoding="utf-8")
            self.assertIsNone(sha256_re.search(text), f"Fabricated SHA-256 in {doc['id']}")
            self.assertIsNone(ga4_re.search(text), f"Fabricated GA4 ID in {doc['id']}")
            self.assertIsNone(email_re.search(text), f"Hardcoded email in {doc['id']}")
            tokens = placeholder_re.findall(text)
            self.assertGreater(len(tokens), 0, f"Expected explicit placeholders in {doc['id']}")
            for tok in tokens:
                self.assertRegex(tok, valid_token_re, f"Invalid placeholder token {tok} in {doc['id']}")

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
            "notice_930_resumed",
            "new_gates_or_denominators",
        ):
            self.assertFalse(gov[key], f"Governance flag {key} must be False")


if __name__ == "__main__":
    unittest.main()
