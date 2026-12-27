#!/usr/bin/env python3
"""Offline mechanical tests for the non-included 21 candidate-site reflection direct-input bundle."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PACK_DIR))
import verify_non_included_21_candidate_site_reflection as verifier  # noqa: E402

MANIFEST_PATH = PACK_DIR / "candidate-site-reflection-21-direct-input-manifest.json"


class TestNonIncluded21CandidateSiteReflection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_21_items_zero_overlap_and_pg_stat_kcache_excluded(self):
        items = self.manifest["items"]
        self.assertEqual(len(items), 21)
        ids = [it["id"] for it in items]
        self.assertEqual(len(set(ids)), 21)
        self.assertNotIn("pg_stat_kcache", ids)
        self.assertFalse(self.manifest["pgStatKcacheDisposition"]["includedInRemaining21"])

        existing_8 = set(self.manifest["nonOverlapAnchors"]["existingDisplayed8Ids"])
        watch_5 = set(self.manifest["nonOverlapAnchors"]["separateOfficialWatch5Ids"])
        self.assertTrue(set(ids).isdisjoint(existing_8))
        self.assertTrue(set(ids).isdisjoint(watch_5))

        for it in items:
            self.assertTrue(it["displayName"]["en"] and it["displayName"]["ja"])
            self.assertTrue(it["reason"]["en"] and it["reason"]["ja"])
            self.assertTrue(it["officialUrl"].startswith("https://"))
            self.assertEqual(len(it["targetSurfaces"]), 4)
            self.assertTrue(it["candidateReflectionInputReady"])
            self.assertFalse(it["liveDisplayedActual"])

    def test_2_all_5_catalog_preimages_verified_with_rollback(self):
        pre = self.manifest["catalogCleanCandidatePreimages"]
        self.assertEqual(len(pre), 5)
        paths = {p["destinationPath"] for p in pre}
        self.assertEqual(
            paths,
            {"site/data/not-included.json", "site/en/index.html", "site/ja/index.html", "README.md", "README_ja.md"},
        )
        for p in pre:
            self.assertEqual(p["snapshotHeadSha"], "b78fbc6174011f611ddfffd77baa3bff1e709b8a")
            self.assertEqual(len(p["sha256"]), 64)
            self.assertTrue(p["rollbackCommand"].startswith("git checkout -- "))

    def test_3_verifier_passes_clean_synthetic_29_item_candidate_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            cdir = Path(tmp) / "catalog"
            existing_8 = self.manifest["nonOverlapAnchors"]["existingDisplayed8Ids"]
            items_21 = self.manifest["items"]

            seed_p = cdir / "site/data/not-included.json"
            seed_p.parent.mkdir(parents=True, exist_ok=True)
            seed_entries = [{"id": eid} for eid in existing_8] + [{"id": it["id"]} for it in items_21]
            seed_p.write_text(json.dumps({"items": seed_entries}), encoding="utf-8")

            for rel, lang in [("site/en/index.html", "en"), ("site/ja/index.html", "ja"), ("README.md", "en"), ("README_ja.md", "ja")]:
                p = cdir / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                lines = [f"- {eid}" for eid in existing_8] + [
                    f"- {it['id']} ({it['displayName'][lang]}): {it['reason'][lang]} {it['officialUrl']}"
                    for it in items_21
                ]
                p.write_text("\n".join(lines) + "\n", encoding="utf-8")

            res = verifier.verify_candidate_site(self.manifest, cdir)
            self.assertTrue(res["passed"], f"Expected PASS, got {res['errors']}")
            self.assertEqual(res["checkedSurfaces"], 4)
            self.assertEqual(res["errorCount"], 0)

    def test_4_verifier_catches_missing_item_pg_stat_kcache_and_watch5_leak(self):
        with tempfile.TemporaryDirectory() as tmp:
            cdir = Path(tmp) / "catalog"
            seed_p = cdir / "site/data/not-included.json"
            seed_p.parent.mkdir(parents=True, exist_ok=True)
            seed_p.write_text(json.dumps({"items": [{"id": "pg_stat_kcache"}, {"id": "timescaledb"}]}), encoding="utf-8")

            for rel in ("site/en/index.html", "site/ja/index.html", "README.md", "README_ja.md"):
                p = cdir / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text("pg_stat_kcache mailto:bad@example.invalid\n", encoding="utf-8")

            res = verifier.verify_candidate_site(self.manifest, cdir)
            self.assertFalse(res["passed"])
            checks = {e["check"] for e in res["errors"]}
            self.assertIn("pg_stat_kcache_excluded", checks)
            self.assertIn("watch_5_excluded", checks)
            self.assertIn("no_personal_email", checks)
            self.assertIn("item_present", checks)

    def test_5_numerators_preserved(self):
        num = self.manifest["numerator"]
        self.assertEqual(num["candidateSiteReflectionDirectInputBefore"], "0/21")
        self.assertEqual(num["candidateSiteReflectionDirectInputAfter"], "21/21")
        self.assertEqual(num["liveDisplayedActual"], "8/29")
        self.assertEqual(num["postPhaseBCutoverTarget"], "29/29")

    def test_6_governance_safety_invariants(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["publicSafeFieldsOnly"])
        self.assertTrue(gov["noOverlapWithDot1458Or1459Or1461Or1463Or1464Or1465"])
        self.assertTrue(gov["noEarlySeoOrOutreach"])
        for flag in (
            "privateMasterTranscribed",
            "fabricatedFields",
            "actualPageSwitch",
            "liveDisplayedModified",
            "formalInclusion",
            "publication",
            "signing",
            "merge",
            "dispatch",
            "repoMutation",
            "upstreamSend",
            "externalRegistration",
            "githubFeatureToggle",
        ):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
