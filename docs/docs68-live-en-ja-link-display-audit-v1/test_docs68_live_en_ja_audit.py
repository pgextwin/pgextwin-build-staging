#!/usr/bin/env python3
"""Automated tests for run_docs68_live_en_ja_audit."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from run_docs68_live_en_ja_audit import SCHEMA_VERSION, audit_docs68_placements

LIVE_REPORT_PATH = Path(__file__).resolve().parent / "live-en-ja-link-display-report.json"


def _minimal_manifest() -> dict:
    return {
        "liveRepoAllowedTargets": {
            "pgextwin/build-clean-candidate": ["README.md"],
            "pgextwin/catalog-clean-candidate": [],
        },
        "slotVerificationSpecs": [
            {
                "slotId": "pgextwin/catalog-clean-candidate:docs/guide_en.md",
                "docId": "guide-en",
                "lang": "en",
                "repo": "pgextwin/catalog-clean-candidate",
                "path": "docs/guide_en.md",
                "surfaceType": "catalog_github_markdown",
                "expectedCounterpartRelLink": "guide_ja.md",
            },
            {
                "slotId": "pgextwin/catalog-clean-candidate:docs/guide_ja.md",
                "docId": "guide-ja",
                "lang": "ja",
                "repo": "pgextwin/catalog-clean-candidate",
                "path": "docs/guide_ja.md",
                "surfaceType": "catalog_github_markdown",
                "expectedCounterpartRelLink": "guide_en.md",
            },
        ],
    }


class TestDocs68LiveEnJaAudit(unittest.TestCase):
    def test_clean_bilingual_pair_passes_all_checks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            build_dir = Path(tmp) / "build"
            cat_dir = Path(tmp) / "catalog"
            (build_dir).mkdir()
            (build_dir / "README.md").write_text("# Build\n", encoding="utf-8")
            (cat_dir / "docs").mkdir(parents=True)
            (cat_dir / "docs" / "guide_en.md").write_text(
                "# Guide EN\n\n[JA](guide_ja.md)\n\n| A | B |\n| --- | --- |\n| 1 | 2 |\n\n```bash\necho ok\n```\n",
                encoding="utf-8",
            )
            (cat_dir / "docs" / "guide_ja.md").write_text(
                "# ガイド JA\n\n[EN](guide_en.md)\n\n[Build](https://github.com/pgextwin/build/blob/main/README.md)\n",
                encoding="utf-8",
            )

            res = audit_docs68_placements(_minimal_manifest(), build_dir, cat_dir)
            self.assertTrue(res["passed"])
            self.assertEqual(res["uniqueDocumentCount"], 2)
            self.assertEqual(res["checkedSlotCount"], 2)
            self.assertEqual(res["checkedCounterpartLinks"], 2)
            self.assertEqual(res["checkedRelativeLinks"], 2)
            self.assertEqual(res["checkedCrossRepoBuildUrls"], 1)
            self.assertEqual(res["errorCount"], 0)

    def test_detects_missing_counterpart_and_broken_relative_link(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            build_dir = Path(tmp) / "build"
            cat_dir = Path(tmp) / "catalog"
            build_dir.mkdir()
            (cat_dir / "docs").mkdir(parents=True)
            (cat_dir / "docs" / "guide_en.md").write_text(
                "# Guide EN\n\n[Broken](missing.md)\n",
                encoding="utf-8",
            )
            (cat_dir / "docs" / "guide_ja.md").write_text(
                "# ガイド JA\n\n[EN](guide_en.md)\n",
                encoding="utf-8",
            )

            res = audit_docs68_placements(_minimal_manifest(), build_dir, cat_dir)
            self.assertFalse(res["passed"])
            checks = {e["check"] for e in res["errors"]}
            self.assertIn("relative_link_exists", checks)
            self.assertIn("bilingual_counterpart_link", checks)

    def test_detects_display_breakage_unbalanced_fence_and_table_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            build_dir = Path(tmp) / "build"
            cat_dir = Path(tmp) / "catalog"
            build_dir.mkdir()
            (cat_dir / "docs").mkdir(parents=True)
            (cat_dir / "docs" / "guide_en.md").write_text(
                "# Guide EN\n\n[JA](guide_ja.md)\n\n| A | B |\n| --- | --- |\n| 1 | 2 | 3 |\n\n```bash\nunclosed\n",
                encoding="utf-8",
            )
            (cat_dir / "docs" / "guide_ja.md").write_text(
                "# ガイド JA\n\n[EN](guide_en.md)\n",
                encoding="utf-8",
            )

            res = audit_docs68_placements(_minimal_manifest(), build_dir, cat_dir)
            self.assertFalse(res["passed"])
            checks = {e["check"] for e in res["errors"]}
            self.assertIn("table_column_consistency", checks)
            self.assertIn("code_fence_balanced", checks)

    def test_live_report_confirms_68_docs_84_slots_zero_errors(self) -> None:
        self.assertTrue(LIVE_REPORT_PATH.is_file(), "live-en-ja-link-display-report.json must exist")
        data = json.loads(LIVE_REPORT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(data["schemaVersion"], SCHEMA_VERSION)
        self.assertTrue(data["passed"])
        self.assertEqual(data["cleanProductionApplyMaintained"], "0/68")
        self.assertEqual(data["uniqueDocumentCount"], 68)
        self.assertEqual(data["enDocumentCount"], 34)
        self.assertEqual(data["jaDocumentCount"], 34)
        self.assertEqual(data["expectedSlotCount"], 84)
        self.assertEqual(data["checkedSlotCount"], 84)
        self.assertEqual(data["checkedCounterpartLinks"], 84)
        self.assertEqual(data["checkedRelativeLinks"], 690)
        self.assertEqual(data["checkedCrossRepoBuildUrls"], 28)
        self.assertEqual(data["errorCount"], 0)


if __name__ == "__main__":
    unittest.main()
