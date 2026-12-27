#!/usr/bin/env python3
"""Offline unit tests for the SEO 6 external measures EN/JA human-executable checklist bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_seo_6_human_checklist_en_ja as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestSeo6HumanChecklistEnJa(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_exact_six_measures_and_ten_null_tokens_preserved(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["coverageSummary"]["measureCount"], 6)
        self.assertEqual(m["coverageSummary"]["duplicateMeasureCount"], 0)
        self.assertEqual(m["coverageSummary"]["missingMeasureCount"], 0)
        self.assertEqual(len(m["unconfirmedNullTokens"]), 10)
        for tok, val in m["unconfirmedNullTokens"].items():
            self.assertIsNone(val, f"{tok} must remain null")

    def test_03_numerators_preserved_zero_live_seo(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["seo6HumanChecklistEnJaDirectInput"]["before"], 0)
        self.assertEqual(m["numerator"]["seo6HumanChecklistEnJaDirectInput"]["after"], 1)
        self.assertEqual(m["numerator"]["seo6ExternalMeasuresActualExecuted"]["actual"], 0)
        self.assertEqual(m["numerator"]["seo6ExternalMeasuresActualExecuted"]["denominator"], 6)

    def test_04_governance_flags_enforced(self) -> None:
        m = verifier.load_manifest()
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertFalse(gov["externalRegistrationExecuted"])
        self.assertFalse(gov["upstreamOrDirectorySubmissionExecuted"])
        self.assertFalse(gov["earlySeoExecuted"])

    def test_05_negative_missing_measure_or_field_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            ja = tmp / "checklists/SEO-6-EXTERNAL-MEASURES-CHECKLIST-JA.md"
            txt = ja.read_text(encoding="utf-8").replace("### - [ ] `SEO-6`:", "### - [ ] `SEO-9`:")
            txt = txt.replace("- **事前条件**:", "- **REMOVED**:", 1)
            ja.write_text(txt, encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("step IDs mismatch" in e for e in errs))
            self.assertTrue(any("expected 6 occurrences of '- **事前条件**:'" in e for e in errs))

    def test_06_negative_non_null_ga_id_or_inflated_seo_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "seo-6-human-checklist-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["unconfirmedNullTokens"]["{{GA_ID}}"] = "G-FAKE123456"
            bad["numerator"]["seo6ExternalMeasuresActualExecuted"]["actual"] = 1
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("must remain null" in e for e in errs))
            self.assertTrue(any("seo6ExternalMeasuresActualExecuted must stay 0/6" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
