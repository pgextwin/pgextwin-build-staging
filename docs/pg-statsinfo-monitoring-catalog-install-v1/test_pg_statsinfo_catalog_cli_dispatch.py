#!/usr/bin/env python3
"""Static tests verifying #1857 staging Windows workflow_dispatch contract for pg_statsinfo Catalog/CLI."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
import yaml

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent
WF_PATH = ROOT_DIR / ".github" / "workflows" / "pg-statsinfo-catalog-cli-contract.yml"
EXEC_INPUT_PATH = BASE_DIR / "execution-input.json"
FORBIDDEN_TOKENS = ("hold" + "48", "private" + "-prep", "private" + "_prep", "/working_dir/", "TBD", "TODO", "FIXME")


class TestPgStatsinfoCatalogCliDispatch(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.wf_text = WF_PATH.read_text(encoding="utf-8")
        cls.wf_data = yaml.safe_load(cls.wf_text)
        cls.exec_data = json.loads(EXEC_INPUT_PATH.read_text(encoding="utf-8"))

    def test_workflow_yaml_and_staging_guard(self) -> None:
        on_section = self.wf_data.get("on") or self.wf_data.get(True)
        self.assertIn("workflow_dispatch", on_section)
        self.assertIn("expected_commit", on_section["workflow_dispatch"]["inputs"])
        job = self.wf_data["jobs"]["windows-contract"]
        self.assertEqual(job["runs-on"], "windows-2022")
        self.assertIn("pgextwin/pgextwin-build-staging", job["if"])
        self.assertIn("1504524330", job["if"])
        self.assertIn("github.sha == inputs.expected_commit", job["if"])

    def test_pins_match_execution_input_json_exactly(self) -> None:
        env = self.wf_data["jobs"]["windows-contract"]["env"]
        self.assertEqual(env["CATALOG_BASE_COMMIT"], self.exec_data["baseCommit"])
        self.assertEqual(env["CATALOG_CANDIDATE_COMMIT"], self.exec_data["reproducibleCommit"]["commit"])
        self.assertEqual(env["CATALOG_RETRY_COMMIT"], self.exec_data["retry"]["reproducibleCommit"]["commit"])
        self.assertIn("prepare_catalog_candidate.py --repo catalog-work", self.wf_text)
        self.assertIn("prepare_catalog_candidate.py --retry --repo catalog-work", self.wf_text)

    def test_required_windows_native_steps_and_receipt_upload(self) -> None:
        for required in (
            "dotnet-version: '11.0.100'",
            "test_inventory_consistency.py",
            "test_materialize_current_registry.py",
            "test_build_install_grant.py",
            "./tools/cli-fixture/run-cli-contract-fixtures.ps1",
            "./tools/cli-fixture/run-signed-feed-connection.ps1",
            "-FullRosterNativeBridge",
            "pg-statsinfo-catalog-cli-contract-",
            "pgextwin-cli-fixture-receipt.json",
        ):
            self.assertIn(required, self.wf_text)

    def test_public_safety_and_no_mojibake(self) -> None:
        self.assertNotIn("\ufffd", self.wf_text)
        lowered = self.wf_text.lower()
        for bad in FORBIDDEN_TOKENS:
            self.assertNotIn(bad.lower(), lowered, f"Workflow contains forbidden token {bad}")


if __name__ == "__main__":
    unittest.main()
