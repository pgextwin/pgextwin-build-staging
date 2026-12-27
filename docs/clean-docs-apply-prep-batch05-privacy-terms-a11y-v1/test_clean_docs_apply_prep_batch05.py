import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-apply-prep-batch05-manifest.json"
MAPPING_DOC_PATH = PACK_DIR / "APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md"
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TestCleanDocsApplyPrepBatch05(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.mapping_doc = MAPPING_DOC_PATH.read_text(encoding="utf-8")

    def test_manifest_structure_and_progress_24_to_30_of_68(self) -> None:
        self.assertEqual(
            self.manifest["pack_id"],
            "clean-docs-apply-prep-batch05-privacy-terms-a11y-v1",
        )
        self.assertEqual(self.manifest["batch_number"], 5)
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        self.assertEqual(self.manifest["clean_apply_prep_docs_before"], 24)
        self.assertEqual(self.manifest["clean_apply_prep_docs_after"], 30)
        self.assertEqual(self.manifest["clean_apply_docs_denominator"], 68)
        self.assertEqual(self.manifest["clean_apply_prep_docs_increment"], 6)
        self.assertEqual(self.manifest["actual_clean_repo_applied_docs"], 0)
        self.assertEqual(
            self.manifest["previous_apply_prep_prs"],
            ["#1396", "#1398", "#1399", "#1400"],
        )
        self.assertEqual(self.manifest["sources"]["preapply_batch_pr"], "#1385")
        self.assertEqual(self.manifest["sources"]["apply_manifest_v11_pr"], "#1395")
        self.assertEqual(
            self.manifest["clean_repositories"]["build_clean_candidate"]["files_in_this_batch"],
            0,
        )
        self.assertEqual(
            self.manifest["clean_repositories"]["catalog_clean_candidate"]["files_in_this_batch"],
            6,
        )
        self.assertEqual(len(self.manifest["apply_mappings"]), 6)
        self.assertEqual(
            [m["theme_index"] for m in self.manifest["apply_mappings"]],
            [13, 13, 14, 14, 15, 15],
        )

    def test_all_6_apply_ready_files_exist_clean_utf8_and_h2_parity(self) -> None:
        h2_re = re.compile(r"^##\s+", re.MULTILINE)
        by_id = {m["doc_id"]: m for m in self.manifest["apply_mappings"]}
        pairs = [
            ("privacy-en", "privacy-ja", 6),
            ("terms-en", "terms-ja", 5),
            ("accessibility-en", "accessibility-ja", 5),
        ]
        for en_id, ja_id, expected_h2 in pairs:
            en_path = PACK_DIR / by_id[en_id]["staged_path"]
            ja_path = PACK_DIR / by_id[ja_id]["staged_path"]
            self.assertTrue(en_path.is_file(), f"Missing {en_path}")
            self.assertTrue(ja_path.is_file(), f"Missing {ja_path}")
            en_text = en_path.read_text(encoding="utf-8")
            ja_text = ja_path.read_text(encoding="utf-8")
            self.assertNotIn("\ufffd", en_text, f"U+FFFD in {en_id}")
            self.assertNotIn("\ufffd", ja_text, f"U+FFFD in {ja_id}")
            self.assertEqual(len(h2_re.findall(en_text)), expected_h2)
            self.assertEqual(len(h2_re.findall(en_text)), len(h2_re.findall(ja_text)))

    def test_no_staging_pr_references_or_rehearsal_banners_in_clean_files(self) -> None:
        forbidden = [
            re.compile(r"#1[13]\d\d"),
            re.compile(r"Pre-application", re.IGNORECASE),
            re.compile(r"適用前整備"),
            re.compile(r"build-clean-candidate"),
            re.compile(r"catalog-clean-candidate"),
            re.compile(r"Phase B", re.IGNORECASE),
        ]
        for entry in self.manifest["apply_mappings"]:
            text = (PACK_DIR / entry["staged_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Staging artifact '{pattern.pattern}' leaked into {entry['doc_id']}",
                )

    def test_cli_1_0_contract_alignment(self) -> None:
        forbidden = [
            re.compile(r"\bpgextwin\s+(install|uninstall|upgrade|init|config)\b"),
            re.compile(r"`install`"),
        ]
        for entry in self.manifest["apply_mappings"]:
            text = (PACK_DIR / entry["staged_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Unsupported CLI token {pattern.pattern} found in {entry['doc_id']}",
                )
            self.assertIn("pgextwin.catalog.feed/v1", text)

    def test_no_fabricated_urls_or_emails(self) -> None:
        forbidden = [
            re.compile(r"https?://", re.IGNORECASE),
            re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
        ]
        for entry in self.manifest["apply_mappings"]:
            text = (PACK_DIR / entry["staged_path"]).read_text(encoding="utf-8")
            for pattern in forbidden:
                self.assertIsNone(
                    pattern.search(text),
                    f"Forbidden pattern {pattern.pattern} found in {entry['doc_id']}",
                )

    def test_placeholder_inventory_exact_1_to_1_match_and_all_null(self) -> None:
        observed: dict[str, set[str]] = {}
        for entry in self.manifest["apply_mappings"]:
            text = (PACK_DIR / entry["staged_path"]).read_text(encoding="utf-8")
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
        for pr in ("#1385", "#1395", "#1396", "#1398", "#1399", "#1400"):
            self.assertIn(pr, self.mapping_doc)
        for entry in self.manifest["apply_mappings"]:
            self.assertIn(entry["doc_id"], self.mapping_doc)
            self.assertIn(entry["target_path"], self.mapping_doc)
            text = (PACK_DIR / entry["staged_path"]).read_text(encoding="utf-8")
            pair_target = next(
                m["target_path"]
                for m in self.manifest["apply_mappings"]
                if m["doc_id"] == entry["bilingual_pair_id"]
            )
            self.assertIn(pair_target, text)


if __name__ == "__main__":
    unittest.main()
