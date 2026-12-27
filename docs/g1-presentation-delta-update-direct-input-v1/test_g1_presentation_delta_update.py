#!/usr/bin/env python3
"""Offline unit tests for the G1 presentation delta update direct-input bundle (v1)."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_g1_presentation_delta_update as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestG1PresentationDeltaUpdate(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_exact_three_delta_prs_and_zero_duplicates(self) -> None:
        m = verifier.load_manifest()
        prs = [d["pr"] for d in m["deltasSincePr1497"]]
        self.assertEqual(prs, [1498, 1499, 1500])
        self.assertEqual(len(set(prs)), 3)
        self.assertEqual(m["coverageSummary"]["duplicateItemCount"], 0)
        self.assertEqual(m["coverageSummary"]["missingDeltaPrCount"], 0)

    def test_03_numerators_preserved_without_inflation(self) -> None:
        m = verifier.load_manifest()
        num = m["numerator"]
        self.assertEqual(num["g1PresentationDeltaUpdateDirectInput"]["before"], 0)
        self.assertEqual(num["g1PresentationDeltaUpdateDirectInput"]["after"], 1)
        self.assertEqual(num["g1OwnerFinalConfirmationActual"]["actual"], 0)
        self.assertEqual(num["phaseBCutoverActual"]["actual"], 0)
        self.assertEqual(num["nonIncludedLiveDisplayed"]["actual"], 8)
        self.assertEqual(num["nonIncludedLivePageSwitched"]["actual"], 0)
        self.assertEqual(num["nonIncludedCandidateReflectionPatchReady"]["actual"], 21)

    def test_04_null_tokens_and_governance_strictly_enforced(self) -> None:
        m = verifier.load_manifest()
        self.assertTrue(m["nullTokensPreservation"]["allValuesStrictlyNull"])
        for grp in m["nullTokensPreservation"]["deltaAddedNullFields"].values():
            for v in grp.values():
                self.assertIsNone(v)
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["deltaOnlyNoRecreationOfPr1497"])
        for k, v in gov.items():
            if k not in ("draftOnly", "deltaOnlyNoRecreationOfPr1497", "noOverlapWithDotLane"):
                self.assertFalse(v, f"governance.{k} must be False")

    def test_05_negative_duplicate_pr_or_missing_delta_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "g1-presentation-delta-update-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["deltasSincePr1497"][2]["pr"] = 1499
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errors = verifier.verify_bundle(tmp)
            self.assertTrue(any("duplicate delta PR" in e for e in errors))
            self.assertTrue(any("delta PR set mismatch" in e for e in errors))

    def test_06_negative_non_null_or_inflated_g1_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "g1-presentation-delta-update-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            m["numerator"]["g1OwnerFinalConfirmationActual"]["actual"] = 1
            m["nullTokensPreservation"]["deltaAddedNullFields"]["fromPr1498ProductionIdentityPins"]["catalogRepositoryId"] = 12345
            mp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
            errors = verifier.verify_bundle(tmp)
            self.assertTrue(any("g1OwnerFinalConfirmationActual must stay 0/1" in e for e in errors))
            self.assertTrue(any("must remain null" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
