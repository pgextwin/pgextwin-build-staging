import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INDEX_PATH = PACK_DIR / "preapply-batch04-apply-index.json"
SKELETON_PATH = PACK_DIR / "required-68-docs-apply-manifest-skeleton.json"
FACT_TABLE_PATH = PACK_DIR / "FACT-VERIFICATION-AND-DEDUP.md"


class TestCleanDocsPreapplyBatch04(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        cls.skeleton = json.loads(SKELETON_PATH.read_text(encoding="utf-8"))
        cls.fact_table_text = FACT_TABLE_PATH.read_text(encoding="utf-8")

    def test_apply_index_structure_and_progress_24_of_68(self) -> None:
        self.assertEqual(
            self.index["pack_id"],
            "clean-docs-preapply-batch04-coc-templates-v1",
        )
        self.assertEqual(self.index["batch_number"], 4)
        self.assertEqual(self.index["phase_b_status"], "0/2")
        self.assertEqual(self.index["preapply_docs_before"], 18)
        self.assertEqual(self.index["preapply_docs_after"], 24)
        self.assertEqual(self.index["preapply_docs_denominator"], 68)
        self.assertEqual(self.index["preapply_docs_increment"], 6)
        self.assertEqual(self.index["previous_batch_prs"], ["#1375", "#1378", "#1380"])
        self.assertEqual(len(self.index["apply_index"]), 6)
        for entry in self.index["apply_index"]:
            self.assertEqual(entry["preapply_status"], "ready_for_apply")
            self.assertIsNone(entry["target_web_slug"])
        pub = self.index["publication_metadata"]
        for key in ("site_base_url", "published_at", "cli_release_tag", "conduct_contact_email"):
            self.assertIsNone(pub[key], f"Expected {key} to remain null")

    def test_required_68_docs_apply_manifest_skeleton_v3_integrity(self) -> None:
        self.assertEqual(self.skeleton["manifest_id"], "required-68-docs-apply-manifest-skeleton-v3")
        self.assertEqual(self.skeleton["total_themes"], 34)
        self.assertEqual(self.skeleton["total_documents"], 68)
        self.assertEqual(self.skeleton["preapply_completed_documents"], 24)
        self.assertEqual(self.skeleton["preapply_pending_documents"], 44)
        themes = self.skeleton["themes"]
        self.assertEqual(len(themes), 34)
        self.assertEqual(sum(t["doc_count"] for t in themes), 68)
        b1 = sum(t["doc_count"] for t in themes if t["status"] == "completed_in_batch01")
        b2 = sum(t["doc_count"] for t in themes if t["status"] == "completed_in_batch02")
        b3 = sum(t["doc_count"] for t in themes if t["status"] == "completed_in_batch03")
        b4 = sum(t["doc_count"] for t in themes if t["status"] == "ready_for_apply_in_batch04")
        pending = sum(t["doc_count"] for t in themes if t["status"] == "pending_preapply")
        self.assertEqual((b1, b2, b3, b4, pending), (6, 6, 6, 6, 44))

    def test_all_6_polished_drafts_exist_and_h2_parity_matches(self) -> None:
        h2_pattern = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {e["doc_id"]: e for e in self.index["apply_index"]}
        pairs = [
            ("code-of-conduct-en", "code-of-conduct-ja"),
            ("issue-templates-en", "issue-templates-ja"),
            ("pr-template-en", "pr-template-ja"),
        ]
        for en_id, ja_id in pairs:
            en_path = PACK_DIR / by_id[en_id]["polished_path"]
            ja_path = PACK_DIR / by_id[ja_id]["polished_path"]
            self.assertTrue(en_path.is_file(), f"Missing {en_path}")
            self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
            en_text = en_path.read_text(encoding="utf-8")
            ja_text = ja_path.read_text(encoding="utf-8")
            self.assertGreater(len(en_text), 700)
            self.assertGreater(len(ja_text), 700)
            self.assertEqual(
                len(h2_pattern.findall(en_text)),
                len(h2_pattern.findall(ja_text)),
                f"H2 mismatch between {en_id} and {ja_id}",
            )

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
            "code-of-conduct-en": ["CODE_OF_CONDUCT_ja.md", "issue-templates-en.md", "PULL_REQUEST_TEMPLATE_en.md", "docs-hub-en.md", "SECURITY.md"],
            "code-of-conduct-ja": ["CODE_OF_CONDUCT.md", "issue-templates-ja.md", "PULL_REQUEST_TEMPLATE_ja.md", "docs-hub-ja.md", "SECURITY_ja.md"],
            "issue-templates-en": ["issue-templates-ja.md", "CODE_OF_CONDUCT.md", "PULL_REQUEST_TEMPLATE_en.md", "docs-hub-en.md", "SECURITY.md", "troubleshooting-en.md"],
            "issue-templates-ja": ["issue-templates-en.md", "CODE_OF_CONDUCT_ja.md", "PULL_REQUEST_TEMPLATE_ja.md", "docs-hub-ja.md", "SECURITY_ja.md", "troubleshooting-ja.md"],
            "pr-template-en": ["PULL_REQUEST_TEMPLATE_ja.md", "CODE_OF_CONDUCT.md", "issue-templates-en.md", "docs-hub-en.md", "CONTRIBUTING.md", "SECURITY.md"],
            "pr-template-ja": ["PULL_REQUEST_TEMPLATE_en.md", "CODE_OF_CONDUCT_ja.md", "issue-templates-ja.md", "docs-hub-ja.md", "CONTRIBUTING_ja.md", "SECURITY_ja.md"],
        }
        for doc_id, tokens in expected_links.items():
            text = (PACK_DIR / by_id[doc_id]["polished_path"]).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"Missing link token '{token}' in {doc_id}")

    def test_fact_verification_and_dedup_table_covers_all_6_docs(self) -> None:
        for entry in self.index["apply_index"]:
            self.assertIn(entry["doc_id"], self.fact_table_text)
        for pr_ref in ("#1321", "#1374", "#1375", "#1378", "#1380"):
            self.assertIn(pr_ref, self.fact_table_text)


if __name__ == "__main__":
    unittest.main()
