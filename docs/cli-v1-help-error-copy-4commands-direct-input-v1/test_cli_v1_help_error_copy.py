#!/usr/bin/env python3
"""Offline unit tests for the CLI 1.0 4-command EN/JA help & error copy direct-input bundle."""

from __future__ import annotations

import copy
import json
import pathlib
import shutil
import tempfile
import unittest

import verify_cli_v1_help_error_copy as verifier

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent


class TestCliV1HelpErrorCopy(unittest.TestCase):
    def test_01_bundle_passes_verification(self) -> None:
        self.assertEqual(verifier.verify_bundle(BUNDLE_DIR), [])

    def test_02_four_commands_en_ja_parity_and_zero_duplicates(self) -> None:
        m = verifier.load_manifest()
        cmds = [c["command"] for c in m["commands"]]
        self.assertEqual(cmds, ["list", "download", "verify", "install"])
        self.assertEqual(len(set(cmds)), 4)
        for c in m["commands"]:
            self.assertTrue(c["helpCopy"]["en"])
            self.assertTrue(c["helpCopy"]["ja"])
            for err in c["representativeErrors"]:
                self.assertTrue(err["humanCopyEn"])
                self.assertTrue(err["humanCopyJa"])

    def test_03_numerators_not_inflated(self) -> None:
        m = verifier.load_manifest()
        self.assertEqual(m["numerator"]["cliHelpErrorCopyDirectInputCommands"]["before"], 0)
        self.assertEqual(m["numerator"]["cliHelpErrorCopyDirectInputCommands"]["after"], 4)
        self.assertEqual(m["numerator"]["cliCandidateCompleteActual"]["actual"], 0)
        self.assertEqual(m["numerator"]["cleanProductionAppliedDocs"]["actual"], 0)

    def test_04_unconfirmed_release_values_strictly_null(self) -> None:
        m = verifier.load_manifest()
        reg = m["unconfirmedValuesNullRegistry"]
        for key in ("CLI_EXE_URL", "CLI_RELEASE_TAG", "CLI_SHA256", "CLI_VERSION", "cliLocaleSelectionMechanism"):
            self.assertIsNone(reg[key]["value"])
            self.assertTrue(reg[key]["resolutionCondition"])

    def test_05_negative_fabricated_option_and_duplicate_command_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "cli-v1-help-error-copy-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            bad = copy.deepcopy(m)
            bad["commands"][0]["realOptions"].append("--lang ja")
            bad["commands"][3]["command"] = "verify"
            mp.write_text(json.dumps(bad, ensure_ascii=False), encoding="utf-8")
            errors = verifier.verify_bundle(tmp)
            self.assertTrue(any("fabricated option" in e for e in errors))
            self.assertTrue(any("duplicate command" in e for e in errors))

    def test_06_negative_non_null_cli_version_and_inflated_candidate_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = pathlib.Path(td) / "bundle"
            shutil.copytree(BUNDLE_DIR, tmp)
            mp = tmp / "cli-v1-help-error-copy-manifest.json"
            m = json.loads(mp.read_text(encoding="utf-8"))
            m["unconfirmedValuesNullRegistry"]["CLI_VERSION"]["value"] = "1.0.0"
            m["numerator"]["cliCandidateCompleteActual"]["actual"] = 1
            mp.write_text(json.dumps(m, ensure_ascii=False), encoding="utf-8")
            errors = verifier.verify_bundle(tmp)
            self.assertTrue(any("CLI_VERSION.value must remain null" in e for e in errors))
            self.assertTrue(any("cliCandidateCompleteActual must stay 0/1" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
