#!/usr/bin/env python3
"""Offline unit test suite for non-included 21 items EN/JA display verification direct-input bundle."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
if str(PACK_DIR) not in sys.path:
    sys.path.insert(0, str(PACK_DIR))

import verify_not_included_21_en_ja_display as verifier


class TestNotIncluded21EnJaDisplayVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = verifier.load_manifest()

    def test_01_manifest_numerators_and_21x_en_ja_coverage(self) -> None:
        m = self.manifest
        self.assertEqual(m["schema"], "pgextwin.not_included_21_en_ja_display_verification_direct_input.v1")
        num = m["numerator"]
        self.assertEqual(num["nonIncludedEnJaDisplayVerificationDirectInput"], {"before": 0, "after": 1, "denominator": 1})
        self.assertEqual(num["nonIncludedCandidateReflectionDirectInput"], {"actual": 21, "denominator": 21, "sourcePR": 1468})
        self.assertEqual(num["nonIncludedLiveDisplayed"], {"actual": 8, "denominator": 29, "postPhaseBTarget": 29, "inflated": False})
        self.assertEqual(num["nonIncludedLivePageSwitched"], {"actual": 0, "denominator": 21, "inflated": False})

        cov = m["coverageSummary"]
        self.assertEqual(cov["targetItemCount"], 21)
        self.assertEqual(cov["languages"], ["en", "ja"])
        self.assertEqual(cov["itemLanguageCheckEntries"], 42)
        self.assertEqual(cov["itemSurfacePairs"], 84)
        self.assertEqual(len(cov["existingDisplayedPreservedIds"]), 8)
        self.assertEqual(cov["postCutoverExpectedTotalDisplayed"], 29)
        self.assertEqual(len(cov["excludedOfficialWatch5Ids"]), 5)
        self.assertEqual(cov["excludedPgStatKcacheId"], "pg_stat_kcache")

    def test_02_static_manifest_zero_duplicates_zero_missing_public_safe_only(self) -> None:
        errors = verifier.verify_static_manifest(self.manifest)
        self.assertEqual(errors, [], f"Static manifest check failed: {errors}")

    def test_03_preimage_inventory_matches_5_catalog_files(self) -> None:
        pres = self.manifest["catalogCleanCandidatePreimages"]
        self.assertEqual(len(pres), 5)
        paths = [p["destinationPath"] for p in pres]
        self.assertEqual(
            paths,
            [
                "site/data/not-included.json",
                "site/en/index.html",
                "site/ja/index.html",
                "README.md",
                "README_ja.md",
            ],
        )
        for p in pres:
            self.assertEqual(p["snapshotHeadSha"], "b78fbc6174011f611ddfffd77baa3bff1e709b8a")
            self.assertEqual(len(p["sha256"]), 64)
            self.assertGreater(p["bytes"], 0)
            self.assertTrue(p["rollbackCommand"].startswith("git checkout -- "))

    def test_04_synthetic_post_cutover_29_items_4_surfaces_pass(self) -> None:
        with tempfile.TemporaryDirectory(prefix="not-inc-21-pass-") as tmp:
            root = Path(tmp)
            verifier.build_synthetic_post_cutover_repo(self.manifest, root)
            errors = verifier.verify_post_cutover_display(self.manifest, root)
            self.assertEqual(errors, [], f"Synthetic clean post-cutover check failed: {errors}")

    def test_05_negative_detection_duplicate_missing_leaks_and_private_fields(self) -> None:
        with tempfile.TemporaryDirectory(prefix="not-inc-21-fail-") as tmp:
            root = Path(tmp)
            verifier.build_synthetic_post_cutover_repo(self.manifest, root)

            # 1. Inject duplicate ID, remove one item, and add a private-master key in not-included.json
            seed_path = root / "site/data/not-included.json"
            seed = json.loads(seed_path.read_text(encoding="utf-8"))
            seed["items"][0]["privateInternalNote"] = "must-fail"
            seed["items"].pop()  # missing pg_net
            seed["items"].append(seed["items"][0])  # duplicate pgroonga
            seed_path.write_text(json.dumps(seed, ensure_ascii=False, indent=2), encoding="utf-8")

            # 2. Inject pg_stat_kcache, official-watch-5 (timescaledb), {{TOKEN}}, and mailto: into rendered surfaces
            en_html = root / "site/en/index.html"
            en_html.write_text(
                en_html.read_text(encoding="utf-8") + "\npg_stat_kcache timescaledb {{CLI_VERSION}} mailto:bad@example.com\n",
                encoding="utf-8",
            )

            # 3. Break a JA reason on README_ja.md
            ja_readme = root / "README_ja.md"
            ja_readme.write_text(ja_readme.read_text(encoding="utf-8").replace("Windows/MSVCでの宣言と整数境界の上流修正待ちです。", "BROKEN"), encoding="utf-8")

            errors = verifier.verify_post_cutover_display(self.manifest, root)
            joined = "\n".join(errors)
            self.assertIn("duplicate id", joined)
            self.assertIn("non-public-safe keys", joined)
            self.assertIn("missing items", joined)
            self.assertIn("pg_stat_kcache", joined)
            self.assertIn("timescaledb", joined)
            self.assertIn("unresolved token", joined)
            self.assertIn("mailto leak", joined)
            self.assertIn("README_ja.md missing semver (ja) reason", joined)

    def test_06_governance_and_dot_non_overlap_guardrails(self) -> None:
        gov = self.manifest["governance"]
        for key, val in gov.items():
            self.assertFalse(val, f"Governance flag {key} must be False")
        excluded = self.manifest["nonOverlapWithDotLane"]["excludedDotPRs"]
        for dot_pr in (1458, 1459, 1461, 1463, 1464, 1465, 1467):
            self.assertIn(dot_pr, excluded)


if __name__ == "__main__":
    unittest.main()
