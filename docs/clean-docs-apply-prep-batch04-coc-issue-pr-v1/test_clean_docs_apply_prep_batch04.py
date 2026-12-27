import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-apply-prep-batch04-manifest.json"
MAPPING_DOC_PATH = PACK_DIR / "APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md"
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TestCleanDocsApplyPrepBatch04(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.mapping_doc = MAPPING_DOC_PATH.read_text(encoding="utf-8")

    def test_manifest_structure_and_progress_18_to_24_of_68(self) -> None:
        self.assertEqual(
            self.manifest["pack_id"],
            "clean-docs-apply-prep-batch04-coc-issue-pr-v1",
        )
        self.assertEqual(self.manifest["batch_number"], 4)
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        self.assertEqual(self.manifest["clean_apply_prep_docs_before"], 18)
        self.assertEqual(self.manifest["clean_apply_prep_docs_after"], 24)
        self.assertEqual(self.manifest["clean_apply_docs_denominator"], 68)
        self.assertEqual(self.manifest["clean_apply_prep_docs_increment"], 6)
        self.assertEqual(self.manifest["actual_clean_repo_applied_docs"], 0)
        self.assertEqual(self.manifest["previous_apply_prep_prs"], ["#1396", "#1398", "#1399"])
        self.assertEqual(self.manifest["sources"]["preapply_batch_pr"], "#1382")
        self.assertEqual(self.manifest["sources"]["apply_manifest_v11_pr"], "#1395")
        self.assertEqual(len(self.manifest["apply_mappings"]), 6)
        self.assertEqual(
            [m["theme_index"] for m in self.manifest["apply_mappings"]],
            [10, 10, 11, 11, 12, 12],
        )

    def test_all_8_apply_ready_files_exist_clean_utf8_and_h2_parity(self) -> None:
        h2_re = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {m["doc_id"]: m for m in self.manifest["apply_mappings"]}
        pairs = [
            ("code-of-conduct-en", "code-of-conduct-ja"),
            ("issue-templates-en", "issue-templates-ja"),
            ("pr-template-en", "pr-template-ja"),
        ]
        for en_id, ja_id in pairs:
            en_paths = by_id[en_id]["staged_paths"]
            ja_paths = by_id[ja_id]["staged_paths"]
            self.assertEqual(len(en_paths), len(ja_paths))
            for en_rel, ja_rel in zip(en_paths, ja_paths):
                en_path = PACK_DIR / en_rel
                ja_path = PACK_DIR / ja_rel
                self.assertTrue(en_path.is_file(), f"Missing {en_path}")
                self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
                en_text = en_path.read_text(encoding="utf-8")
                ja_text = ja_path.read_text(encoding="utf-8")
                self.assertNotIn("\ufffd", en_text, f"U+FFFD in {en_rel}")
                self.assertNotIn("\ufffd", ja_text, f"U+FFFD in {ja_rel}")
                en_h2 = len(h2_re.findall(en_text))
                ja_h2 = len(h2_re.findall(ja_text))
                self.assertGreaterEqual(en_h2, 4)
                self.assertEqual(en_h2, ja_h2, f"H2 mismatch between {en_rel} and {ja_rel}")

    def test_no_staging_pr_references_or_rehearsal_banners_in_clean_files(self) -> None:
        forbidden = [
            re.compile(r"#1[13]\d\d"),
            re.compile(r"Pre-application draft", re.IGNORECASE),
            re.compile(r"適用前整備ドラフト"),
            re.compile(r"build-clean-candidate"),
            re.compile(r"catalog-clean-candidate"),
            re.compile(r"Phase B", re.IGNORECASE),
        ]
        for entry in self.manifest["apply_mappings"]:
            for rel in entry["staged_paths"]:
                text = (PACK_DIR / rel).read_text(encoding="utf-8")
                for pattern in forbidden:
                    self.assertIsNone(
                        pattern.search(text),
                        f"Staging artifact '{pattern.pattern}' leaked into {rel}",
                    )

    def test_cli_1_0_contract_alignment(self) -> None:
        forbidden = [
            re.compile(r"\bpgextwin\s+(install|uninstall|upgrade|init|config)\b"),
            re.compile(r"`install`"),
        ]
        for entry in self.manifest["apply_mappings"]:
            for rel in entry["staged_paths"]:
                text = (PACK_DIR / rel).read_text(encoding="utf-8")
                for pattern in forbidden:
                    self.assertIsNone(
                        pattern.search(text),
                        f"Unsupported CLI token {pattern.pattern} found in {rel}",
                    )
                self.assertIn("pgextwin.catalog.feed/v1", text)

    def test_no_fabricated_urls_or_emails(self) -> None:
        forbidden = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        ]
        for entry in self.manifest["apply_mappings"]:
            for rel in entry["staged_paths"]:
                text = (PACK_DIR / rel).read_text(encoding="utf-8")
                for pattern in forbidden:
                    self.assertIsNone(
                        pattern.search(text),
                        f"Forbidden pattern {pattern.pattern} found in {rel}",
                    )

    def test_placeholder_inventory_exact_1_to_1_match_and_all_null(self) -> None:
        observed: dict[str, set[str]] = {}
        for entry in self.manifest["apply_mappings"]:
            for rel in entry["staged_paths"]:
                text = (PACK_DIR / rel).read_text(encoding="utf-8")
                for token in set(PLACEHOLDER_RE.findall(text)):
                    observed.setdefault(token, set()).add(entry["doc_id"])

        declared = {}
        for item in self.manifest["undetermined_placeholders"]:
            self.assertIsNone(item["value"], f"Placeholder {item['token']} must be null")
            self.assertEqual(item["status"], "undetermined")
            declared[item["token"]] = set(item["used_in"])
            self.assertIn(item["token"], self.mapping_doc)

        self.assertEqual(observed, declared)

    def test_mapping_doc_and_relative_links_integrity(self) -> None:
        for repo in ("pgextwin/build-clean-candidate", "pgextwin/catalog-clean-candidate"):
            self.assertIn(repo, self.mapping_doc)
        for pr in ("#1382", "#1395", "#1396", "#1398", "#1399"):
            self.assertIn(pr, self.mapping_doc)
        by_id = {m["doc_id"]: m for m in self.manifest["apply_mappings"]}
        for entry in self.manifest["apply_mappings"]:
            self.assertIn(entry["doc_id"], self.mapping_doc)
            pair = by_id[entry["bilingual_pair_id"]]
            for rel, pair_target in zip(entry["staged_paths"], pair["target_paths"]):
                text = (PACK_DIR / rel).read_text(encoding="utf-8")
                self.assertIn(Path(pair_target).name, text)


if __name__ == "__main__":
    unittest.main()
