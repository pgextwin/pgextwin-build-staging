import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "website-docs-hub-manifest.json"


class TestCleanWebsiteDocsHubPack(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_manifest_completes_68_of_68_required_docs(self) -> None:
        self.assertEqual(self.manifest["pack_id"], "clean-website-docs-hub-pack-v1")
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        self.assertEqual(self.manifest["required_docs_before"], 66)
        self.assertEqual(self.manifest["required_docs_after"], 68)
        self.assertEqual(self.manifest["required_docs_denominator"], 68)
        self.assertEqual(self.manifest["required_themes_total"], 34)
        self.assertEqual(self.manifest["ready_public_docs_increment"], 2)
        self.assertEqual(len(self.manifest["documents"]), 1)
        self.assertEqual(len(self.manifest["required_34_themes_index"]), 34)
        pub = self.manifest["publication_metadata"]
        for key in ("site_base_url", "published_at", "cli_release_tag", "contact_email"):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_docs_hub_en_ja_exist_and_h2_parity_matches(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        doc = self.manifest["documents"][0]
        en_path = PACK_DIR / doc["en_path"]
        ja_path = PACK_DIR / doc["ja_path"]
        self.assertTrue(en_path.is_file(), f"Missing EN draft: {en_path}")
        self.assertTrue(ja_path.is_file(), f"Missing JA draft: {ja_path}")
        en_text = en_path.read_text(encoding="utf-8")
        ja_text = ja_path.read_text(encoding="utf-8")
        self.assertGreater(len(en_text), 1000)
        self.assertGreater(len(ja_text), 1000)
        en_h2 = len(h2_pattern.findall(en_text))
        ja_h2 = len(h2_pattern.findall(ja_text))
        self.assertEqual(en_h2, 6)
        self.assertEqual(en_h2, ja_h2)

    def test_no_fabricated_urls_emails_or_unsupported_cli_commands(self) -> None:
        forbidden_patterns = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
            re.compile(r"\bpgextwin\s+(install|uninstall|upgrade|init|config)\b"),
        ]
        doc = self.manifest["documents"][0]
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
            "pgextwin --version",
            "pgextwin.catalog.feed/v1",
        ]
        doc = self.manifest["documents"][0]
        for key in ("en_path", "ja_path"):
            text = (PACK_DIR / doc[key]).read_text(encoding="utf-8")
            for token in required_tokens:
                self.assertIn(token, text, f"Missing '{token}' in {doc[key]}")

    def test_all_34_required_themes_referenced_in_en_and_ja_hubs(self) -> None:
        doc = self.manifest["documents"][0]
        en_text = (PACK_DIR / doc["en_path"]).read_text(encoding="utf-8")
        ja_text = (PACK_DIR / doc["ja_path"]).read_text(encoding="utf-8")
        for entry in self.manifest["required_34_themes_index"]:
            self.assertIn(
                entry["en_file"],
                en_text,
                f"EN Docs Hub missing theme #{entry['index']} ({entry['en_file']})",
            )
            self.assertIn(
                entry["ja_file"],
                ja_text,
                f"JA Docs Hub missing theme #{entry['index']} ({entry['ja_file']})",
            )


if __name__ == "__main__":
    unittest.main()
