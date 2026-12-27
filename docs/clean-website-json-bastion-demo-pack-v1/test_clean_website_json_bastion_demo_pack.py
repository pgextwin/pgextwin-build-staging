import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-json-bastion-demo-manifest.json"


class TestCleanWebsiteJsonBastionDemoPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_structure_and_null_publication_fields(self) -> None:
        self.assertEqual(self.manifest["pack_id"], "clean-website-json-bastion-demo-pack-v1")
        self.assertEqual(self.manifest["series_part"], 45)
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        self.assertEqual(self.manifest["ready_public_docs_increment"], 6)
        self.assertEqual(len(self.manifest["documents"]), 3)
        pub = self.manifest["publication_metadata"]
        for key in ("site_base_url", "published_at", "cli_release_tag", "contact_email"):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_all_drafts_exist_and_h2_parity_matches(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        for doc in self.manifest["documents"]:
            en_path = PACK_DIR / doc["en_path"]
            ja_path = PACK_DIR / doc["ja_path"]
            self.assertTrue(en_path.is_file(), f"Missing EN draft: {en_path}")
            self.assertTrue(ja_path.is_file(), f"Missing JA draft: {ja_path}")
            en_text = en_path.read_text(encoding="utf-8")
            ja_text = ja_path.read_text(encoding="utf-8")
            self.assertGreater(len(en_text), 500)
            self.assertGreater(len(ja_text), 500)
            en_h2 = len(h2_pattern.findall(en_text))
            ja_h2 = len(h2_pattern.findall(ja_text))
            self.assertGreaterEqual(en_h2, 5)
            self.assertEqual(en_h2, ja_h2, f"H2 mismatch for {doc['theme_id']}")

    def test_no_fabricated_urls_emails_or_unsupported_cli_commands(self) -> None:
        forbidden_patterns = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
            re.compile(r"\bpgextwin\s+(install|uninstall|upgrade|init|config)\b"),
        ]
        for doc in self.manifest["documents"]:
            for key in ("en_path", "ja_path"):
                text = (PACK_DIR / doc[key]).read_text(encoding="utf-8")
                for pattern in forbidden_patterns:
                    self.assertIsNone(
                        pattern.search(text),
                        f"Forbidden pattern {pattern.pattern} found in {doc[key]}",
                    )

    def test_verified_cli_contract_tokens_present(self) -> None:
        required_tokens = [
            "pgextwin list",
            "pgextwin download",
            "pgextwin verify",
            "pgextwin.catalog.feed/v1",
        ]
        for doc in self.manifest["documents"]:
            for key in ("en_path", "ja_path"):
                text = (PACK_DIR / doc[key]).read_text(encoding="utf-8")
                for token in required_tokens:
                    self.assertIn(token, text, f"Missing '{token}' in {doc[key]}")

    def test_theme_switches_record_accurate_overlap_status(self) -> None:
        switches = self.manifest["theme_switches"]
        self.assertEqual(len(switches), 3)
        switched_items = [item for item in switches if item["switched"]]
        kept_items = [item for item in switches if not item["switched"]]
        self.assertEqual(len(switched_items), 2)
        self.assertEqual(len(kept_items), 1)
        recorded_prs = set()
        for item in switched_items:
            recorded_prs.update(item["overlap_prs"])
        for expected_pr in ("#1338", "#1365", "#1353", "#1332"):
            self.assertIn(expected_pr, recorded_prs)
        self.assertEqual(
            kept_items[0]["adopted_theme"],
            "Conference Booth & Demo Station Operations Guide",
        )


if __name__ == "__main__":
    unittest.main()
