import json
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "group-b4-central-contract-wrappers-v1"
MD_PATH = DOC_DIR / "GROUP-B4-CENTRAL-CONTRACT-WRAPPERS.md"
JSON_PATH = DOC_DIR / "group-b4-central-contract-wrappers.json"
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


class TestGroupB4CentralContractWrappers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_progress_selection_audit_and_safety_guards(self):
        prog = self.data["progress"]
        self.assertEqual(prog["b4CentralCandidateReadyBefore"], "0/4")
        self.assertEqual(prog["b4CentralCandidateReadyAfter"], "1/4")
        self.assertEqual(prog["conditionalCheckInputBefore"], "0/1")
        self.assertEqual(prog["conditionalCheckInputAfter"], "1/1")
        self.assertEqual(prog["completedId"], "wrappers")
        self.assertEqual(prog["formalGroupBCandidatesUnchanged"], "14/26")
        self.assertEqual(prog["formalB4Unchanged"], "0/5")
        self.assertEqual(
            set(prog["b4SelectionAudit"].keys()),
            {"wrappers", "pg_graphql", "pg_jsonschema", "vectorscale", "zombodb"},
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
        self.assertEqual(
            set(non_overlap["excludedDeferredFive"]),
            {"citus", "documentdb", "pg_net", "zombodb", "pg_mooncake"},
        )
        self.assertFalse(non_overlap["sharedScriptsModified"])
        self.assertFalse(non_overlap["formalExtensionsDirModified"])

    def test_wrappers_pins_adapter_and_smoke_sql(self):
        cand = self.data["candidate"]
        self.assertEqual(cand["id"], "wrappers")
        self.assertEqual(cand["upstream"]["pinnedTag"], "v0.6.4")
        self.assertEqual(cand["upstream"]["pinnedCommit"], "1f5b3f6905bd5b2c5d0299957c374994297cf373")
        self.assertEqual(cand["license"]["upstreamLicenseBlob"], "261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64")
        self.assertGreaterEqual(len(cand["unverifiedItems"]), 4)

        paths = cand["centralContractPaths"]
        for key, rel_path in paths.items():
            full = REPO_ROOT / rel_path
            self.assertTrue(full.is_file(), f"Missing wrappers.{key}: {rel_path}")

        adapter_text = (REPO_ROOT / paths["adapter"]).read_text(encoding="utf-8")
        for param in ("$PgRoot", "$UpstreamDir", "$BuildOutputDir", "$PostgreSqlMajor"):
            self.assertIn(param, adapter_text, f"adapter.ps1 missing central param {param}")

        smoke_sql = (REPO_ROOT / paths["smokeSql"]).read_text(encoding="utf-8")
        for marker in (
            "CREATE EXTENSION IF NOT EXISTS wrappers",
            "extension-version",
            "bootstrap-columns",
            "auth0-handler-validator",
            "upstream-full-row-21-columns",
            "two-pages-51-rows",
            "validator-neither-key",
            "http-401-fdw-error",
            "https-to-http-rejected",
            "stats-create-times",
            "FUNCTIONAL_OK:",
        ):
            self.assertIn(marker, smoke_sql, f"smoke.sql missing required check {marker}")

    def test_pg15_pg16_conditional_check_and_dispatch_inputs(self):
        cand = self.data["candidate"]
        runs = cand["postgresql"]["measuredSuccessRuns"]
        self.assertEqual(runs["pg15"], 52374616587)
        self.assertEqual(runs["pg16"], 52374610474)
        self.assertEqual(runs["pg18Functional21Cases"], 52418443528)

        check = cand["pg15Pg16ConditionalCheck"]
        r18 = check["run52418443528Coverage"]
        self.assertEqual(r18["pgMajor"], 18)
        self.assertEqual(r18["functionalPassed"], 21)
        self.assertEqual(r18["functionalCount"], 21)
        self.assertFalse(r18["coversPg15"])
        self.assertFalse(r18["coversPg16"])

        central = check["centralContract1884Coverage"]
        self.assertEqual(central["declaredMajors"], [15, 16, 17, 18])
        self.assertTrue(central["cargoFeaturesByMajorReady"])
        self.assertTrue(central["smokeSqlIncludes21Cases"])

        reconcile = check["perMajorReconciliation"]
        self.assertEqual(reconcile["pg15"]["pr"], 1852)
        self.assertEqual(reconcile["pg15"]["successRunId"], 52374616587)
        self.assertTrue(reconcile["pg15"]["representativeSqlPassed"])
        self.assertFalse(reconcile["pg15"]["functional21CasesExecuted"])

        self.assertEqual(reconcile["pg16"]["pr"], 1851)
        self.assertEqual(reconcile["pg16"]["successRunId"], 52374610474)
        self.assertTrue(reconcile["pg16"]["representativeSqlPassed"])
        self.assertFalse(reconcile["pg16"]["functional21CasesExecuted"])

        dispatch = check["dispatchReadyInputs"]
        for major_key, expected_ref, expected_sha in (
            ("pg15", "candidate/wrappers-pg15-win32-probe", "49531ea2365cede4da893238fb362ab92348d184"),
            ("pg16", "candidate/wrappers-pg16-win32-probe", "990f59aaaf3c372963e14fc5f0e449b4673090b6"),
        ):
            item = dispatch[major_key]
            self.assertEqual(item["workflowPath"], ".github/workflows/wrappers-win32-probe.yml")
            self.assertEqual(item["workflowId"], 471968673)
            self.assertEqual(item["ref"], expected_ref)
            self.assertEqual(item["inputs"]["expected_commit"], expected_sha)
            self.assertEqual(item["inputs"]["probe_feature"], "auth0_fdw")
            self.assertTrue(item["singleFrame"])
            self.assertIn(expected_ref, self.md_text)
            self.assertIn(expected_sha, self.md_text)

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
            f"validate-test-contract.py failed for wrappers:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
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
