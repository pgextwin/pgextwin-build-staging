#!/usr/bin/env python3
"""Offline mechanical tests for the 6 revised ready-eligible public document drafts."""

import hashlib
import json
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "manifest.json"


class TestReady6RevisedDraftBundle(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))

    def test_1_exact_6_docs_10_slots_and_en_ja_parity(self):
        docs = self.data["documents"]
        self.assertEqual(len(docs), 6)
        doc_ids = [d["docId"] for d in docs]
        self.assertEqual(
            doc_ids,
            [
                "deprecation-en",
                "deprecation-ja",
                "code-of-conduct-en",
                "code-of-conduct-ja",
                "accessibility-en",
                "accessibility-ja",
            ],
        )
        self.assertEqual(sum(len(d["writeSlots"]) for d in docs), 10)
        slot_keys = [(s["repo"], s["path"]) for d in docs for s in d["writeSlots"]]
        self.assertEqual(len(set(slot_keys)), 10)
        self.assertEqual(sum(1 for r, _ in slot_keys if r == "pgextwin/build-clean-candidate"), 4)
        self.assertEqual(sum(1 for r, _ in slot_keys if r == "pgextwin/catalog-clean-candidate"), 6)

    def test_2_files_exist_and_sha256_bytes_lines_match_manifest(self):
        for d in self.data["documents"]:
            p = PACK_DIR / d["draftRelPath"]
            self.assertTrue(p.is_file(), f"Missing {p}")
            raw = p.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), d["sha256"])
            self.assertEqual(len(raw), d["bytes"])
            self.assertEqual(len(raw.decode("utf-8").splitlines()), d["lines"])
            self.assertNotEqual(d["sha256"], d["preRevisionSha256In1416"])

    def test_3_zero_remaining_placeholders_and_zero_personal_emails(self):
        forbidden = ["{{", "}}", "mailto:", "@", "undetermined until release publication", "正式公開まで未確定"]
        for d in self.data["documents"]:
            text = (PACK_DIR / d["draftRelPath"]).read_text(encoding="utf-8")
            for bad in forbidden:
                self.assertNotIn(bad, text, f"Forbidden substring {bad!r} found in {d['docId']}")

    def test_4_policy_content_reflected_in_en_and_ja(self):
        dep_en = (PACK_DIR / "files/shared-2repo/docs/DEPRECATION.md").read_text(encoding="utf-8")
        dep_ja = (PACK_DIR / "files/shared-2repo/docs/DEPRECATION_ja.md").read_text(encoding="utf-8")
        self.assertIn("90 days", dep_en)
        self.assertIn("urgent security issues", dep_en)
        self.assertIn("90日", dep_ja)
        self.assertIn("セキュリティ緊急時を除く", dep_ja)

        coc_en = (PACK_DIR / "files/shared-2repo/CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
        coc_ja = (PACK_DIR / "files/shared-2repo/CODE_OF_CONDUCT_ja.md").read_text(encoding="utf-8")
        self.assertIn("GitHub Discussions", coc_en)
        self.assertIn("GitHub Private Vulnerability Reporting", coc_en)
        self.assertIn("GitHub Discussions", coc_ja)
        self.assertIn("GitHub Private Vulnerability Reporting", coc_ja)

        acc_en = (PACK_DIR / "files/catalog-clean-candidate/site/en/docs/accessibility.md").read_text(encoding="utf-8")
        acc_ja = (PACK_DIR / "files/catalog-clean-candidate/site/ja/docs/accessibility.md").read_text(encoding="utf-8")
        self.assertIn("GitHub Discussions", acc_en)
        self.assertIn("GitHub Discussions", acc_ja)

    def test_5_numerators_and_actual_ready_preserved(self):
        self.assertEqual(self.data["numerator"]["revisedDraftBundleBefore"], "0/6")
        self.assertEqual(self.data["numerator"]["revisedDraftBundleAfter"], "6/6")
        self.assertEqual(self.data["actual"]["ready"], "14/68")
        self.assertEqual(self.data["actual"]["cleanApplied"], "0/68")
        self.assertEqual(self.data["actual"]["projectedReadyWhenApplied"], "20/68")

    def test_6_governance_safety_invariants(self):
        gov = self.data["governance"]
        self.assertTrue(gov["draftOnly"])
        for k, v in gov.items():
            if k != "draftOnly":
                self.assertFalse(v, f"governance.{k} must be False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
