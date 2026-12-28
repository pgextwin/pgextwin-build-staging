#!/usr/bin/env python3
"""Self-check test suite for group-b3-unconfirmed-resolution-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "group-b3-unconfirmed-resolution-direct-input.json"
MD_PATH = BASE_DIR / "GROUP-B3-UNCONFIRMED-RESOLUTION-DIRECT-INPUT.md"

JA_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = ("hold48", "private-prep", "private_master", "hold-group-", "TBD", "TODO", "FIXME")


class TestGroupB3UnconfirmedResolutionDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_guards_and_progress(self) -> None:
        self.assertEqual(self.data["progressDelta"], {"before": "0/4", "after": "4/4"})
        self.assertEqual(self.data["formalInclusionState"], "0/4")
        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertFalse(guards["published"])
        self.assertFalse(guards["merged"])
        self.assertFalse(guards["formallyIncluded"])
        self.assertFalse(guards["signed"])
        self.assertFalse(guards["sendUpstream"])
        self.assertFalse(guards["containsPrivateMaster"])

        sync = self.data["notIncludedSyncConfirmation"]
        self.assertEqual(sync["presentIds"], ["pg_mooncake"])
        self.assertEqual(sync["notListedIds"], ["parquet_fdw", "parquet_s3_fdw", "pg_parquet"])
        self.assertIsNone(JA_RE.search(sync["note_en"]))
        self.assertIsNotNone(JA_RE.search(sync["note_ja"]))

    def test_four_b3_extensions_confirmed_and_unconfirmed(self) -> None:
        exts = self.data["extensions"]
        self.assertEqual(
            [e["id"] for e in exts],
            ["parquet_fdw", "parquet_s3_fdw", "pg_parquet", "pg_mooncake"],
        )

        by_id = {e["id"]: e for e in exts}
        for ext_id, ext in by_id.items():
            self.assertEqual(ext["progress"], "0/1 -> 1/1")
            self.assertTrue(ext["confirmedFacts"]["officialUrl"].startswith("https://github.com/"))
            self.assertEqual(len(ext["confirmedFacts"]["candidateUpstreamCommit"]), 40)

            lic = ext["licenseNoticeCopy"]
            self.assertIsNone(JA_RE.search(lic["en"]), f"Japanese char in {ext_id} licenseNoticeCopy.en")
            self.assertIsNotNone(JA_RE.search(lic["ja"]), f"No Japanese char in {ext_id} licenseNoticeCopy.ja")
            self.assertIn(lic["en"], self.md_text)
            self.assertIn(lic["ja"], self.md_text)

            self.assertGreaterEqual(len(ext["unconfirmedItems"]), 2)
            for item in ext["unconfirmedItems"]:
                self.assertTrue(item["item"].strip())
                self.assertTrue(item["resolutionCondition"].strip())
                self.assertTrue(item["verificationSource"].strip())

        self.assertFalse(by_id["pg_mooncake"]["confirmedFacts"]["dispatchReady"])
        self.assertEqual(by_id["pg_mooncake"]["confirmedFacts"]["catalogPr33NotIncludedCategory"], "out-of-scope")
        self.assertTrue(by_id["pg_parquet"]["confirmedFacts"]["hasPatches"])
        self.assertEqual(
            set(by_id["pg_parquet"]["confirmedFacts"]["candidateLocalCopyProbeRunsPassed"].keys()),
            {"pg16", "pg17", "pg18", "pg19"},
        )

    def test_no_mojibake_or_forbidden_tokens(self) -> None:
        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
