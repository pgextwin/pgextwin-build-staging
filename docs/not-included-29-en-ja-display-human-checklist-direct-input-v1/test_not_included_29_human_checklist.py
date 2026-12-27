#!/usr/bin/env python3
"""Offline unit tests for the non-included 29 items EN/JA human-executable display checklist."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_not_included_29_human_checklist as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestNotIncluded29HumanChecklist(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_exact_29_ids_zero_duplicates_and_eight_null_tokens(self) -> None:
        m = verifier.load_manifest()
        c29 = m["canonical29Ids"]
        self.assertEqual(len(c29["existingDisplayed8Ids"]), 8)
        self.assertEqual(len(c29["remaining21Ids"]), 21)
        self.assertEqual(len(set(c29["existingDisplayed8Ids"] + c29["remaining21Ids"])), 29)
        self.assertEqual(len(m["unconfirmedNullTokens"]), 8)
        for tok, val in m["unconfirmedNullTokens"].items():
            self.assertIsNone(val, f"{tok} must remain null")

    def test_03_numerators_preserved_8_of_29_and_0_of_21(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["notIncluded29EnJaDisplayHumanChecklistDirectInput"]["before"], 0)
        self.assertEqual(m["numerator"]["notIncluded29EnJaDisplayHumanChecklistDirectInput"]["after"], 1)
        self.assertEqual(m["numerator"]["notIncludedLiveDisplayedActual"]["actual"], 8)
        self.assertEqual(m["numerator"]["notIncludedLiveDisplayedActual"]["denominator"], 29)
        self.assertEqual(m["numerator"]["notIncludedLivePageSwitchedActual"]["actual"], 0)
        self.assertEqual(m["numerator"]["notIncludedLivePageSwitchedActual"]["denominator"], 21)

    def test_04_governance_flags_enforced(self) -> None:
        m = verifier.load_manifest()
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["enJaParityVerified"])
        for k, v in gov.items():
            if k not in ("draftOnly", "enJaParityVerified", "allUnconfirmedValuesStrictlyNull"):
                self.assertFalse(v, f"governance.{k} must be False")

    def test_05_negative_missing_id_or_group_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            ja = tmp / "checklists/NOT-INCLUDED-29-EN-JA-DISPLAY-CHECKLIST-JA.md"
            txt = ja.read_text(encoding="utf-8").replace("`pg_net`", "`removed_id`")
            txt = txt.replace("### - [ ] `NI-6`:", "### - [ ] `NI-9`:")
            ja.write_text(txt, encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("missing canonical ID `pg_net`" in e for e in errs))
            self.assertTrue(any("check groups mismatch" in e for e in errs))

    def test_06_negative_non_null_or_inflated_live_display_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "not-included-29-en-ja-display-human-checklist-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["unconfirmedNullTokens"]["{{CUTOVER_RELEASE_DATE}}"] = "2026-12-28"
            bad["numerator"]["notIncludedLiveDisplayedActual"]["actual"] = 29
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("must remain null" in e for e in errs))
            self.assertTrue(any("notIncludedLiveDisplayedActual must stay 8/29" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
