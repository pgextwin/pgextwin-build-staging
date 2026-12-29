#!/usr/bin/env python3
"""Static tests verifying #1905 + #1906 alignment for staging PostgreSQL auto-resolution switch."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FLEET_WF = ROOT / ".github" / "workflows" / "fleet-rehearsal.yml"
TOKENIZER_WF = ROOT / ".github" / "workflows" / "pg_tokenizer-candidate.yml"
AUTO_RES_WF = ROOT / ".github" / "workflows" / "postgresql-auto-resolution.yml"
INSTALL_PS1 = ROOT / "scripts" / "install-postgresql.ps1"
CHECK_PY = ROOT / "scripts" / "check_postgresql_update.py"
OLD_DUP_PY = ROOT / "scripts" / "warn_postgresql_pin_diff.py"
APPLY_MD = ROOT / "docs" / "postgresql-auto-resolution-wf-switch-apply-v1" / "POSTGRESQL-AUTO-RESOLUTION-WF-SWITCH-APPLY.md"
DISPATCH_JSON = ROOT / "docs" / "postgresql-auto-resolution-wf-switch-apply-v1" / "staging-wf-pg-auto-resolution-dispatch-input.json"

FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")
SHA256_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")


class TestStagingWfPgAutoResolutionSwitch(unittest.TestCase):
    def test_duplicate_warn_script_removed_and_1905_script_present(self) -> None:
        self.assertFalse(OLD_DUP_PY.exists(), "Duplicate scripts/warn_postgresql_pin_diff.py must be removed")
        self.assertTrue(CHECK_PY.is_file(), "Canonical scripts/check_postgresql_update.py from #1905 must exist")

    def test_fleet_rehearsal_and_install_ps1_switched(self) -> None:
        wf = FLEET_WF.read_text(encoding="utf-8")
        ps1 = INSTALL_PS1.read_text(encoding="utf-8")
        self.assertIn("scripts/check_postgresql_update.py --metadata metadata/postgresql.json", wf)
        self.assertIn("./scripts/install-postgresql.ps1 -Major $m.major -TestPort $m.testPort", wf)
        self.assertNotIn("-ChocolateyVersion $m.chocolateyVersion", wf)

        self.assertIn("resolve-postgresql.ps1", ps1)
        self.assertIn("download --major $Major --dest-dir $dest --receipt $receiptPath", ps1)
        self.assertIn("check_postgresql_update.py", ps1)
        self.assertNotIn("warn_postgresql_pin_diff.py", ps1)
        self.assertNotIn("choco install", ps1.lower())
        self.assertNotIn("get.enterprisedb.com/postgresql/postgresql-", ps1.lower())

    def test_pg_tokenizer_candidate_switched_and_aligned(self) -> None:
        wf = TOKENIZER_WF.read_text(encoding="utf-8")
        self.assertIn("scripts/check_postgresql_update.py --metadata metadata/postgresql.json", wf)
        self.assertIn("./scripts/resolve-postgresql.ps1 download --major ${{ matrix.pg }} --dest-dir $dest --receipt $receipt", wf)
        self.assertNotIn("warn_postgresql_pin_diff.py", wf)
        self.assertNotIn("choco install", wf.lower())
        self.assertNotIn("choco_version", wf)

    def test_auto_resolution_workflow_aligned_with_1905(self) -> None:
        wf = AUTO_RES_WF.read_text(encoding="utf-8")
        self.assertIn("scripts/check_postgresql_update.py", wf)
        self.assertIn("tests/test_check_postgresql_update.py", wf)

    def test_dispatch_direct_input_and_public_safety(self) -> None:
        md = APPLY_MD.read_text(encoding="utf-8")
        js_text = DISPATCH_JSON.read_text(encoding="utf-8")
        data = json.loads(js_text)

        self.assertTrue(data["draftOnly"])
        self.assertFalse(data["formalProductionBuildTouched"])
        self.assertFalse(data["pr1908Touched"])
        self.assertFalse(data["fabricatedShaValues"])
        self.assertEqual(data["alignment"]["ciWarningScript"], "scripts/check_postgresql_update.py")
        self.assertEqual(data["progressTracking"]["internalDirectInput"], "1/1")
        self.assertEqual(data["progressTracking"]["parentPostgreSqlAcquisitionBeforeDispatch"], "3/5")
        self.assertEqual(data["progressTracking"]["parentPostgreSqlAcquisitionAfterMuseDispatchPass"], "4/5")

        primary = data["singleWorkflowDispatchVerification"]["recommendedPrimary"]
        self.assertEqual(primary["workflowFile"], ".github/workflows/pg_tokenizer-candidate.yml")
        self.assertEqual(primary["inputs"]["pg_major"], "18")
        self.assertGreaterEqual(len(primary["expectedResults"]), 4)

        for label, text in (("md", md), ("json", js_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            self.assertIsNone(SHA256_RE.search(text), f"{label} must not hardcode/fabricate 64-hex SHA256 values")
            lowered = text.lower()
            for bad in FORBIDDEN_TOKENS:
                self.assertNotIn(bad.lower(), lowered, f"{label} contains forbidden token {bad}")



    def test_pg_tokenizer_adapter_presence_guard_and_self_contained_smoke(self) -> None:
        wf = TOKENIZER_WF.read_text(encoding="utf-8")
        self.assertIn("id: adapter_check", wf)
        self.assertIn("steps.adapter_check.outputs.present != 'true'", wf)
        self.assertIn("steps.adapter_check.outputs.present == 'true'", wf)
        self.assertIn("SELECT version();", wf)
        self.assertIn("pg-auto-resolution-wf-switch-receipt", wf)


if __name__ == "__main__":
    unittest.main()
