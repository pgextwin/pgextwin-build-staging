#!/usr/bin/env python3
"""Unit tests for the live EN/JA display auditor of all 29 non-included extensions."""

from __future__ import annotations

import html
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run_not_included_29_en_ja_audit as auditor  # noqa: E402


def _write_synthetic_catalog(root: Path, include_date: bool = True, include_site_links: bool = True) -> None:
    (root / "site" / "data").mkdir(parents=True, exist_ok=True)
    (root / "site" / "en").mkdir(parents=True, exist_ok=True)
    (root / "site" / "ja").mkdir(parents=True, exist_ok=True)

    items = [
        {
            "id": "ext_alpha",
            "displayName": {"en": "Alpha Ext", "ja": "アルファ拡張"},
            "reason": {"en": "Windows build unverified.", "ja": "Windowsビルド未検証です。"},
            "lastReviewedOn": "2026-12-21",
            "officialUrl": "https://example.org/alpha",
        },
        {
            "id": "ext_beta",
            "displayName": {"en": "Beta Ext", "ja": "ベータ拡張"},
            "reason": {"en": "Commercial license.", "ja": "商用ライセンスです。"},
            "lastReviewedOn": "2026-12-21",
            "officialUrl": "https://example.org/beta",
        },
    ]
    (root / "site" / "data" / "not-included.json").write_text(
        json.dumps({"items": items}, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    en_rows = []
    ja_rows = []
    for it in items:
        d_en = f" (Last checked: {it['lastReviewedOn']})" if include_date else ""
        d_ja = f"（最終確認日: {it['lastReviewedOn']}）" if include_date else ""
        en_rows.append(f"- {it['displayName']['en']} ({it['id']}) — {it['reason']['en']}{d_en} <{it['officialUrl']}>")
        ja_rows.append(f"- {it['displayName']['ja']} ({it['id']}) — {it['reason']['ja']}{d_ja} <{it['officialUrl']}>")

    (root / "README.md").write_text(
        "# Test Catalog\n\n[日本語](README_ja.md)\n\n## Non-included\n\n" + "\n".join(en_rows) + "\n",
        encoding="utf-8",
    )
    (root / "README_ja.md").write_text(
        "# テストカタログ\n\n## 非収録\n\n" + "\n".join(ja_rows) + "\n\n[English](README.md)\n",
        encoding="utf-8",
    )

    en_link = '<a href="../ja/index.html">日本語</a>' if include_site_links else ""
    ja_link = '<a href="../en/index.html">English</a>' if include_site_links else ""
    (root / "site" / "en" / "index.html").write_text(
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="robots" content="noindex"><title>t</title>{en_link}<pre>\n## Non-included\n\n'
        + "\n".join(html.escape(r) for r in en_rows)
        + "\n</pre></html>\n",
        encoding="utf-8",
    )
    (root / "site" / "ja" / "index.html").write_text(
        f'<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="robots" content="noindex"><title>t</title>{ja_link}<pre>\n## 非収録\n\n'
        + "\n".join(html.escape(r) for r in ja_rows)
        + "\n</pre></html>\n",
        encoding="utf-8",
    )


class TestNotIncluded29EnJaAudit(unittest.TestCase):
    def test_clean_synthetic_catalog_has_zero_errors(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_synthetic_catalog(root, include_date=True, include_site_links=True)
            report = auditor.audit_catalog(root, head_sha="synthetic")
            t = report["totals"]
            self.assertEqual(t["rowsChecked"], 8)
            self.assertEqual(t["missingLastReviewedOnCount"], 0)
            self.assertEqual(t["enJaCounterpartLinkMissingCount"], 0)
            self.assertEqual(t["duplicateIdCount"], 0)
            self.assertEqual(t["htmlTagErrorCount"], 0)
            self.assertEqual(t["fieldMismatchCount"], 0)

    def test_detects_missing_dates_counterpart_links_duplicates_and_bad_html(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_synthetic_catalog(root, include_date=False, include_site_links=False)
            # Inject duplicate row in README.md and unclosed tag in site/en/index.html
            readme = (root / "README.md").read_text(encoding="utf-8")
            first_row = [l for l in readme.splitlines() if l.startswith("- ")][0]
            (root / "README.md").write_text(readme + first_row + "\n", encoding="utf-8")
            site_en = (root / "site" / "en" / "index.html").read_text(encoding="utf-8")
            (root / "site" / "en" / "index.html").write_text(site_en.replace("</pre>", ""), encoding="utf-8")

            report = auditor.audit_catalog(root, head_sha="synthetic-bad")
            t = report["totals"]
            self.assertGreaterEqual(t["missingLastReviewedOnCount"], 8)
            self.assertEqual(t["enJaCounterpartLinkMissingCount"], 2)
            self.assertEqual(t["duplicateIdCount"], 1)
            self.assertGreaterEqual(t["htmlTagErrorCount"], 1)

    def test_minimal_fix_patch_inserts_only_missing_dates(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write_synthetic_catalog(root, include_date=False, include_site_links=True)
            patch_text, counts = auditor.build_minimal_date_fix_patch(root)
            self.assertEqual(sum(counts.values()), 8)
            self.assertIn("(Last checked: 2026-12-21)", patch_text)
            self.assertIn("（最終確認日: 2026-12-21）", patch_text)

    def test_live_report_covers_all_29_items_across_4_surfaces(self) -> None:
        report_path = HERE / "live-not-included-29-en-ja-audit-report.json"
        self.assertTrue(report_path.exists(), "Live audit report must exist")
        report = json.loads(report_path.read_text(encoding="utf-8"))

        self.assertEqual(report["seed"]["itemCount"], 29)
        self.assertEqual(report["seed"]["uniqueIdCount"], 29)
        self.assertEqual(report["seed"]["missingFieldCount"], 0)

        t = report["totals"]
        self.assertEqual(t["rowsExpected"], 116)
        self.assertEqual(t["rowsChecked"], 116)
        self.assertEqual(t["enRowsChecked"], 58)
        self.assertEqual(t["jaRowsChecked"], 58)
        self.assertEqual(t["missingIdCount"], 0)
        self.assertEqual(t["missingOfficialUrlCount"], 0)
        self.assertEqual(t["fieldMismatchCount"], 0)
        self.assertEqual(t["duplicateIdCount"], 0)
        self.assertEqual(t["duplicateDisplayNameCount"], 0)
        self.assertEqual(t["htmlTagErrorCount"], 0)
        self.assertEqual(t["markdownFenceOrEmptyLinkErrorCount"], 0)
        self.assertEqual(t["missingLastReviewedOnCount"], 32)
        self.assertEqual(t["enJaCounterpartLinkMissingCount"], 2)
        self.assertEqual(t["enJaCounterpartLinkBrokenCount"], 0)

        self.assertEqual(report["candidate"]["liveDisplayMaintained"], "8/29")
        self.assertEqual(report["candidate"]["livePageCutoverMaintained"], "0/21")
        self.assertEqual(report["candidate"]["cleanProductionDocsApplyMaintained"], "0/68")

    def test_committed_minimal_fix_patch_is_clean_and_exact(self) -> None:
        patch_path = HERE / "patches" / "catalog-clean-candidate-existing8-last-reviewed-date.patch"
        self.assertTrue(patch_path.exists(), "Minimal fix patch must exist")
        patch_text = patch_path.read_text(encoding="utf-8")
        added_lines = [l for l in patch_text.splitlines() if l.startswith("+") and not l.startswith("+++")]
        removed_lines = [l for l in patch_text.splitlines() if l.startswith("-") and not l.startswith("---")]
        self.assertEqual(len(added_lines), 32)
        self.assertEqual(len(removed_lines), 32)
        self.assertNotIn("private-prep", patch_text.lower())


if __name__ == "__main__":
    unittest.main()
