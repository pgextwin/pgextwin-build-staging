#!/usr/bin/env python3
"""Offline verification tests for remaining 21 non-included reconciled cutover delta pack."""

from __future__ import annotations

import hashlib
import html
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INPUT_JSON = PACK_DIR / "not-included-remaining-21-reconciled-input.json"
FRAGMENTS_JSON = PACK_DIR / "not-included-remaining-21-rendered-fragments.json"
README_MD = PACK_DIR / "README.md"

EXPECTED_LIVE_8_IDS = [
    "pgroonga",
    "pg_lockout",
    "pg_prohibit_commands",
    "pgagent",
    "edb_language_pack",
    "asp_bluefin",
    "postgresql_minor_updates",
    "edb_commercial_tools",
]

EXPECTED_WATCH_5_IDS = [
    "timescaledb",
    "hypopg",
    "pg_qualstats",
    "pg_permissions",
    "pg_squeeze",
]

EXPECTED_REMAINING_21_IDS = [
    "semver",
    "pg_uuidv7",
    "hll",
    "pg_jsonschema",
    "periods",
    "sqlite_fdw",
    "icu_ext",
    "pg_hashids",
    "sslutils",
    "file_textarray_fdw",
    "pldotnet",
    "timescaledb_toolkit",
    "plpgsql_sec",
    "pg_statsinfo",
    "documentdb",
    "citus",
    "pg_similarity",
    "pg_mooncake",
    "pgsodium",
    "vectors",
    "pg_net",
]

EXPECTED_CANONICAL_SEED_SHA256 = (
    "9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c"
)
EXPECTED_REMAINING_21_CANONICAL_SHA256 = (
    "11196fc3e926835e9c4d1b7272252a3a50f942eebe46887720d76cd7ed63fe71"
)


class TestRemaining21ReconciledCutoverDelta(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.input_doc = json.loads(INPUT_JSON.read_text(encoding="utf-8"))
        cls.fragments_doc = json.loads(FRAGMENTS_JSON.read_text(encoding="utf-8"))
        cls.readme_text = README_MD.read_text(encoding="utf-8")

    def test_01_ids_count_order_and_non_overlap(self) -> None:
        items = self.input_doc["items"]
        ids = [item["id"] for item in items]
        self.assertEqual(len(items), 21)
        self.assertEqual(len(set(ids)), 21)
        self.assertEqual(ids, EXPECTED_REMAINING_21_IDS)
        self.assertTrue(set(ids).isdisjoint(EXPECTED_LIVE_8_IDS))
        self.assertTrue(set(ids).isdisjoint(EXPECTED_WATCH_5_IDS))
        self.assertEqual(
            self.input_doc["nonOverlapReferences"]["existingDisplayed8Ids"],
            EXPECTED_LIVE_8_IDS,
        )
        self.assertEqual(
            self.input_doc["nonOverlapReferences"]["separateOfficialWatch5Ids"],
            EXPECTED_WATCH_5_IDS,
        )

    def test_02_public_safe_fields_only_and_valid_formats(self) -> None:
        allowed_keys = {
            "id",
            "displayName",
            "officialUrl",
            "officialLabel",
            "reason",
            "lastReviewedOn",
        }
        iso_date = re.compile(r"^\d{4}-\d{2}-\d{2}$")
        for item in self.input_doc["items"]:
            self.assertEqual(set(item.keys()), allowed_keys)
            self.assertTrue(item["officialUrl"].startswith("https://"))
            self.assertRegex(item["lastReviewedOn"], iso_date)
            self.assertEqual(item["lastReviewedOn"], "2026-12-21")
            for field in ("displayName", "officialLabel", "reason"):
                self.assertEqual(set(item[field].keys()), {"en", "ja"})
                self.assertTrue(item[field]["en"].strip())
                self.assertTrue(item[field]["ja"].strip())
            # #1381 convention: officialLabel equals officialUrl (no fabricated labels)
            self.assertEqual(item["officialLabel"]["en"], item["officialUrl"])
            self.assertEqual(item["officialLabel"]["ja"], item["officialUrl"])

    def test_03_canonical_21_subset_sha256_integrity(self) -> None:
        self.assertEqual(
            self.input_doc["canonicalSource"]["sha256"],
            EXPECTED_CANONICAL_SEED_SHA256,
        )
        # Reconstruct canonical 5-field subset (excluding added officialLabel)
        canonical_subset = [
            {
                "id": item["id"],
                "displayName": item["displayName"],
                "reason": item["reason"],
                "lastReviewedOn": item["lastReviewedOn"],
                "officialUrl": item["officialUrl"],
            }
            for item in self.input_doc["items"]
        ]
        digest = hashlib.sha256(
            json.dumps(
                canonical_subset,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            ).encode("utf-8")
        ).hexdigest()
        self.assertEqual(digest, EXPECTED_REMAINING_21_CANONICAL_SHA256)
        self.assertEqual(
            self.input_doc["canonicalSource"]["remaining21CanonicalSubsetSha256"],
            digest,
        )
        self.assertEqual(
            self.fragments_doc["remaining21CanonicalSubsetSha256"],
            digest,
        )

    def test_04_rendered_html_rows_match_build_pages_1381_contract(self) -> None:
        items = self.input_doc["items"]
        self.assertEqual(self.fragments_doc["count"], 21)
        for lang, surface in (("en", "site/en/index.html"), ("ja", "site/ja/index.html")):
            rows = self.fragments_doc["surfaces"][surface]
            self.assertEqual(len(rows), 21)
            date_label = "最終確認日" if lang == "ja" else "Last reviewed"
            for item, row in zip(items, rows):
                self.assertIn(f'<tr data-not-included-id="{html.escape(item["id"], quote=True)}">', row)
                self.assertIn(f'<th scope="row">{html.escape(item["displayName"][lang], quote=True)}</th>', row)
                self.assertIn(f'href="{html.escape(item["officialUrl"], quote=True)}"', row)
                self.assertIn('target="_blank" rel="noopener noreferrer"', row)
                self.assertIn(
                    f'<small>{date_label} <time datetime="2026-12-21">2026-12-21</time></small>',
                    row,
                )

    def test_05_rendered_readme_rows_cover_all_21_with_dates_and_links(self) -> None:
        items = self.input_doc["items"]
        for lang, surface in (("en", "README.md"), ("ja", "README_ja.md")):
            rows = self.fragments_doc["surfaces"][surface]
            self.assertEqual(len(rows), 21)
            for item, row in zip(items, rows):
                self.assertIn(f"`{item['id']}`", row)
                self.assertIn(f"[{item['officialUrl']}]({item['officialUrl']})", row)
                self.assertIn("2026-12-21", row)
                self.assertIn(item["reason"][lang], row)

    def test_06_unresolved_review_items_and_readme_coverage(self) -> None:
        review_ids = {r["id"] for r in self.input_doc["unresolvedReviewItems"]}
        self.assertEqual(
            review_ids,
            {"plpgsql_sec", "pg_statsinfo", "citus", "pgsodium", "all_21_items"},
        )
        for item in self.input_doc["unresolvedReviewItems"]:
            self.assertTrue(item["canonicalValuePreserved"])
        for iid in EXPECTED_REMAINING_21_IDS:
            self.assertIn(f"`{iid}`", self.readme_text)

    def test_07_governance_and_numerator_guardrails(self) -> None:
        num = self.input_doc["numeratorImpact"]
        self.assertEqual(num["liveDisplayedCurrent"], "8/29")
        self.assertEqual(num["reconciledDirectInputReady"], "29/29")
        self.assertEqual(num["deltaAddedByThisInput"], 21)
        self.assertEqual(num["postCutoverTarget"], "29/29")
        gov = self.input_doc["governance"]
        for k, v in gov.items():
            self.assertFalse(v, f"Governance flag {k} must remain False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
