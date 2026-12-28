import json
import pathlib
import unittest
import yaml

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "parquet-fdw-win32-probe.yml"
INPUT_PATH = REPO_ROOT / "candidate" / "parquet-fdw-win32" / "input.json"
PROBE_PS1_PATH = REPO_ROOT / "candidate" / "parquet-fdw-win32" / "probe.ps1"

FORBIDDEN_TOKENS = [
    "hold48",
    "private-prep",
    "/working_dir/",
    "TBD",
    "[Insert",
    "\ufffd",
    "s3://",
    "aws_access_key",
]


class TestParquetFdwWin32Probe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wf_text = WORKFLOW_PATH.read_text(encoding="utf-8")
        cls.wf = yaml.safe_load(cls.wf_text)
        cls.inp_text = INPUT_PATH.read_text(encoding="utf-8")
        cls.inp = json.loads(cls.inp_text)
        cls.ps1_text = PROBE_PS1_PATH.read_text(encoding="utf-8")

    def test_workflow_structure_and_security(self):
        # PyYAML parses bare `on` key as boolean True
        triggers = self.wf.get("on", self.wf.get(True))
        self.assertIsInstance(triggers, dict)
        self.assertEqual(list(triggers.keys()), ["workflow_dispatch"])

        inputs = triggers["workflow_dispatch"]["inputs"]
        self.assertIn("pg_major", inputs)
        self.assertIn("expected_commit", inputs)
        self.assertTrue(inputs["pg_major"]["required"])
        self.assertEqual(str(inputs["pg_major"]["default"]), "17")
        self.assertTrue(inputs["expected_commit"]["required"])

        self.assertEqual(self.wf["permissions"], {"contents": "read"})
        job = self.wf["jobs"]["probe"]
        self.assertEqual(job["runs-on"], "windows-2022")

        steps = job["steps"]
        upload_steps = [s for s in steps if "upload-artifact" in str(s.get("uses", ""))]
        self.assertEqual(len(upload_steps), 1)
        upload = upload_steps[0]
        self.assertEqual(upload["if"], "${{ always() }}")
        self.assertEqual(upload["with"]["path"], "${{ runner.temp }}/candidate-probe-receipt.json")
        self.assertEqual(upload["with"]["if-no-files-found"], "error")

    def test_input_json_and_probe_script_contracts(self):
        self.assertEqual(self.inp["extension"], "parquet_fdw")
        self.assertEqual(self.inp["upstream"]["pinnedTag"], "v0.2.1")
        self.assertEqual(
            self.inp["upstream"]["pinnedCommit"],
            "086e567bdb0f2ce33602e9d290172c93e5053988",
        )
        self.assertTrue(self.inp["smokeFixture"]["localOnly"])
        self.assertFalse(self.inp["smokeFixture"]["externalCloudAllowed"])

        guards = self.inp["safetyGuards"]
        for key in ("candidateOnly", "receiptOnlyUpload", "noBinaryUpload", "noFormalInclusion", "noSigning"):
            self.assertTrue(guards[key], f"safetyGuards.{key} must be True")

        for required_field in (
            "local_parquet_read_ok",
            "type_conversion_ok",
            "predicate_pushdown_ok",
            "dll_imports_verified",
            "create_extension_ok",
            "license_files_present",
            "scratch_cleaned",
        ):
            self.assertIn(required_field, self.ps1_text)

    def test_no_mojibake_or_forbidden_tokens(self):
        for label, content in (
            ("workflow", self.wf_text),
            ("input.json", self.inp_text),
            ("probe.ps1", self.ps1_text),
        ):
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {label}")


if __name__ == "__main__":
    unittest.main()
