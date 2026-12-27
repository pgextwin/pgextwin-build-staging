import json
import pathlib
import re
import unittest

PACK_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-apply-prep-batch12-manifest.json"
MAPPING_PATH = PACK_DIR / "APPLY-PATH-MAPPING-AND-PLACEHOLDERS.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
FORBIDDEN_URL_RE = re.compile(r"https?://", re.IGNORECASE)
FORBIDDEN_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
STAGING_PR_RE = re.compile(r"#1[1-4]\d{2}\b")
FORBIDDEN_STRINGS = [
    "pgextwin-build-staging",
    "build-clean-candidate",
    "catalog-clean-candidate",
    "Pre-application polished draft",
    "適用前整備済みドラフト",
    "Phase B",
    "Source Draft",
    "出典ドラフト",
    "tools/registry-v1/README.md",
    "Draft PR",
    "Pre-Apply PR",
    "元ドラフト PR",
    "適用前整備 PR",
]


class TestCleanDocsApplyPrepBatch12(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.docs = cls.manifest["documents"]

    def test_both_docs_hub_files_exist_clean_utf8_and_h2_parity(self):
        self.assertEqual(len(self.docs), 2)
        h2_counts = {}
        for doc in self.docs:
            p = PACK_DIR / doc["staged_path"]
            self.assertTrue(p.is_file(), f"Missing staged file: {p}")
            text = p.read_text(encoding="utf-8")
            self.assertNotIn("\ufffd", text, f"UTF-8 replacement char found in {p}")
            h2_count = len(re.findall(r"^## ", text, flags=re.MULTILINE))
            self.assertEqual(h2_count, 6, f"Expected 6 H2 headings in {p}")
            h2_counts[doc["lang"]] = h2_count
            for idx in range(1, 35):
                self.assertRegex(
                    text,
                    rf"(?m)^\| {idx} \|",
                    f"Missing theme row {idx} in {p}",
                )
        self.assertEqual(h2_counts["en"], h2_counts["ja"])

    def test_manifest_structure_and_progress_66_to_68_of_68(self):
        self.assertEqual(self.manifest["batch_number"], 12)
        self.assertEqual(self.manifest["phase_b_status"], "0/2")
        prog = self.manifest["apply_prep_progress"]
        self.assertEqual(prog["before"], 66)
        self.assertEqual(prog["after"], 68)
        self.assertEqual(prog["increment"], 2)
        self.assertEqual(prog["denominator"], 68)
        self.assertEqual(prog["remaining_prep_docs"], 0)
        actual = self.manifest["clean_repo_applied_actual"]
        self.assertEqual(actual["count"], 0)
        self.assertEqual(actual["denominator"], 68)
        self.assertEqual(
            [d["theme_index"] for d in self.docs],
            [34, 34],
        )
        self.assertEqual(len(self.manifest["sources"]["previous_clean_apply_prep_prs"]), 11)
        for doc in self.docs:
            self.assertEqual(doc["target_repos"], ["pgextwin/catalog-clean-candidate"])
            self.assertTrue(doc["target_apply_path"].endswith("/docs/index.md"))

    def test_placeholder_inventory_exact_1_to_1_match_and_all_null(self):
        manifest_placeholders = {
            item["token"]: item for item in self.manifest["placeholders"]
        }
        self.assertEqual(
            set(manifest_placeholders.keys()),
            {
                "{{SITE_BASE_URL}}",
                "{{CLI_RELEASE_TAG}}",
                "{{REVIEW_DATE}}",
            },
        )
        for token, item in manifest_placeholders.items():
            self.assertIsNone(item["value"], f"{token} must be null")
            self.assertEqual(item["status"], "undetermined")

        observed_usage = {}
        for doc in self.docs:
            text = (PACK_DIR / doc["staged_path"]).read_text(encoding="utf-8")
            found = set(PLACEHOLDER_RE.findall(text))
            self.assertEqual(
                found,
                set(doc["placeholders"]),
                f"Doc placeholder mismatch for {doc['doc_id']}",
            )
            for tok in found:
                observed_usage.setdefault(tok, set()).add(doc["doc_id"])

        self.assertEqual(set(observed_usage.keys()), set(manifest_placeholders.keys()))
        for tok, doc_ids in observed_usage.items():
            self.assertEqual(
                doc_ids,
                set(manifest_placeholders[tok]["used_in"]),
                f"used_in mismatch for {tok}",
            )

    def test_no_staging_pr_references_or_rehearsal_banners_in_clean_files(self):
        for doc in self.docs:
            text = (PACK_DIR / doc["staged_path"]).read_text(encoding="utf-8")
            self.assertIsNone(
                STAGING_PR_RE.search(text),
                f"Staging PR reference leaked into {doc['doc_id']}",
            )
            for forbidden in FORBIDDEN_STRINGS:
                self.assertNotIn(
                    forbidden,
                    text,
                    f"Forbidden staging string '{forbidden}' in {doc['doc_id']}",
                )

    def test_no_fabricated_urls_or_emails(self):
        for doc in self.docs:
            text = (PACK_DIR / doc["staged_path"]).read_text(encoding="utf-8")
            self.assertIsNone(
                FORBIDDEN_URL_RE.search(text),
                f"Hardcoded URL found in {doc['doc_id']}",
            )
            self.assertIsNone(
                FORBIDDEN_EMAIL_RE.search(text),
                f"Hardcoded email found in {doc['doc_id']}",
            )

    def test_cli_1_0_contract_alignment(self):
        for doc in self.docs:
            text = (PACK_DIR / doc["staged_path"]).read_text(encoding="utf-8")
            for token in [
                "pgextwin.catalog.feed/v1",
                "pgextwin --version",
                "pgextwin list",
                "pgextwin download",
                "pgextwin verify",
                "pgextwin COMMAND --help",
                "PGEXTWIN_*",
                "central",
                "external",
                "standalone",
                "extensions",
                "spatial",
                "tools",
                "drivers",
            ]:
                self.assertIn(token, text, f"Missing CLI 1.0 token '{token}' in {doc['doc_id']}")

    def test_mapping_doc_and_relative_links_integrity(self):
        mapping_text = MAPPING_PATH.read_text(encoding="utf-8")
        for doc in self.docs:
            self.assertIn(doc["target_apply_path"], mapping_text)
            self.assertIn(doc["doc_id"], mapping_text)
        for item in self.manifest["placeholders"]:
            self.assertIn(item["token"], mapping_text)
        for pr in self.manifest["sources"]["previous_clean_apply_prep_prs"]:
            self.assertIn(pr, mapping_text)

        staged_root = PACK_DIR / "files/catalog-clean-candidate"
        for doc in self.docs:
            p = PACK_DIR / doc["staged_path"]
            text = p.read_text(encoding="utf-8")
            other_lang = "ja" if doc["lang"] == "en" else "en"
            expected_pair = f"../../{other_lang}/docs/index.md"
            self.assertIn(expected_pair, text, f"Missing bilingual link {expected_pair} in {p}")
            resolved = (p.parent / expected_pair).resolve()
            self.assertTrue(resolved.is_file(), f"Bilingual link target does not exist: {resolved}")
            self.assertTrue(str(resolved).startswith(str(staged_root.resolve())))


if __name__ == "__main__":
    unittest.main()
