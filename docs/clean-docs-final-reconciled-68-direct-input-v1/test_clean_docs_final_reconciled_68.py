#!/usr/bin/env python3
"""Offline verification tests for final reconciled 68-document clean apply direct-input pack."""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path

import apply_reconciled_68_docs as applicator

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-68-final-reconciled-manifest.json"
BUNDLE_PATH = PACK_DIR / "clean-docs-68-polished-content-bundle.json"
README_PATH = PACK_DIR / "README.md"
GUIDE_PATH = PACK_DIR / "PLACEHOLDER-RESOLUTION-GUIDE.md"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


class TestCleanDocsFinalReconciled68(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.guide = GUIDE_PATH.read_text(encoding="utf-8")

    def test_01_coverage_68_docs_70_files_84_unique_slots(self) -> None:
        c = self.manifest["counts"]
        self.assertEqual(c["themes"], 34)
        self.assertEqual(c["logical_documents"], 68)
        self.assertEqual(c["staged_markdown_files"], 70)
        self.assertEqual(c["unique_repo_write_slots"], 84)
        self.assertEqual(c["write_slots_build_clean_candidate"], 24)
        self.assertEqual(c["write_slots_catalog_clean_candidate"], 60)

        self.assertEqual(len(self.manifest["documents"]), 68)
        self.assertEqual(len(self.manifest["staged_files"]), 70)
        self.assertEqual(len(self.bundle["files"]), 70)
        self.assertEqual(len(self.manifest["write_slots"]), 84)

        slot_ids = [s["slot_id"] for s in self.manifest["write_slots"]]
        self.assertEqual(len(set(slot_ids)), 84, "Duplicate (target_repo, destination_path) detected")
        theme_indices = sorted({d["theme_index"] for d in self.manifest["documents"]})
        self.assertEqual(theme_indices, list(range(1, 35)))

    def test_02_en_ja_pair_completeness_and_symmetry(self) -> None:
        docs_by_pair = {}
        for d in self.manifest["documents"]:
            docs_by_pair.setdefault(d["theme_index"], {})[d["lang"]] = d

        for t_idx in range(1, 35):
            self.assertEqual(set(docs_by_pair[t_idx].keys()), {"en", "ja"})
            en_d = docs_by_pair[t_idx]["en"]
            ja_d = docs_by_pair[t_idx]["ja"]
            self.assertEqual(en_d["counterpart_doc_id"], ja_d["doc_id"])
            self.assertEqual(ja_d["counterpart_doc_id"], en_d["doc_id"])
            self.assertEqual(en_d["target_repos"], ja_d["target_repos"])
            self.assertEqual(en_d["placeholders"], ja_d["placeholders"])
            self.assertEqual(len(en_d["file_ids"]), len(ja_d["file_ids"]))

            for en_fid, ja_fid in zip(en_d["file_ids"], ja_d["file_ids"]):
                en_lines = len(self.bundle["files"][en_fid]["content"].splitlines())
                ja_lines = len(self.bundle["files"][ja_fid]["content"].splitlines())
                self.assertEqual(
                    en_lines,
                    ja_lines,
                    f"Line-count mismatch for theme {t_idx}: {en_fid} ({en_lines}) vs {ja_fid} ({ja_lines})",
                )

    def test_03_bundle_sha256_matches_manifest_for_all_70_files(self) -> None:
        manifest_by_fid = {f["file_id"]: f for f in self.manifest["staged_files"]}
        self.assertEqual(set(manifest_by_fid.keys()), set(self.bundle["files"].keys()))
        for fid, bentry in self.bundle["files"].items():
            actual_sha = hashlib.sha256(bentry["content"].encode("utf-8")).hexdigest()
            self.assertEqual(actual_sha, bentry["sha256"])
            self.assertEqual(actual_sha, manifest_by_fid[fid]["sha256"])

    def test_04_placeholders_exact_bidirectional_match_with_bodies(self) -> None:
        extracted_map: dict[str, set[str]] = {}
        for fid, bentry in self.bundle["files"].items():
            found = sorted(set(PLACEHOLDER_RE.findall(bentry["content"])))
            self.assertEqual(found, bentry["placeholders"], f"Bundle placeholder list drift in {fid}")
            for tok in found:
                extracted_map.setdefault(tok, set()).add(fid)

        manifest_ph_map = {p["token"]: set(p["file_ids"]) for p in self.manifest["placeholders"]}
        self.assertEqual(len(manifest_ph_map), 30)
        self.assertEqual(set(manifest_ph_map.keys()), set(extracted_map.keys()))
        for tok in manifest_ph_map:
            self.assertEqual(
                manifest_ph_map[tok],
                extracted_map[tok],
                f"Placeholder file-set mismatch for {tok}",
            )
            self.assertIn(f"`{tok}`", self.guide)

    def test_05_all_placeholders_undetermined_null_no_fabrication(self) -> None:
        for p in self.manifest["placeholders"]:
            self.assertEqual(p["status"], "undetermined")
            self.assertIsNone(p["value"])
            self.assertTrue(p["resolved_by"].strip())
            self.assertTrue(p["expected_format"].strip())

    def test_06_public_safe_only_no_internal_leaks_in_all_70_bodies(self) -> None:
        for fid, bentry in self.bundle["files"].items():
            leaks = INTERNAL_LEAK_RE.findall(bentry["content"])
            self.assertEqual(leaks, [], f"Internal leak in {fid}: {leaks}")

    def test_07_applicator_failsafe_on_null_and_succeeds_with_dummy_values(self) -> None:
        # 1. Fail-safe: null values must raise ValueError
        null_map = {p["token"]: None for p in self.manifest["placeholders"]}
        with self.assertRaises(ValueError):
            applicator.validate_values(self.manifest, null_map)

        # 2. Full dry-run substitution with ephemeral synthetic test values (never committed)
        dummy_values = {}
        for p in self.manifest["placeholders"]:
            tok = p["token"]
            if tok in ("{{CLI_RELEASE_VERSION}}", "{{CLI_VERSION}}"):
                dummy_values[tok] = "1.0.0-test"
            elif tok in ("{{CLI_RELEASE_TAG}}", "{{RELEASE_TAG}}"):
                dummy_values[tok] = "v1.0.0-test"
            elif tok in ("{{CLI_EXE_URL}}", "{{CLI_RELEASE_DOWNLOAD_URL}}"):
                dummy_values[tok] = "https://example.invalid/pgextwin.exe"
            else:
                dummy_values[tok] = f"resolved-{tok.strip('{}').lower()}"

        resolved = applicator.validate_values(self.manifest, dummy_values)
        outputs = applicator.render_all_slots(self.manifest, self.bundle, resolved)
        self.assertEqual(len(outputs), 84)

        with tempfile.TemporaryDirectory() as tmpdir:
            b_dir = Path(tmpdir) / "build"
            c_dir = Path(tmpdir) / "catalog"
            counts = applicator.apply_slots(outputs, b_dir, c_dir)
            self.assertEqual(counts["pgextwin/build-clean-candidate"], 24)
            self.assertEqual(counts["pgextwin/catalog-clean-candidate"], 60)
            written = list(b_dir.rglob("*.md")) + list(c_dir.rglob("*.md"))
            self.assertEqual(len(written), 84)
            for wf in written:
                txt = wf.read_text(encoding="utf-8")
                self.assertEqual(PLACEHOLDER_RE.findall(txt), [], f"Leftover placeholder in {wf}")

    def test_08_governance_and_readme_theme_coverage(self) -> None:
        ni = self.manifest["numerator_impact"]
        self.assertEqual(ni["apply_ready_direct_input"], "68/68")
        self.assertEqual(ni["clean_repo_applied_actual"], "0/68")
        self.assertEqual(ni["phase_b_status"], "0/2")
        for k, v in self.manifest["governance"].items():
            self.assertFalse(v, f"Governance guardrail {k} must remain False")
        for d in self.manifest["documents"]:
            self.assertIn(f"`{d['theme_id']}`", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
