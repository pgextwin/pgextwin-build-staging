#!/usr/bin/env python3
"""Offline unit tests for the CLI 1.0 EN/JA Release Notes direct-input bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_cli_v1_release_notes as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestCliV1ReleaseNotes(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_en_ja_parity_and_ten_null_tokens_preserved(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual([d["lang"] for d in m["draftFiles"]], ["en", "ja"])
        self.assertEqual(len(m["unconfirmedNullTokens"]), 10)
        for tok, info in m["unconfirmedNullTokens"].items():
            self.assertIsNone(info["value"], f"{tok} must remain null")

    def test_03_numerators_not_inflated(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["cliV1ReleaseNotesDirectInput"]["before"], 0)
        self.assertEqual(m["numerator"]["cliV1ReleaseNotesDirectInput"]["after"], 1)
        self.assertEqual(m["numerator"]["cliCandidateCompleteActual"]["actual"], 0)
        self.assertEqual(m["numerator"]["cleanProductionAppliedDocs"]["actual"], 0)
        self.assertEqual(m["numerator"]["actualGithubReleaseCreated"]["actual"], 0)

    def test_04_governance_flags_enforced(self) -> None:
        m = verifier.load_manifest()
        gov = m["governance"]
        self.assertTrue(gov["draftOnly"])
        self.assertTrue(gov["realContractOnlyNoOverpromising"])
        for k, v in gov.items():
            if k not in ("draftOnly", "realContractOnlyNoOverpromising", "allUnconfirmedValuesStrictlyNull"):
                self.assertFalse(v, f"governance.{k} must be False")

    def test_05_negative_non_null_token_and_fabricated_flag_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "cli-v1-release-notes-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["unconfirmedNullTokens"]["{{CLI_VERSION}}"]["value"] = "1.0.0"
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            en_doc = tmp / "drafts/CLI-V1-RELEASE-NOTES-EN.md"
            en_doc.write_text(en_doc.read_text(encoding="utf-8") + "\nUse --lang ja\n", encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("must remain null" in e for e in errs))
            self.assertTrue(any("forbidden text '--lang'" in e for e in errs))

    def test_06_negative_missing_token_or_mailto_in_ja_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            ja_doc = tmp / "drafts/CLI-V1-RELEASE-NOTES-JA.md"
            txt = ja_doc.read_text(encoding="utf-8").replace("{{CLI_SHA256}}", "deadbeef") + "\nmailto:x@example.com\n"
            ja_doc.write_text(txt, encoding="utf-8")
            errs = verifier.verify_bundle(tmp)
            self.assertTrue(any("missing registered null tokens" in e for e in errs))
            self.assertTrue(any("forbidden text 'mailto:'" in e for e in errs))


if __name__ == "__main__":
    unittest.main()
