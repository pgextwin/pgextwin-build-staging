#!/usr/bin/env python3
"""Offline mechanical tests for blocked multi-group 16 docs batch 1 (8 docs / 8 files / 8 slots)."""

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


class TestMultiGroupBatch1RevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_8_docs_4_themes_no_overlap_with_other_sets(self):
        batch = self.data["batch"]
        selected = set(batch["selectedThemes"])
        self.assertEqual(batch["selectedThemes"], ["release-notes", "security", "support", "privacy"])
        self.assertTrue(selected.isdisjoint(set(batch["excludedCliOnly28Themes"])))
        self.assertTrue(selected.isdisjoint(set(batch["excludedFixed6Themes"])))
        self.assertTrue(selected.isdisjoint(set(batch["excludedOtherMultiGroupThemesForBatch2"])))
        self.assertEqual(len(self.data["files"]), 8)

        slots = [s for f in self.data["files"] for s in f["writeSlots"]]
        self.assertEqual(len(slots), 8)
        self.assertEqual(len({s["slotId"] for s in slots}), 8)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 6)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 2)

    def test_2_all_8_files_exist_and_match_manifest_hashes(self):
        for f in self.data["files"]:
            p = PACK_DIR / f["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preRevisionSha256In1416"])

    def test_3_resolved_owner_tokens_gone_and_uninjected_tokens_all_null(self):
        resolved = set(self.data["batch"]["resolvedFixedOwnerTokensInThisBatch"])
        self.assertEqual(resolved, {"{{SECURITY_CONTACT_EMAIL}}", "{{SECURITY_RESPONSE_SLA}}", "{{PRIVACY_CONTACT_EMAIL}}"})

        uninjected = self.data["uninjectedNullTokens"]
        self.assertEqual(len(uninjected), 11)
        for tok, info in uninjected.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertTrue(info["resolutionCondition"])
            self.assertGreater(len(info["locations"]), 0, f"{tok} must list locations")

        allowed = set(uninjected.keys())
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingUninjectedTokens"])
            self.assertTrue(set(found).issubset(allowed))
            self.assertTrue(set(found).isdisjoint(resolved))

    def test_4_policy_reflected_and_no_personal_email(self):
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)
            self.assertNotIn("public URL undetermined", text)
            self.assertNotIn("公開 URL 未確定", text)

        sec_en = (PACK_DIR / "files/build-clean-candidate/SECURITY.md").read_text(encoding="utf-8")
        sec_ja = (PACK_DIR / "files/build-clean-candidate/SECURITY_ja.md").read_text(encoding="utf-8")
        self.assertIn("within 7 days (best-effort)", sec_en)
        self.assertIn("7日以内のベストエフォート", sec_ja)

        priv_en = (PACK_DIR / "files/catalog-clean-candidate/site/en/docs/privacy.md").read_text(encoding="utf-8")
        priv_ja = (PACK_DIR / "files/catalog-clean-candidate/site/ja/docs/privacy.md").read_text(encoding="utf-8")
        self.assertIn("Google Analytics 4 (GA4)", priv_en)
        self.assertIn("GitHub Discussions", priv_en)
        self.assertIn("Google Analytics 4（GA4）", priv_ja)
        self.assertIn("GitHub Discussions", priv_ja)

    def test_5_numerators_preserved(self):
        num = self.data["numerator"]
        self.assertEqual(num["multiGroupRevisedDraftBefore"], "0/16")
        self.assertEqual(num["multiGroupRevisedDraftAfter"], "8/16")
        self.assertEqual(self.data["actual"]["readyActual"], "14/68")
        self.assertEqual(self.data["actual"]["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noEarlyPhaseBOrSeoOrOutreach"])
        for flag in ("actualApply", "formalInclusion", "publication", "signing", "merge", "dispatch", "repoMutation", "upstreamSend", "externalRegistration", "githubFeatureToggle"):
            self.assertFalse(gov[flag], f"governance.{flag} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
