#!/usr/bin/env python3
"""Regression tests for the 21 not-yet-live non-included items cutover bundle."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest import TestCase, main

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR))
import apply_not_included_21_cutover as mod  # noqa: E402


class NotIncluded21CutoverDirectApplyTests(TestCase):
    def test_validate_21_items_42_en_ja_displays(self) -> None:
        self.assertEqual(mod.validate_items(mod.ITEMS_21), [])
        self.assertEqual(len(mod.ITEMS_21), 21)
        self.assertEqual(len({x["id"] for x in mod.ITEMS_21}), 21)

    def test_committed_json_and_patch_in_sync(self) -> None:
        self.assertEqual(mod.main(["--check"]), 0)
        bundle = json.loads(mod.JSON_PATH.read_text(encoding="utf-8"))
        self.assertEqual(bundle["metrics"]["cutoverDirectApplyReadyItems"], 21)
        self.assertEqual(bundle["metrics"]["cutoverDirectApplyReadyDisplays"], 42)
        self.assertEqual(bundle["metrics"]["liveCliUnsupportedAfterCutover"], 29)
        self.assertEqual(len(bundle["liveSchemaItems"]), 21)
        for item in bundle["liveSchemaItems"]:
            self.assertIn("(Last checked: 2026-12-21)", item["reason"]["en"])
            self.assertIn("（最終確認日: 2026-12-21）", item["reason"]["ja"])

    def test_apply_to_live_schema_v1_transitions_8_to_29(self) -> None:
        synthetic_live = {
            "schemaVersion": 1,
            "sectionHeading": {"en": "Excluded", "ja": "対象外"},
            "sectionIntro": {"en": "Intro", "ja": "説明"},
            "tiers": [
                {
                    "id": "cli-unsupported",
                    "heading": {"en": "Not supported", "ja": "CLI 非対応"},
                    "intro": {"en": "Intro", "ja": "説明"},
                    "items": [
                        {
                            "id": iid,
                            "displayName": {"en": iid, "ja": iid},
                            "officialUrl": f"https://example.com/{iid}",
                            "officialLabel": {"en": iid, "ja": iid},
                            "reason": {"en": "r", "ja": "r"},
                        }
                        for iid in mod.LIVE_EXISTING_CLI_UNSUPPORTED_IDS
                    ],
                },
                {
                    "id": "official-not-adopted-self-built",
                    "heading": {"en": "Self-built", "ja": "自前"},
                    "intro": {"en": "Intro", "ja": "説明"},
                    "items": [
                        {
                            "id": "timescaledb",
                            "displayName": {"en": "TimescaleDB", "ja": "TimescaleDB"},
                            "officialUrl": "https://github.com/timescale/timescaledb/releases",
                            "officialLabel": {"en": "TimescaleDB", "ja": "TimescaleDB"},
                            "reason": {"en": "r", "ja": "r"},
                        }
                    ],
                },
            ],
        }
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "not-included.json"
            p.write_text(json.dumps(synthetic_live, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            rc = mod.main(["--apply-live-json", str(p)])
            self.assertEqual(rc, 0)
            after = json.loads(p.read_text(encoding="utf-8"))
            self.assertEqual(len(after["tiers"][0]["items"]), 29)
            self.assertEqual(len(after["tiers"][1]["items"]), 1)

    def test_patch_header_and_all_21_ids(self) -> None:
        patch_text = mod.PATCH_PATH.read_text(encoding="utf-8")
        self.assertIn("--- a/site/data/not-included.json", patch_text)
        self.assertIn("+++ b/site/data/not-included.json", patch_text)
        for item in mod.ITEMS_21:
            self.assertIn(f'"id": "{item["id"]}"', patch_text)
            self.assertIn(item["officialUrl"], patch_text)


if __name__ == "__main__":
    main()
