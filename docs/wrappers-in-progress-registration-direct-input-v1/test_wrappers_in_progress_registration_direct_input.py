#!/usr/bin/env python3
"""Static verification suite for wrappers-in-progress-registration-direct-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
JSON_PATH = BASE_DIR / "wrappers-in-progress-registration-direct-input.json"
MD_PATH = BASE_DIR / "WRAPPERS-IN-PROGRESS-REGISTRATION-DIRECT-INPUT.md"

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)
PUBLIC_COPY_FORBIDDEN = ("hold", "項目5", "項目 5", "2A", "私的", "要再確認")


class TestWrappersInProgressRegistrationDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_anchors_and_progress(self) -> None:
        self.assertEqual(self.data["bundleId"], "wrappers-in-progress-registration-direct-input-v1")
        self.assertTrue(self.data["draftOnly"])
        for flag in ("formallyIncluded", "published", "signed", "merged", "sendUpstream", "dispatched"):
            self.assertFalse(self.data[flag], f"{flag} must be False")

        anchors = self.data["sourceAnchors"]
        self.assertEqual(anchors["stagingPr1833"]["head"], "a6f5ca18043701b0e00a12f34acb783f52a830f2")
        self.assertEqual(anchors["stagingPr1834"]["head"], "6df9e4ab36eaaeb725f98d82c553cbdb22536646")
        self.assertEqual(anchors["catalogPr33"]["pr"], 33)
        self.assertEqual(anchors["catalogPr32Merged"]["mergeCommit"], "146be91bf9c7f8f3546b58daefffd40d85f5ee90")

        progress = self.data["progressTracking"]
        self.assertEqual(progress["internalDirectInput"], "1/1")
        self.assertEqual(progress["parentNonIncludedClassification"], "0/1")
        self.assertEqual(progress["parentInProgressList"], "0/1")

    def test_counts_30_to_31_and_exact_unique_ids(self) -> None:
        self.assertEqual(
            self.data["countsBefore"],
            {"in-progress": 9, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9, "total": 30},
        )
        self.assertEqual(
            self.data["countsAfter"],
            {"in-progress": 10, "planned": 7, "ineligible-by-terms": 5, "out-of-scope": 9, "total": 31},
        )

        cats = self.data["categoryIdsAfter"]
        self.assertEqual(len(cats["in-progress"]), 10)
        self.assertEqual(len(cats["planned"]), 7)
        self.assertEqual(len(cats["ineligible-by-terms"]), 5)
        self.assertEqual(len(cats["out-of-scope"]), 9)

        self.assertIn("wrappers", cats["in-progress"])
        self.assertNotIn("pgagent", cats["in-progress"])
        self.assertIn("pgagent", cats["out-of-scope"])

        all_ids = (
            cats["in-progress"]
            + cats["planned"]
            + cats["ineligible-by-terms"]
            + cats["out-of-scope"]
        )
        self.assertEqual(len(all_ids), 31)
        self.assertEqual(len(set(all_ids)), 31)

    def test_wrappers_entry_and_public_copy_hygiene(self) -> None:
        entry = self.data["wrappersCatalogEntry"]
        self.assertEqual(entry["id"], "wrappers")
        self.assertEqual(entry["category"], "in-progress")
        self.assertTrue(entry["officialUrl"].startswith("https://"))
        self.assertRegex(entry["lastReviewedOn"], r"^\d{4}-\d{2}-\d{2}$")

        # Validate language separation & zero internal hold/private leak in public copy
        public_texts = [
            entry["displayName"]["ja"],
            entry["displayName"]["en"],
            entry["reason"]["ja"],
            entry["reason"]["en"],
            self.data["publicCopyUpdates"]["notIncludedPage"]["ja"]["lead"],
            self.data["publicCopyUpdates"]["notIncludedPage"]["ja"]["countSummary"],
            self.data["publicCopyUpdates"]["notIncludedPage"]["en"]["lead"],
            self.data["publicCopyUpdates"]["notIncludedPage"]["en"]["countSummary"],
            self.data["publicCopyUpdates"]["inProgressPage"]["ja"]["countDisplay"],
            self.data["publicCopyUpdates"]["inProgressPage"]["en"]["countDisplay"],
        ]
        self.assertIsNotNone(JA_CHAR_RE.search(entry["reason"]["ja"]))
        self.assertIsNone(JA_CHAR_RE.search(entry["reason"]["en"]))
        self.assertIn("31", self.data["publicCopyUpdates"]["notIncludedPage"]["ja"]["countSummary"])
        self.assertIn("31", self.data["publicCopyUpdates"]["notIncludedPage"]["en"]["countSummary"])
        self.assertIn("10 件", self.data["publicCopyUpdates"]["inProgressPage"]["ja"]["countDisplay"])
        self.assertIn("10 extensions", self.data["publicCopyUpdates"]["inProgressPage"]["en"]["countDisplay"])

        for txt in public_texts:
            self.assertTrue(txt.strip())
            lowered = txt.lower()
            for bad in PUBLIC_COPY_FORBIDDEN:
                self.assertNotIn(bad.lower(), lowered, f"public copy leaked forbidden internal term {bad!r}")

    def test_global_public_safety_and_unconfirmed_items(self) -> None:
        self.assertGreaterEqual(len(self.data["unconfirmedItems"]), 3)
        self.assertTrue(all(u.startswith("未確認:") for u in self.data["unconfirmedItems"]))

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
