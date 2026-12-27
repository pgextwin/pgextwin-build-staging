import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INDEX_PATH = PACK_DIR / "preapply-batch11-apply-index.json"
SKELETON_PATH = PACK_DIR / "required-68-docs-apply-manifest-skeleton.json"
FACT_TABLE_PATH = PACK_DIR / "FACT-VERIFICATION-AND-DEDUP.md"


class TestCleanDocsPreapplyBatch11(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        cls.skeleton = json.loads(SKELETON_PATH.read_text(encoding="utf-8"))
        cls.fact_table_text = FACT_TABLE_PATH.read_text(encoding="utf-8")

    def test_apply_index_structure_and_progress_66_of_68(self) -> None:
        self.assertEqual(
            self.index["pack_id"],
            "clean-docs-preapply-batch11-feed-json-cliref-v1",
        )
        self.assertEqual(self.index["batch_number"], 11)
        self.assertEqual(self.index["phase_b_status"], "0/2")
        self.assertEqual(self.index["preapply_docs_before"], 60)
        self.assertEqual(self.index["preapply_docs_after"], 66)
        self.assertEqual(self.index["preapply_docs_denominator"], 68)
        self.assertEqual(self.index["preapply_docs_increment"], 6)
        self.assertEqual(
            self.index["previous_batch_prs"],
            ["#1375", "#1378", "#1380", "#1382", "#1385", "#1386", "#1387", "#1389", "#1391", "#1392"],
        )
        self.assertEqual(len(self.index["apply_index"]), 6)
        for entry in self.index["apply_index"]:
            self.assertEqual(entry["preapply_status"], "ready_for_apply")
            self.assertIsNone(entry["target_web_slug"])
        pub = self.index["publication_metadata"]
        for key in (
            "site_base_url",
            "cli_release_version",
            "signed_feed_endpoint_url",
            "json_schema_url",
            "exit_code_spec_url",
        ):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_required_68_docs_apply_manifest_skeleton_v10_integrity(self) -> None:
        self.assertEqual(
            self.skeleton["manifest_id"],
            "required-68-docs-apply-manifest-skeleton-v10",
        )
        self.assertEqual(self.skeleton["total_themes"], 34)
        self.assertEqual(self.skeleton["total_documents"], 68)
        self.assertEqual(self.skeleton["preapply_completed_documents"], 66)
        self.assertEqual(self.skeleton["preapply_pending_documents"], 2)
        themes = self.skeleton["themes"]
        self.assertEqual(len(themes), 34)
        self.assertEqual(sum(t["doc_count"] for t in themes), 68)
        counts = tuple(
            sum(t["doc_count"] for t in themes if t["status"] == status)
            for status in (
                "completed_in_batch01",
                "completed_in_batch02",
                "completed_in_batch03",
                "completed_in_batch04",
                "completed_in_batch05",
                "completed_in_batch06",
                "completed_in_batch07",
                "completed_in_batch08",
                "completed_in_batch09",
                "completed_in_batch10",
                "ready_for_apply_in_batch11",
                "pending_preapply",
            )
        )
        self.assertEqual(counts, (6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 2))

    def test_all_6_polished_drafts_exist_clean_utf8_and_h2_parity(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        pairs = [
            ("reference-catalog-feed-en", "reference-catalog-feed-ja"),
            ("api-json-automation-en", "api-json-automation-ja"),
            ("cli-reference-en", "cli-reference-ja"),
        ]
        for en_id, ja_id in pairs:
            en_path = PACK_DIR / by_id[en_id]["polished_path"]
            ja_path = PACK_DIR / by_id[ja_id]["polished_path"]
            self.assertTrue(en_path.is_file(), f"Missing {en_path}")
            self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
            en_text = en_path.read_text(encoding="utf-8")
            ja_text = ja_path.read_text(encoding="utf-8")
            self.assertNotIn("\ufffd", en_text, f"Replacement char found in {en_id}")
            self.assertNotIn("\ufffd", ja_text, f"Replacement char found in {ja_id}")
            self.assertGreater(len(en_text), 700)
            self.assertGreater(len(ja_text), 700)
            en_h2 = len(h2_pattern.findall(en_text))
            ja_h2 = len(h2_pattern.findall(ja_text))
            self.assertGreaterEqual(en_h2, 4)
            self.assertEqual(en_h2, ja_h2, f"H2 mismatch between {en_id} and {ja_id}")

    def test_cli_1_0_contract_alignment(self) -> None:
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

    def test_no_fabricated_urls_emails_or_ungrounded_url_placeholders(self) -> None:
        forbidden = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
            re.compile(r"\{\{(WEBSITE_CLI_REFERENCE_|WEBSITE_REFERENCE_|WEBSITE_API_|GETTING_STARTED_URL|DOWNLOAD_GUIDE_URL|VERIFY_GUIDE_URL|FEED_SCHEMA_VERSION)"),
        ]
        for entry in self.index["apply_index"]:
            text = (PACK_DIR / entry["polished_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden pattern {pattern.pattern} found in {entry['doc_id']}",
                )

    def test_cross_links_and_en_ja_bilingual_links_present(self) -> None:
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        expected_links = {
            "reference-catalog-feed-en": ["reference-catalog-feed-ja.md", "api-json-automation-en.md", "cli-reference-en.md", "docs-hub-en.md", "concepts-en.md", "architecture-overview-en.md", "download-en.md", "verify-en.md"],
            "reference-catalog-feed-ja": ["reference-catalog-feed-en.md", "api-json-automation-ja.md", "cli-reference-ja.md", "docs-hub-ja.md", "concepts-ja.md", "architecture-overview-ja.md", "download-ja.md", "verify-ja.md"],
            "api-json-automation-en": ["api-json-automation-ja.md", "reference-catalog-feed-en.md", "cli-reference-en.md", "docs-hub-en.md", "examples-en.md", "recipes-en.md", "download-en.md", "verify-en.md"],
            "api-json-automation-ja": ["api-json-automation-en.md", "reference-catalog-feed-ja.md", "cli-reference-ja.md", "docs-hub-ja.md", "examples-ja.md", "recipes-ja.md", "download-ja.md", "verify-ja.md"],
            "cli-reference-en": ["cli-reference-ja.md", "reference-catalog-feed-en.md", "api-json-automation-en.md", "docs-hub-en.md", "getting-started-en.md", "cli-quick-reference-en.md", "download-en.md", "verify-en.md"],
            "cli-reference-ja": ["cli-reference-en.md", "reference-catalog-feed-ja.md", "api-json-automation-ja.md", "docs-hub-ja.md", "getting-started-ja.md", "cli-quick-reference-ja.md", "download-ja.md", "verify-ja.md"],
        }
        for doc_id, tokens in expected_links.items():
            text = (PACK_DIR / by_id[doc_id]["polished_path"]).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"Missing link token '{token}' in {doc_id}")

    def test_fact_verification_and_dedup_table_covers_all_6_docs(self) -> None:
        for entry in self.index["apply_index"]:
            self.assertIn(entry["doc_id"], self.fact_table_text)
        for pr_ref in ("#1331", "#1374", "#1386", "#1387", "#1389", "#1391", "#1392", "#1345", "#1347", "#1351", "#1369"):
            self.assertIn(pr_ref, self.fact_table_text)


if __name__ == "__main__":
    unittest.main()
