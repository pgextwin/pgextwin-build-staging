#!/usr/bin/env python3
"""Offline mechanical tests for the 68-doc / 84-slot EN/JA link & display verification direct-input bundle."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PACK_DIR))
import verify_clean_docs_68_en_ja_links_and_display as verifier  # noqa: E402

MANIFEST_PATH = PACK_DIR / "en-ja-link-display-verification-manifest.json"


class TestCleanDocs68EnJaLinkDisplayVerification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_84_slots_surface_breakdown_and_28_cross_repo_urls(self):
        specs = self.manifest["slotVerificationSpecs"]
        self.assertEqual(len(specs), 84)
        self.assertEqual(len({s["slotId"] for s in specs}), 84)
        self.assertEqual(len({s["docId"] for s in specs}), 68)
        self.assertEqual([s["applyOrder"] for s in specs], list(range(1, 85)))

        cov = self.manifest["coverageSummary"]
        self.assertEqual(cov["bySurface"]["build_github_markdown"], 24)
        self.assertEqual(cov["bySurface"]["catalog_github_markdown"], 16)
        self.assertEqual(cov["bySurface"]["catalog_website_docs_page"], 44)
        self.assertEqual(cov["verifiedEnJaBidirectionalSlots"], 84)
        self.assertEqual(cov["verifiedCrossRepoBuildUrls"], 28)
        self.assertEqual(cov["residualBrokenRelativeLinks"], 0)
        self.assertEqual(sum(len(s["crossRepoAbsoluteUrls"]) for s in specs), 28)

    def test_2_all_18_null_tokens_strictly_null_zero_fabrication(self):
        toks = self.manifest["nullTokensInventory"]
        self.assertEqual(len(toks), 18)
        for tok, info in toks.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])

    def test_3_verifier_passes_clean_synthetic_84_slot_post_apply_tree(self):
        with tempfile.TemporaryDirectory() as tmp:
            bdir = Path(tmp) / "build"
            cdir = Path(tmp) / "catalog"
            for repo_key, rdir in [("pgextwin/build-clean-candidate", bdir), ("pgextwin/catalog-clean-candidate", cdir)]:
                for extra in self.manifest["liveRepoAllowedTargets"][repo_key]:
                    p = rdir / extra
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text("# Live Repo Stub\n", encoding="utf-8")

            for s in self.manifest["slotVerificationSpecs"]:
                rdir = bdir if s["repo"] == "pgextwin/build-clean-candidate" else cdir
                p = rdir / s["path"]
                p.parent.mkdir(parents=True, exist_ok=True)
                links = [f"[Counterpart]({s['expectedCounterpartRelLink']})"]
                for x in s["crossRepoAbsoluteUrls"]:
                    links.append(f"[BuildDoc]({x['url']})")
                clean_h1 = verifier.TOKEN_RE.sub("SYNTHETIC_POST_APPLY_VALUE", s["h1Title"])
                content = f"# {clean_h1}\n\n" + " | ".join(links) + "\n"
                p.write_text(content, encoding="utf-8")

            res = verifier.verify_applied_dirs(self.manifest, bdir, cdir, allow_null_tokens=False)
            self.assertTrue(res["passed"], f"Expected PASS, got errors: {res['errors']}")
            self.assertEqual(res["checkedSlots"], 84)
            self.assertEqual(res["checkedCrossRepoBuildUrls"], 28)
            self.assertEqual(res["errorCount"], 0)

    def test_4_verifier_catches_leftover_token_broken_link_email_and_missing_counterpart(self):
        with tempfile.TemporaryDirectory() as tmp:
            bdir = Path(tmp) / "build"
            cdir = Path(tmp) / "catalog"
            for repo_key, rdir in [("pgextwin/build-clean-candidate", bdir), ("pgextwin/catalog-clean-candidate", cdir)]:
                for extra in self.manifest["liveRepoAllowedTargets"][repo_key]:
                    p = rdir / extra
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text("# Stub\n", encoding="utf-8")

            for s in self.manifest["slotVerificationSpecs"]:
                rdir = bdir if s["repo"] == "pgextwin/build-clean-candidate" else cdir
                p = rdir / s["path"]
                p.parent.mkdir(parents=True, exist_ok=True)
                content = f"# {s['h1Title']}\n\n[CP]({s['expectedCounterpartRelLink']})\n"
                if s["slotId"] == "pgextwin/catalog-clean-candidate:site/en/docs/terms.md":
                    content = "# Terms\n\nDate: {{EFFECTIVE_DATE}} | [Broken](no-such-file.md) | test@example.invalid\n"
                p.write_text(content, encoding="utf-8")

            res = verifier.verify_applied_dirs(self.manifest, bdir, cdir, allow_null_tokens=False)
            self.assertFalse(res["passed"])
            checks = {e["check"] for e in res["errors"]}
            self.assertIn("null_token_zero", checks)
            self.assertIn("no_personal_email", checks)
            self.assertIn("relative_link", checks)
            self.assertIn("en_ja_counterpart_link", checks)

    def test_5_numerators_and_abort_rollback_preserved(self):
        self.assertEqual(self.manifest["numerator"]["enJaLinkDisplayVerificationDirectInputBefore"], "0/1")
        self.assertEqual(self.manifest["numerator"]["enJaLinkDisplayVerificationDirectInputAfter"], "1/1")
        actual = self.manifest["actual"]
        self.assertEqual(actual["readyActual"], "14/68")
        self.assertEqual(actual["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(actual["cleanApplied"], "0/68")
        self.assertGreaterEqual(len(self.manifest["displayPassCriteria"]), 7)
        self.assertGreaterEqual(len(self.manifest["abortAndRollbackConditions"]["abortConditions"]), 3)

    def test_6_governance_safety_invariants(self):
        gov = self.manifest["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noOverlapWithDot1458Or1459Or1461OrCliInstallPlan"])
        self.assertTrue(gov["noEarlyPhaseBOrSeoOrOutreach"])
        for flag in (
            "actualApply",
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
