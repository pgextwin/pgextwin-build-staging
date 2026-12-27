#!/usr/bin/env python3
"""Offline verification tests for 68-document placeholder fact-check & finalized direct-input pack."""

from __future__ import annotations

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
LEDGER_PATH = PACK_DIR / "placeholder-factcheck-and-68-doc-status.json"
PARTIAL_VALUES_PATH = PACK_DIR / "resolved-placeholder-values-partial.json"
FINALIZED_14_PATH = PACK_DIR / "finalized-14-docs-rendered-input.json"
README_PATH = PACK_DIR / "README.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)

EXPECTED_DETERMINED = {
    "{{SITE_BASE_URL}}": "https://pgextwin.github.io/catalog",
    "{{BUILD_REPO_URL}}": "https://github.com/pgextwin/build",
    "{{BUILD_ISSUES_URL}}": "https://github.com/pgextwin/build/issues",
    "{{BUILD_RELEASES_URL}}": "https://github.com/pgextwin/build/releases",
    "{{CATALOG_REPO_URL}}": "https://github.com/pgextwin/catalog",
    "{{CATALOG_ISSUES_URL}}": "https://github.com/pgextwin/catalog/issues",
}


class TestCleanDocs68PlaceholderFactcheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.ledger = json.loads(LEDGER_PATH.read_text(encoding="utf-8"))
        cls.partial_values = json.loads(PARTIAL_VALUES_PATH.read_text(encoding="utf-8"))
        cls.finalized_14 = json.loads(FINALIZED_14_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_all_30_placeholders_classified_exactly_once(self) -> None:
        phs = self.ledger["placeholders"]
        self.assertEqual(len(phs), 30)
        tokens = [p["token"] for p in phs]
        self.assertEqual(len(set(tokens)), 30)
        self.assertEqual(set(tokens), set(self.partial_values.keys()))

        det = [p for p in phs if p["classification"] == "determined"]
        und = [p for p in phs if p["classification"] == "undetermined"]
        self.assertEqual(len(det) + len(und), 30)
        self.assertEqual(len(det), 6)
        self.assertEqual(len(und), 24)
        self.assertEqual(self.ledger["placeholder_summary"], {"total": 30, "determined": 6, "undetermined": 24})

    def test_02_determined_values_have_public_evidence_and_match_partial_json(self) -> None:
        det = [p for p in self.ledger["placeholders"] if p["classification"] == "determined"]
        det_map = {p["token"]: p["value"] for p in det}
        self.assertEqual(det_map, EXPECTED_DETERMINED)

        for p in det:
            tok = p["token"]
            val = p["value"]
            self.assertIsInstance(val, str)
            self.assertTrue(val.startswith("https://"))
            self.assertNotRegex(val, PLACEHOLDER_RE)
            self.assertEqual(self.partial_values[tok], val)
            ev = p["evidence"]
            self.assertEqual(ev["verified_on"], "2026-12-27")
            self.assertGreaterEqual(len(ev["sources"]), 1)
            self.assertTrue(ev["verification_method"].strip())

    def test_03_undetermined_values_remain_null_with_reason_and_condition(self) -> None:
        und = [p for p in self.ledger["placeholders"] if p["classification"] == "undetermined"]
        self.assertEqual(len(und), 24)
        for p in und:
            tok = p["token"]
            self.assertIsNone(p["value"], f"{tok} must remain null")
            self.assertIsNone(self.partial_values[tok], f"{tok} must remain null in partial values JSON")
            self.assertTrue(p["reason"].strip())
            self.assertTrue(p["resolution_condition"].strip())

    def test_04_co_resolution_groups_stay_consistent(self) -> None:
        by_tok = {p["token"]: p for p in self.ledger["placeholders"]}
        groups = self.ledger["co_resolution_groups"]
        self.assertEqual(len(groups), 3)
        for gname, gtokens in groups.items():
            classifications = {by_tok[t]["classification"] for t in gtokens}
            values = {self.partial_values[t] for t in gtokens}
            self.assertEqual(len(classifications), 1, f"Split classification in {gname}")
            self.assertEqual(len(values), 1, f"Conflicting values in {gname}")

    def test_05_68_docs_breakdown_and_en_ja_pair_consistency(self) -> None:
        docs = self.ledger["documents"]
        self.assertEqual(len(docs), 68)
        fin = [d for d in docs if d["status"] == "finalized_input_ready"]
        blk = [d for d in docs if d["status"] == "blocked_by_undetermined_placeholders"]
        self.assertEqual(len(fin), 14)
        self.assertEqual(len(blk), 54)

        by_theme = {}
        for d in docs:
            by_theme.setdefault(d["theme_index"], {})[d["lang"]] = d
        self.assertEqual(sorted(by_theme.keys()), list(range(1, 35)))

        for t_idx in range(1, 35):
            en_d = by_theme[t_idx]["en"]
            ja_d = by_theme[t_idx]["ja"]
            self.assertEqual(en_d["status"], ja_d["status"])
            self.assertEqual(en_d["resolved_placeholders"], ja_d["resolved_placeholders"])
            self.assertEqual(en_d["remaining_blockers"], ja_d["remaining_blockers"])
            if en_d["status"] == "finalized_input_ready":
                self.assertEqual(en_d["remaining_blockers"], [])
            else:
                self.assertGreaterEqual(len(en_d["remaining_blockers"]), 1)

    def test_06_finalized_14_docs_zero_placeholders_zero_leaks_and_sha256(self) -> None:
        self.assertEqual(self.finalized_14["finalized_document_count"], 14)
        self.assertEqual(self.finalized_14["finalized_file_count"], 14)
        self.assertEqual(self.finalized_14["finalized_write_slot_count"], 16)
        files = self.finalized_14["files"]
        self.assertEqual(len(files), 14)

        by_theme = {}
        for fid, fentry in files.items():
            content = fentry["content"]
            self.assertEqual(PLACEHOLDER_RE.findall(content), [], f"Leftover placeholder in {fid}")
            self.assertEqual(INTERNAL_LEAK_RE.findall(content), [], f"Internal leak in {fid}")
            self.assertEqual(
                hashlib.sha256(content.encode("utf-8")).hexdigest(),
                fentry["finalized_sha256"],
            )
            self.assertEqual(fentry["remaining_placeholders"], [])
            for tok, val in fentry["substituted_placeholders"].items():
                self.assertEqual(val, EXPECTED_DETERMINED[tok])
                self.assertIn(val, content)
            by_theme.setdefault(fentry["theme_index"], {})[fentry["lang"]] = content

        self.assertEqual(len(by_theme), 7)
        for t_idx, pair in by_theme.items():
            self.assertEqual(set(pair.keys()), {"en", "ja"})
            self.assertEqual(len(pair["en"].splitlines()), len(pair["ja"].splitlines()))

    def test_07_readme_covers_all_30_tokens_and_finalized_themes(self) -> None:
        for tok in self.partial_values:
            self.assertIn(f"`{tok}`", self.readme)
        for d in self.ledger["documents"]:
            if d["status"] == "finalized_input_ready":
                self.assertIn(f"`{d['theme_id']}`", self.readme)

    def test_08_governance_guardrails_and_numerator_integrity(self) -> None:
        ni = self.ledger["numerator_impact"]
        self.assertEqual(ni["finalized_applicable_input_before"], "0/68")
        self.assertEqual(ni["finalized_applicable_input_after"], "14/68")
        self.assertEqual(ni["blocked_documents_remaining"], 54)
        self.assertEqual(ni["clean_repo_applied_actual"], "0/68")
        self.assertFalse(ni["live_public_pages_modified"])
        for k, v in self.ledger["governance"].items():
            self.assertFalse(v, f"Governance guardrail {k} must remain False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
