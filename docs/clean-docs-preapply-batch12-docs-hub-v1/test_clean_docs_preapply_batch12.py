import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INDEX_PATH = PACK_DIR / "preapply-batch12-apply-index.json"
SKELETON_PATH = PACK_DIR / "required-68-docs-apply-manifest-skeleton.json"
FACT_TABLE_PATH = PACK_DIR / "FACT-VERIFICATION-AND-DEDUP.md"


class TestCleanDocsPreapplyBatch12(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        cls.skeleton = json.loads(SKELETON_PATH.read_text(encoding="utf-8"))
        cls.fact_table_text = FACT_TABLE_PATH.read_text(encoding="utf-8")

    def test_apply_index_structure_and_progress_68_of_68(self) -> None:
        self.assertEqual(
            self.index["pack_id"],
            "clean-docs-preapply-batch12-docs-hub-v1",
        )
        self.assertEqual(self.index["batch_number"], 12)
        self.assertEqual(self.index["phase_b_status"], "0/2")
        self.assertEqual(self.index["preapply_docs_before"], 66)
        self.assertEqual(self.index["preapply_docs_after"], 68)
        self.assertEqual(self.index["preapply_docs_denominator"], 68)
        self.assertEqual(self.index["preapply_docs_increment"], 2)
        self.assertEqual(
            self.index["previous_batch_prs"],
            [
                "#1375",
                "#1378",
                "#1380",
                "#1382",
                "#1385",
                "#1386",
                "#1387",
                "#1389",
                "#1391",
                "#1392",
                "#1393",
            ],
        )
        self.assertEqual(len(self.index["apply_index"]), 2)
        for entry in self.index["apply_index"]:
            self.assertEqual(entry["source_pr"], "#1374")
            self.assertEqual(entry["preapply_status"], "ready_for_apply")
            self.assertIsNone(entry["target_web_slug"])
        pub = self.index["publication_metadata"]
        for key in (
            "site_base_url",
            "cli_release_tag",
            "review_date",
            "published_at",
            "contact_email",
        ):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_required_68_docs_apply_manifest_skeleton_v11_integrity(self) -> None:
        self.assertEqual(
            self.skeleton["manifest_id"],
            "required-68-docs-apply-manifest-skeleton-v11",
        )
        self.assertEqual(
            self.skeleton["supersedes"],
            "required-68-docs-apply-manifest-skeleton-v10 (#1393)",
        )
        self.assertEqual(self.skeleton["total_themes"], 34)
        self.assertEqual(self.skeleton["total_documents"], 68)
        self.assertEqual(self.skeleton["preapply_completed_documents"], 68)
        self.assertEqual(self.skeleton["preapply_pending_documents"], 0)
        themes = self.skeleton["themes"]
        self.assertEqual(len(themes), 34)
        self.assertEqual([t["theme_index"] for t in themes], list(range(1, 35)))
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
                "completed_in_batch11",
                "ready_for_apply_in_batch12",
                "pending_preapply",
            )
        )
        self.assertEqual(counts, (6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 2, 0))

    def test_both_polished_drafts_exist_clean_utf8_and_h2_parity(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        en_path = PACK_DIR / by_id["docs-hub-en"]["polished_path"]
        ja_path = PACK_DIR / by_id["docs-hub-ja"]["polished_path"]
        self.assertTrue(en_path.is_file(), f"Missing {en_path}")
        self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
        en_text = en_path.read_text(encoding="utf-8")
        ja_text = ja_path.read_text(encoding="utf-8")
        self.assertNotIn("\ufffd", en_text, "Replacement char found in docs-hub-en")
        self.assertNotIn("\ufffd", ja_text, "Replacement char found in docs-hub-ja")
        self.assertGreater(len(en_text), 1500)
        self.assertGreater(len(ja_text), 1500)
        en_h2 = len(h2_pattern.findall(en_text))
        ja_h2 = len(h2_pattern.findall(ja_text))
        self.assertEqual(en_h2, 6)
        self.assertEqual(en_h2, ja_h2)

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
            for cmd in ("pgextwin --version", "pgextwin list", "pgextwin download", "pgextwin verify", "pgextwin download --help"):
                self.assertIn(cmd, text)

    def test_no_fabricated_urls_emails_or_ungrounded_url_placeholders(self) -> None:
        forbidden = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        ]
        for entry in self.index["apply_index"]:
            text = (PACK_DIR / entry["polished_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden pattern {pattern.pattern} found in {entry['doc_id']}",
                )

    def test_cross_links_all_34_themes_and_en_ja_bilingual_links_present(self) -> None:
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        en_text = (PACK_DIR / by_id["docs-hub-en"]["polished_path"]).read_text(encoding="utf-8")
        ja_text = (PACK_DIR / by_id["docs-hub-ja"]["polished_path"]).read_text(encoding="utf-8")

        en_expected = [
            "docs-hub-ja.md",
            "website-copy-en.md",
            "getting-started-en.md",
            "quickstart-en.md",
            "install-en.md",
            "download-en.md",
            "verify-en.md",
            "upgrade-uninstall-en.md",
            "faq-en.md",
            "troubleshooting-en.md",
            "cli-quick-reference-en.md",
            "cli-reference-en.md",
            "reference-catalog-feed-en.md",
            "api-json-automation-en.md",
            "concepts-en.md",
            "architecture-overview-en.md",
            "glossary-en.md",
            "use-cases-en.md",
            "examples-en.md",
            "recipes-en.md",
            "README.md",
            "release-notes-en-ja.md",
            "CHANGELOG_en.md",
            "VERSIONING_en.md",
            "DEPRECATION_en.md",
            "CONTRIBUTING.md",
            "SECURITY.md",
            "SUPPORT.md",
            "CODE_OF_CONDUCT.md",
            "bug_report_en.md",
            "PULL_REQUEST_TEMPLATE_en.md",
            "privacy-en.md",
            "terms-en.md",
            "accessibility-en.md",
        ]
        ja_expected = [
            "docs-hub-en.md",
            "website-copy-ja.md",
            "getting-started-ja.md",
            "quickstart-ja.md",
            "install-ja.md",
            "download-ja.md",
            "verify-ja.md",
            "upgrade-uninstall-ja.md",
            "faq-ja.md",
            "troubleshooting-ja.md",
            "cli-quick-reference-ja.md",
            "cli-reference-ja.md",
            "reference-catalog-feed-ja.md",
            "api-json-automation-ja.md",
            "concepts-ja.md",
            "architecture-overview-ja.md",
            "glossary-ja.md",
            "use-cases-ja.md",
            "examples-ja.md",
            "recipes-ja.md",
            "README_ja.md",
            "release-notes-en-ja.md",
            "CHANGELOG_ja.md",
            "VERSIONING_ja.md",
            "DEPRECATION_ja.md",
            "CONTRIBUTING_ja.md",
            "SECURITY_ja.md",
            "SUPPORT_ja.md",
            "CODE_OF_CONDUCT_ja.md",
            "bug_report_ja.md",
            "PULL_REQUEST_TEMPLATE_ja.md",
            "privacy-ja.md",
            "terms-ja.md",
            "accessibility-ja.md",
        ]
        for token in en_expected:
            self.assertIn(token, en_text, f"Missing '{token}' in docs-hub-en")
        for token in ja_expected:
            self.assertIn(token, ja_text, f"Missing '{token}' in docs-hub-ja")
        for pr_ref in ("#1375", "#1378", "#1380", "#1382", "#1385", "#1386", "#1387", "#1389", "#1391", "#1392", "#1393", "#1374"):
            self.assertIn(pr_ref, en_text, f"Missing PR '{pr_ref}' in docs-hub-en")
            self.assertIn(pr_ref, ja_text, f"Missing PR '{pr_ref}' in docs-hub-ja")

    def test_fact_verification_and_dedup_table_covers_both_docs_and_all_batches(self) -> None:
        for entry in self.index["apply_index"]:
            self.assertIn(entry["doc_id"], self.fact_table_text)
        for pr_ref in (
            "#1374",
            "#1375",
            "#1378",
            "#1380",
            "#1382",
            "#1385",
            "#1386",
            "#1387",
            "#1389",
            "#1391",
            "#1392",
            "#1393",
        ):
            self.assertIn(pr_ref, self.fact_table_text)


if __name__ == "__main__":
    unittest.main()
