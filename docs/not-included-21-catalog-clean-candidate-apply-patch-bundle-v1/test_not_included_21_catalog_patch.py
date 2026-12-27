#!/usr/bin/env python3
"""Offline unit tests for non-included 21 catalog-clean-candidate apply patch bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_not_included_21_catalog_patch as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestNotIncluded21CatalogPatchBundle(unittest.TestCase):
    def test_01_offline_manifest_and_patch_pass(self) -> None:
        errors = verifier.verify_manifest_and_patch(BUNDLE_DIR)
        self.assertEqual(errors, [])

    def test_02_exact_21_items_zero_duplicates_and_en_ja_parity(self) -> None:
        m = verifier.load_manifest()
        items = m["items"]
        self.assertEqual(len(items), 21)
        ids = [it["id"] for it in items]
        self.assertEqual(len(set(ids)), 21)
        for it in items:
            self.assertIn(f"(Last checked: {it['lastReviewedOn']})", it["enLineRendered"])
            self.assertIn(f"（最終確認日: {it['lastReviewedOn']}）", it["jaLineRendered"])
            self.assertEqual(
                it["targetSurfaces"],
                ["site/en/index.html", "site/ja/index.html", "README.md", "README_ja.md"],
            )

    def test_03_numerators_and_reference_prs_not_inflated(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["nonIncludedCandidateReflectionPatchReady"]["before"], 0)
        self.assertEqual(m["numerator"]["nonIncludedCandidateReflectionPatchReady"]["after"], 21)
        self.assertEqual(m["numerator"]["nonIncludedLiveDisplayed"]["actual"], 8)
        self.assertEqual(m["numerator"]["nonIncludedLiveDisplayed"]["denominator"], 29)
        self.assertEqual(m["numerator"]["nonIncludedLivePageSwitched"]["actual"], 0)
        self.assertEqual(m["sourceRefs"]["applyDraftBundlePR"], 1433)
        self.assertEqual(m["sourceRefs"]["candidateReflectionDirectInputPR"], 1468)
        self.assertEqual(m["sourceRefs"]["enJaDisplayVerificationDirectInputPR"], 1474)

    def test_04_governance_and_null_policy_enforced(self) -> None:
        m = verifier.load_manifest()
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["publicSafeFieldsOnly"])
        for k, v in gov.items():
            if k not in ("draftOnly", "publicSafeFieldsOnly"):
                self.assertFalse(v, f"governance.{k} must be False")
        null_pol = m["unconfirmedValuesNullPolicy"]
        for k in (
            "liveCutoverExecutedAtJst",
            "livePageSwitchPublishedAtJst",
            "livePagesDeploymentUrlAfterCutover",
            "livePostApplyCommitSha",
        ):
            self.assertIsNone(null_pol[k])

    def test_05_negative_duplicate_id_and_forbidden_leak_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_bundle = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp_bundle)
            mp = tmp_bundle / "not-included-21-catalog-clean-candidate-patch-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["items"][1]["id"] = bad["items"][0]["id"]
            bad["items"][2]["reason"]["en"] += " pg_stat_kcache"
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errors = verifier.verify_manifest_and_patch(tmp_bundle)
            self.assertTrue(any("duplicate item id" in e for e in errors))
            self.assertTrue(any("forbidden token" in e for e in errors))

    def test_06_negative_tampered_patch_and_non_null_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp_bundle = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp_bundle)
            mp = tmp_bundle / "not-included-21-catalog-clean-candidate-patch-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            m["unconfirmedValuesNullPolicy"]["livePostApplyCommitSha"] = "deadbeef"
            mp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
            pf = tmp_bundle / m["patchBundle"]["patchPath"]
            pf.write_text(pf.read_text(encoding="utf-8") + "\n# tamper\n", encoding="utf-8")
            errors = verifier.verify_manifest_and_patch(tmp_bundle)
            self.assertTrue(any("must remain null" in e for e in errors))
            self.assertTrue(any("patchSha256 mismatch" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
