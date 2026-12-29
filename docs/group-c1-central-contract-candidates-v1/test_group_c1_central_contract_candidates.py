import json
import pathlib
import subprocess
import sys
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
DOC_DIR = REPO_ROOT / "docs" / "group-c1-central-contract-candidates-v1"
MD_PATH = DOC_DIR / "GROUP-C1-CENTRAL-CONTRACT-CANDIDATES.md"
JSON_PATH = DOC_DIR / "group-c1-central-contract-candidates.json"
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


class TestGroupC1CentralContractCandidates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_progress_non_overlap_and_safety_guards(self):
        prog = self.data["progress"]
        self.assertEqual(prog["c1CentralCandidateReadyBefore"], "0/3")
        self.assertEqual(prog["c1CentralCandidateReadyAfter"], "2/3")
        self.assertEqual(prog["completedIds"], ["pg_jieba", "zhparser"])
        self.assertEqual(prog["remainingIds"], ["pg_tokenizer"])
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

    def test_candidates_pins_and_central_adapters(self):
        by_id = {c["id"]: c for c in self.data["candidates"]}
        self.assertEqual(set(by_id.keys()), {"pg_jieba", "zhparser"})

        self.assertEqual(by_id["pg_jieba"]["upstream"]["pinnedCommit"], "8120aaf1f7ef70c0efbcdf22f0c9884141ad8b8b")
        self.assertEqual(by_id["zhparser"]["upstream"]["pinnedCommit"], "dd292fd591edbcb7ebee79d3c3cdc969e9cddced")

        for cid, entry in by_id.items():
            self.assertGreaterEqual(len(entry["unverifiedItems"]), 3)
            self.assertEqual(set(entry["measuredPgFrames"].keys()), {"15", "16", "17", "18", "19"})

            paths = entry["centralContractPaths"]
            for key, rel_path in paths.items():
                full = REPO_ROOT / rel_path
                self.assertTrue(full.is_file(), f"Missing {cid}.{key}: {rel_path}")

            adapter_text = (REPO_ROOT / paths["adapter"]).read_text(encoding="utf-8")
            for param in ("$PgRoot", "$UpstreamDir", "$BuildOutputDir", "$PostgreSqlMajor"):
                self.assertIn(param, adapter_text, f"{cid} adapter.ps1 missing central param {param}")

            smoke_sql = (REPO_ROOT / paths["smokeSql"]).read_text(encoding="utf-8")
            self.assertIn(f"CREATE EXTENSION {cid}", smoke_sql)
            self.assertIn(f"DROP EXTENSION {cid}", smoke_sql)

    def test_validate_test_contract_v2_against_repo_schema(self):
        self.assertTrue(VALIDATOR_PATH.is_file())
        self.assertTrue(SCHEMA_PATH.is_file())

        for entry in self.data["candidates"]:
            cid = entry["id"]
            paths = entry["centralContractPaths"]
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
                f"validate-test-contract.py failed for {cid}:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
            )

    def test_public_safety_and_no_mojibake(self):
        all_files = [MD_PATH, JSON_PATH]
        for entry in self.data["candidates"]:
            for rel_path in entry["centralContractPaths"].values():
                all_files.append(REPO_ROOT / rel_path)

        for path in all_files:
            content = path.read_text(encoding="utf-8")
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token, content, f"Forbidden token {token!r} found in {path}")


if __name__ == "__main__":
    unittest.main()
