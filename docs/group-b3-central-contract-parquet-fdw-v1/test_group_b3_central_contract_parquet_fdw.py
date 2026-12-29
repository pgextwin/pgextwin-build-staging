import json
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "group-b3-central-contract-parquet-fdw-v1"
MD_PATH = DOC_DIR / "GROUP-B3-CENTRAL-CONTRACT-PARQUET-FDW.md"
JSON_PATH = DOC_DIR / "group-b3-central-contract-parquet-fdw.json"
VALIDATOR_PATH = REPO_ROOT / "scripts" / "validate-test-contract.py"
SCHEMA_PATH = REPO_ROOT / "schema" / "test-contract.schema.json"

FORBIDDEN_TOKENS = [
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working" + "_dir/",
    "T" + "BD",
    "[In" + "sert",
    "\ufffd",
]


class TestGroupB3CentralContractParquetFdw(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_progress_selection_audit_and_safety_guards(self):
        prog = self.data["progress"]
        self.assertEqual(prog["b3CentralCandidateReadyBefore"], "0/4")
        self.assertEqual(prog["b3CentralCandidateReadyAfter"], "1/4")
        self.assertEqual(prog["completedId"], "parquet_fdw")
        self.assertEqual(prog["formalGroupBCandidatesUnchanged"], "14/26")
        self.assertEqual(prog["formalB3Unchanged"], "0/4")
        self.assertEqual(
            set(prog["b3SelectionAudit"].keys()),
            {"parquet_fdw", "parquet_s3_fdw", "pg_parquet", "pg_mooncake"},
        )

        guards = self.data["safetyGuards"]
        self.assertTrue(guards["draftOnly"])
        self.assertTrue(guards["publicSafeOnly"])
        for false_key in ("dispatched", "merged", "published", "formallyIncluded", "signed", "upstreamSent"):
            self.assertFalse(guards[false_key], f"safetyGuards.{false_key} must be False")

        non_overlap = self.data["nonOverlapPolicy"]
        self.assertEqual(
            set(non_overlap["excludedDotScope"]),
            {"vectorscale", "pg_parquet", "pg_jsonschema", "pg_graphql"},
        )
        self.assertFalse(non_overlap["sharedScriptsModified"])
        self.assertFalse(non_overlap["formalExtensionsDirModified"])

    def test_parquet_fdw_pins_adapter_and_smoke_sql(self):
        cand = self.data["candidate"]
        self.assertEqual(cand["id"], "parquet_fdw")
        self.assertEqual(cand["upstream"]["pinnedTag"], "v0.2.1")
        self.assertEqual(cand["upstream"]["pinnedCommit"], "086e567bdb0f2ce33602e9d290172c93e5053988")
        self.assertEqual(cand["license"]["upstreamLicenseBlob"], "b4eb36cd22257ba23aa743994430982b26a44ac4")
        self.assertGreaterEqual(len(cand["unverifiedItems"]), 4)

        paths = cand["centralContractPaths"]
        for key, rel_path in paths.items():
            full = REPO_ROOT / rel_path
            self.assertTrue(full.is_file(), f"Missing parquet_fdw.{key}: {rel_path}")

        adapter_text = (REPO_ROOT / paths["adapter"]).read_text(encoding="utf-8")
        for param in ("$PgRoot", "$UpstreamDir", "$BuildOutputDir", "$PostgreSqlMajor"):
            self.assertIn(param, adapter_text, f"adapter.ps1 missing central param {param}")

        smoke_sql = (REPO_ROOT / paths["smokeSql"]).read_text(encoding="utf-8")
        for marker in (
            "CREATE EXTENSION parquet_fdw",
            "local_parquet_read_ok=",
            "type_conversion_ok=",
            "predicate_pushdown_ok=",
            "multifile_read_ok=",
            "DROP EXTENSION parquet_fdw CASCADE",
        ):
            self.assertIn(marker, smoke_sql, f"smoke.sql missing required check {marker}")

    def test_validate_test_contract_v2_against_repo_schema(self):
        self.assertTrue(VALIDATOR_PATH.is_file())
        self.assertTrue(SCHEMA_PATH.is_file())

        paths = self.data["candidate"]["centralContractPaths"]
        cand_dir = (REPO_ROOT / paths["extensionTemplate"]).parent
        cmd = [
            sys.executable,
            str(VALIDATOR_PATH),
            "--schema",
            str(SCHEMA_PATH),
            "--contract",
            str(REPO_ROOT / paths["testContract"]),
            "--extension-config",
            str(REPO_ROOT / paths["extensionTemplate"]),
            "--repository-root",
            str(cand_dir),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertEqual(
            proc.returncode,
            0,
            f"validate-test-contract.py failed for parquet_fdw:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )

    def test_public_safety_and_no_mojibake(self):
        all_files = [MD_PATH, JSON_PATH]
        for rel_path in self.data["candidate"]["centralContractPaths"].values():
            all_files.append(REPO_ROOT / rel_path)

        for path in all_files:
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
