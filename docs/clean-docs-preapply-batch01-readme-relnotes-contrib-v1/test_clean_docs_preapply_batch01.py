import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INDEX_PATH = PACK_DIR / "preapply-batch01-apply-index.json"
FACT_TABLE_PATH = PACK_DIR / "FACT-VERIFICATION-AND-DEDUP.md"


class TestCleanDocsPreapplyBatch01(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        cls.fact_table_text = FACT_TABLE_PATH.read_text(encoding="utf-8")

    def test_apply_index_structure_and_progress_6_of_68(self) -> None:
        self.assertEqual(
            self.index["pack_id"],
            "clean-docs-preapply-batch01-readme-relnotes-contrib-v1",
        )
        self.assertEqual(self.index["batch_number"], 1)
        self.assertEqual(self.index["phase_b_status"], "0/2")
        self.assertEqual(self.index["preapply_docs_before"], 0)
        self.assertEqual(self.index["preapply_docs_after"], 6)
        self.assertEqual(self.index["preapply_docs_denominator"], 68)
        self.assertEqual(self.index["preapply_docs_increment"], 6)
        self.assertEqual(len(self.index["apply_index"]), 6)
        for entry in self.index["apply_index"]:
            self.assertEqual(entry["preapply_status"], "ready_for_apply")
            self.assertIsNone(entry["target_web_slug"])
        pub = self.index["publication_metadata"]
        for key in ("site_base_url", "published_at", "cli_release_tag", "release_tag", "contact_email"):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_all_6_polished_drafts_exist_and_h2_parity_matches(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        pairs = [
            ("readme-en", "readme-ja"),
            ("release-notes-en", "release-notes-ja"),
            ("contributing-en", "contributing-ja"),
        ]
        for en_id, ja_id in pairs:
            en_path = PACK_DIR / by_id[en_id]["polished_path"]
            ja_path = PACK_DIR / by_id[ja_id]["polished_path"]
            self.assertTrue(en_path.is_file(), f"Missing {en_path}")
            self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
            en_text = en_path.read_text(encoding="utf-8")
            ja_text = ja_path.read_text(encoding="utf-8")
            self.assertGreater(len(en_text), 800)
            self.assertGreater(len(ja_text), 800)
            self.assertEqual(
                len(h2_pattern.findall(en_text)),
                len(h2_pattern.findall(ja_text)),
                f"H2 mismatch between {en_id} and {ja_id}",
            )

    def test_cli_1_0_correction_no_unsupported_install_subcommand(self) -> None:
        forbidden = [
            re.compile(r"\bpgextwin\s+(install|uninstall|upgrade|init|config)\b"),
            re.compile(r"`install`"),
        ]
        for entry in self.index["apply_index"]:
            text = (PACK_DIR / entry["polished_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Unsupported CLI token {pattern.pattern} found in {entry['doc_id']}",
                )
            self.assertIn("pgextwin.catalog.feed/v1", text)

    def test_no_fabricated_urls_or_emails_in_polished_drafts(self) -> None:
        forbidden = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        ]
        for entry in self.index["apply_index"]:
            text = (PACK_DIR / entry["polished_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden URL/email pattern {pattern.pattern} found in {entry['doc_id']}",
                )

    def test_cross_links_and_en_ja_bilingual_links_present(self) -> None:
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        expected_links = {
            "readme-en": ["README_ja.md", "release-notes-en.md", "CONTRIBUTING.md", "docs-hub-en.md"],
            "readme-ja": ["README.md", "release-notes-ja.md", "CONTRIBUTING_ja.md", "docs-hub-ja.md"],
            "release-notes-en": ["release-notes-ja.md", "README.md", "CONTRIBUTING.md", "docs-hub-en.md"],
            "release-notes-ja": ["release-notes-en.md", "README_ja.md", "CONTRIBUTING_ja.md", "docs-hub-ja.md"],
            "contributing-en": ["CONTRIBUTING_ja.md", "README.md", "release-notes-en.md", "docs-hub-en.md"],
            "contributing-ja": ["CONTRIBUTING.md", "README_ja.md", "release-notes-ja.md", "docs-hub-ja.md"],
        }
        for doc_id, tokens in expected_links.items():
            text = (PACK_DIR / by_id[doc_id]["polished_path"]).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"Missing link token '{token}' in {doc_id}")

    def test_fact_verification_and_dedup_table_covers_all_6_docs(self) -> None:
        for entry in self.index["apply_index"]:
            self.assertIn(entry["doc_id"], self.fact_table_text)
        for pr_ref in ("#1312", "#1317", "#1321", "#1324", "#1326", "#1340", "#1374"):
            self.assertIn(pr_ref, self.fact_table_text)


if __name__ == "__main__":
    unittest.main()
