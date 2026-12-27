#!/usr/bin/env python3
"""Offline unit tests for the post-publication external verification EN/JA human checklist bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_post_public_external_checklist_en_ja as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestPostPublicExternalChecklistEnJa(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_en_ja_15_steps_and_14_null_tokens_preserved(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["coverageSummary"]["trackCount"], 3)
        self.assertEqual(m["coverageSummary"]["stepCount"], 15)
        self.assertEqual(m["coverageSummary"]["duplicateStepCount"], 0)
        self.assertEqual(m["coverageSummary"]["missingStepCount"], 0)
        self.assertEqual(len(m["unconfirmedNullTokens"]), 14)
        for tok, val in m["unconfirmedNullTokens"].items():
            self.assertIsNone(val, f"{tok} must remain null")

    def test_03_numerators_preserved_zero_live_verification(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["postPublicExternalVerificationHumanChecklistEnJaDirectInput"]["before"], 0)
        self.assertEqual(m["numerator"]["postPublicExternalVerificationHumanChecklistEnJaDirectInput"]["after"], 1)
        self.assertEqual(m["numerator"]["postPublicExternalVerificationActual"]["actual"], 0)
        self.assertEqual(m["numerator"]["actualPublication"]["actual"], 0)

    def test_04_governance_flags_enforced(self) -> None:
        m = verifier.load_manifest()
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["enJaParityVerified"])
        for k, v in gov.items():
            if k not in ("draftOnly", "enJaParityVerified", "allUnconfirmedValuesStrictlyNull"):
                self.assertFalse(v, f"governance.{k} must be False")

    def test_05_negative_missing_step_or_field_in_ja_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            ja = tmp / "checklists/POST-PUBLIC-EXTERNAL-VERIFICATION-CHECKLIST-JA.md"
            txt = ja.read_text(encoding="utf-8").replace("### - [ ] `S3-5`:", "### - [ ] `S3-5-RENAMED`:")
            txt = txt.replace("- **不一致時の扱い**:", "- **REMOVED**:", 1)
            ja.write_text(txt, encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("step IDs mismatch" in e for e in errs))
            self.assertTrue(any("expected 15 occurrences of '- **不一致時の扱い**:'" in e for e in errs))

    def test_06_negative_non_null_token_or_inflated_actual_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "post-public-external-verification-human-checklist-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["unconfirmedNullTokens"]["{{RELEASE_DATE}}"] = "2026-12-28"
            bad["numerator"]["postPublicExternalVerificationActual"]["actual"] = 1
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("must remain null" in e for e in errs))
            self.assertTrue(any("postPublicExternalVerificationActual must stay 0/1" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
