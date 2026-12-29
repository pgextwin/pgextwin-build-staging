import json
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "group-c1-central-contract-pg-tokenizer-v1"
MD_PATH = DOC_DIR / "GROUP-C1-CENTRAL-CONTRACT-PG-TOKENIZER.md"
JSON_PATH = DOC_DIR / "group-c1-central-contract-pg-tokenizer.json"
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


class TestGroupC1CentralContractPgTokenizer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_progress_non_overlap_and_safety_guards(self):
        prog = self.data["progress"]
        self.assertEqual(prog["c1CentralCandidateReadyBefore"], "2/3")
        self.assertEqual(prog["c1CentralCandidateReadyAfter"], "3/3")
        self.assertEqual(prog["previouslyCompletedPr"], 1877)
        self.assertEqual(prog["completedId"], "pg_tokenizer")
        self.assertEqual(prog["remainingIds"], [])
        self.assertEqual(prog["formalC1CandidatesUnchanged"], "0/3")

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

    def test_pg_tokenizer_pins_exclusions_and_adapter(self):
        cand = self.data["candidate"]
        self.assertEqual(cand["id"], "pg_tokenizer")
        self.assertEqual(cand["upstream"]["pinnedCommit"], "2a3afc523353eff623b56aa8f911637476eabaf9")
        self.assertEqual(cand["postgresql"]["supportedCandidateMajors"], [15, 16, 17, 18])
        self.assertFalse(cand["postgresql"]["pg19Supported"])
        self.assertTrue(cand["modelExclusionPolicy"]["ownerApproved"])
        self.assertEqual(cand["modelExclusionPolicy"]["excludedModels"], ["gemma2b", "wiki_tocken"])
        self.assertGreaterEqual(len(cand["unverifiedItems"]), 4)

        paths = cand["centralContractPaths"]
        for key, rel_path in paths.items():
            full = REPO_ROOT / rel_path
            self.assertTrue(full.is_file(), f"Missing pg_tokenizer.{key}: {rel_path}")

        adapter_text = (REPO_ROOT / paths["adapter"]).read_text(encoding="utf-8")
        for param in ("$PgRoot", "$UpstreamDir", "$BuildOutputDir", "$PostgreSqlMajor"):
            self.assertIn(param, adapter_text, f"adapter.ps1 missing central param {param}")

        smoke_sql = (REPO_ROOT / paths["smokeSql"]).read_text(encoding="utf-8")
        for marker in (
            "CREATE EXTENSION pg_tokenizer",
            "removed_gemma2b=true",
            "removed_wiki_tocken=true",
            "create_huggingface_model",
            "DROP EXTENSION pg_tokenizer",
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
            f"validate-test-contract.py failed for pg_tokenizer:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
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
