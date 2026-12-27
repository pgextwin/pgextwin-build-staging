#!/usr/bin/env python3
"""Offline mechanical tests for the 68-doc cross-repo relative link adjustment direct-input bundle."""

import hashlib
import json
import posixpath
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "cross-repo-links-adjustment-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")

ALLOWED_CATALOG_LOCAL_TARGETS = {
    "README.md",
    "README_ja.md",
    "CHANGELOG.md",
    "CHANGELOG_ja.md",
    "CODE_OF_CONDUCT.md",
    "CODE_OF_CONDUCT_ja.md",
    "docs/DEPRECATION.md",
    "docs/DEPRECATION_ja.md",
    "docs/VERSIONING.md",
    "docs/VERSIONING_ja.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/PULL_REQUEST_TEMPLATE_ja.md",
    ".github/ISSUE_TEMPLATE/bug_report_en.md",
    ".github/ISSUE_TEMPLATE/bug_report_ja.md",
    ".github/ISSUE_TEMPLATE/feature_request_en.md",
    ".github/ISSUE_TEMPLATE/feature_request_ja.md",
}


class TestCrossRepoLinksAdjustmentDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_28_adjustments_across_8_catalog_files(self):
        adjs = self.data["adjustments"]
        files = self.data["adjustedFiles"]
        self.assertEqual(len(adjs), 28)
        self.assertEqual(len(files), 8)
        self.assertEqual(sum(f["adjustedLinkCount"] for f in files), 28)
        self.assertEqual(self.data["breakdown"]["absoluteBuildRepoUrlCount"], 28)
        self.assertEqual(self.data["breakdown"]["residualBrokenRelativeLinksAfterApply"], 0)
        for a in adjs:
            self.assertEqual(a["adjustmentType"], "ABSOLUTE_BUILD_REPO_URL")
            self.assertTrue(a["adjustedHref"].startswith("https://github.com/pgextwin/build/blob/main/"))
            self.assertTrue(a["verifiedBuildTargetSlotId"].startswith("pgextwin/build-clean-candidate:"))

    def test_2_all_8_adjusted_files_exist_match_hashes_and_zero_broken_relative_links(self):
        for f in self.data["adjustedFiles"]:
            p = PACK_DIR / f["adjustedDraftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preAdjustmentSha256"])

            text = raw.decode("utf-8")
            cur_dir = posixpath.dirname(f["path"])
            for m in MD_LINK_RE.finditer(text):
                href = m.group(2).strip()
                if href.startswith(("http://", "https://", "#", "{{", "mailto:")):
                    continue
                resolved = posixpath.normpath(posixpath.join(cur_dir, href.split("#")[0].split("?")[0]))
                self.assertIn(
                    resolved,
                    ALLOWED_CATALOG_LOCAL_TARGETS,
                    f"Unresolved relative link {href} -> {resolved} in {f['slotId']}",
                )

    def test_3_null_tokens_strictly_preserved_no_fabrication(self):
        null_toks = self.data["remainingNullTokensInAdjusted8Files"]
        self.assertEqual(
            set(null_toks.keys()),
            {"{{CLI_VERSION}}", "{{RELEASE_TAG}}", "{{RELEASE_DATE}}", "{{CLI_RELEASE_VERSION}}"},
        )
        for tok, info in null_toks.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")

        self.assertEqual(len(self.data["all18NullTokensAcross68DocsPreserved"]), 18)

        for f in self.data["adjustedFiles"]:
            text = (PACK_DIR / f["adjustedDraftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingNullTokens"])
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)

    def test_4_en_ja_counterparts_intact(self):
        expected_cp = {
            "changelog-en": "CHANGELOG_ja.md",
            "changelog-ja": "CHANGELOG.md",
            "code-of-conduct-en": "CODE_OF_CONDUCT_ja.md",
            "code-of-conduct-ja": "CODE_OF_CONDUCT.md",
            "deprecation-en": "DEPRECATION_ja.md",
            "deprecation-ja": "DEPRECATION.md",
            "versioning-en": "VERSIONING_ja.md",
            "versioning-ja": "VERSIONING.md",
        }
        for f in self.data["adjustedFiles"]:
            text = (PACK_DIR / f["adjustedDraftRelPath"]).read_text(encoding="utf-8")
            self.assertIn(expected_cp[f["docId"]], text)

    def test_5_numerators_preserved(self):
        actual = self.data["actual"]
        self.assertEqual(actual["revisedDraftIntegrationDocs"], "68/68")
        self.assertEqual(actual["revisedDraftIntegrationSlots"], "84/84")
        self.assertEqual(actual["readyActual"], "14/68")
        self.assertEqual(actual["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(actual["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["noOverlapWithDot1452Or1454Or1457"])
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
