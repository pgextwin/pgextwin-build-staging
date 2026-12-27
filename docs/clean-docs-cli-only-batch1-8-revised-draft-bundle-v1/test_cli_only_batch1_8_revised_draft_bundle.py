#!/usr/bin/env python3
"""Offline mechanical tests for cli_1_0_release-only batch 1 (8 docs / 10 files / 16 slots)."""

import hashlib
import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ALLOWED_CLI_TOKENS = {
    "{{CLI_EXE_URL}}",
    "{{CLI_RELEASE_TAG}}",
    "{{CLI_SHA256}}",
    "{{CLI_VERSION}}",
}


class TestCliOnlyBatch1RevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_8_docs_4_themes_10_files_16_slots(self):
        batch = self.data["batch"]
        self.assertEqual(batch["selectedThemes"], ["website-copy", "install", "issue-templates", "versioning"])
        self.assertEqual(batch["selectedDocCount"], 8)
        self.assertEqual(len(batch["selectedDocIds"]), 8)

        files = self.data["files"]
        self.assertEqual(len(files), 10)
        doc_ids_from_files = {f["docId"] for f in files}
        self.assertEqual(doc_ids_from_files, set(batch["selectedDocIds"]))

        slots = [s for f in files for s in f["writeSlots"]]
        self.assertEqual(len(slots), 16)
        self.assertEqual(len({s["slotId"] for s in slots}), 16)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/build-clean-candidate"), 6)
        self.assertEqual(sum(1 for s in slots if s["repo"] == "pgextwin/catalog-clean-candidate"), 10)

    def test_2_all_10_files_exist_and_match_manifest_hashes(self):
        for f in self.data["files"]:
            p = PACK_DIR / f["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), f["sha256"])
            self.assertEqual(len(raw), f["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), f["lines"])
            self.assertNotEqual(f["sha256"], f["preRevisionSha256In1416"])

    def test_3_only_uninjected_cli_tokens_remain_and_all_null(self):
        uninjected = self.data["uninjectedCli10Values"]
        self.assertEqual(set(uninjected.keys()), ALLOWED_CLI_TOKENS)
        for tok, info in uninjected.items():
            self.assertIsNone(info["value"], f"{tok} must stay null")
            self.assertEqual(info["status"], "UNINJECTED_NULL")
            self.assertGreater(len(info["locations"]), 0, f"{tok} must list injection locations")

        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            found = sorted(set(TOKEN_RE.findall(text)))
            self.assertEqual(found, f["remainingCliTokens"])
            self.assertTrue(set(found).issubset(ALLOWED_CLI_TOKENS))

    def test_4_policy_alignment_and_no_stale_url_or_personal_email(self):
        for f in self.data["files"]:
            text = (PACK_DIR / f["draftRelPath"]).read_text(encoding="utf-8")
            self.assertNotIn("public URL undetermined", text)
            self.assertNotIn("公開 URL 未確定", text)
            self.assertNotIn("mailto:", text)
            self.assertNotIn("@", text)

        bug_en = (PACK_DIR / "files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_en.md").read_text(encoding="utf-8")
        bug_ja = (PACK_DIR / "files/shared-2repo/.github/ISSUE_TEMPLATE/bug_report_ja.md").read_text(encoding="utf-8")
        self.assertIn("GitHub Private Vulnerability Reporting", bug_en)
        self.assertIn("within 7 days", bug_en)
        self.assertIn("GitHub Private Vulnerability Reporting", bug_ja)
        self.assertIn("7日以内", bug_ja)

        ver_en = (PACK_DIR / "files/shared-2repo/docs/VERSIONING.md").read_text(encoding="utf-8")
        ver_ja = (PACK_DIR / "files/shared-2repo/docs/VERSIONING_ja.md").read_text(encoding="utf-8")
        self.assertIn("90-day advance notice", ver_en)
        self.assertIn("事前告知90日", ver_ja)

    def test_5_numerators_preserved(self):
        self.assertEqual(self.data["numerator"]["revisedDraftBundleBefore"], "0/8")
        self.assertEqual(self.data["numerator"]["revisedDraftBundleAfter"], "8/8")
        self.assertEqual(self.data["actual"]["readyActual"], "14/68")
        self.assertEqual(self.data["actual"]["readyProjectedWithFixed6"], "20/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        for k, v in gov.items():
            if k != "draftOnly":
                self.assertFalse(v, f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
