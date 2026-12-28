#!/usr/bin/env python3
"""Offline checks for the exact functional candidate; not a Windows execution."""
import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from jsonschema import validators

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
SQL = (TESTS / "smoke.sql").read_text(encoding="utf-8")
IDS = json.loads((TESTS / "functional-cases.json").read_text(encoding="utf-8"))
INPUT = json.loads((ROOT / "input.json").read_text(encoding="utf-8"))
PROBE = (ROOT / "probe.ps1").read_text(encoding="utf-8")

class FunctionalInputTests(unittest.TestCase):
    def test_exact_identity(self):
        self.assertEqual(INPUT["extension"], "pg_jsonschema")
        self.assertEqual(INPUT["commit"], "cbe74b570d38aa0c4d42914e7a118bcb3adaee7a")
        self.assertEqual(INPUT["lockGitBlob"], "713e77fd7f91ab83c6ec6eaf88d3bdd95c4c6fee")
        self.assertEqual(INPUT["expectedLockPackages"], 269)
        self.assertEqual(INPUT["pgMajor"], 18)
        self.assertEqual(INPUT["features"], ["pg18"])
        self.assertTrue(INPUT["candidateOnly"])
        self.assertEqual(INPUT["outputPolicy"]["artifact"], "receipt JSON only")

    def test_marker_set(self):
        actual = re.findall(r"pg_temp\.jsc_assert\('([a-z0-9-]+)'", SQL)
        self.assertEqual(len(actual), len(set(actual)))
        self.assertEqual(sorted(actual), IDS)
        self.assertIn("IF ok IS DISTINCT FROM TRUE THEN", SQL)
        self.assertIn("RAISE EXCEPTION", SQL)
        self.assertIn("SELECT 'FUNCTIONAL_OK:' || id", SQL)
        self.assertTrue(SQL.rstrip().endswith("ROLLBACK;"))
        self.assertIn("CREATE EXTENSION IF NOT EXISTS pg_jsonschema WITH SCHEMA public;", SQL)

    def test_reference_json_schema_pairs(self):
        # All simple positive/negative JSON+JSONB calls are evaluated against a
        # local reference validator as an independent fixture sanity check.
        # The Windows pg_jsonschema Rust extension itself is not run here.
        pattern = r"""jsc_assert\('([^']+)',\s*(NOT )?jsonb?_matches_schema\('([^']+)'::json,'([^']+)'::jsonb?\)\);"""
        checked = []
        for case_id, negated, raw_schema, raw_instance in re.findall(pattern, SQL):
            schema = json.loads(raw_schema, parse_float=Decimal)
            instance = json.loads(raw_instance, parse_float=Decimal)
            validator = validators.validator_for(schema)
            validator.check_schema(schema)
            actual = validator(schema).is_valid(instance)
            self.assertEqual(actual, not bool(negated), case_id)
            checked.append(case_id)
        self.assertEqual(len(checked), 17)
        self.assertEqual(len(set(checked)), len(checked))

    def test_check_constraints_and_large_jsonb(self):
        self.assertEqual(SQL.count("EXCEPTION WHEN check_violation"), 2)
        self.assertEqual(SQL.count("GET STACKED DIAGNOSTICS constraint_id = CONSTRAINT_NAME"), 2)
        self.assertIn("constraint_id = 'jsc_json_check'", SQL)
        self.assertIn("constraint_id = 'jsc_jsonb_check'", SQL)
        self.assertIn("octet_length(instance_jsonb::text) > 131072", SQL)
        self.assertIn("generate_series(1,4096)", SQL)
        self.assertIn("'{rows,4095,id}'", SQL)
        schema = json.loads(re.search(r"schema_json json := '([^']+)'::json", SQL).group(1))
        instance = {"rows": [{"id": i, "name": f"item-{i}", "active": i%2==0}
                             for i in range(1, 4097)]}
        self.assertGreater(len(json.dumps(instance)), 131072)
        validator = validators.validator_for(schema)(schema)
        self.assertTrue(validator.is_valid(instance))
        instance["rows"][-1]["id"] = "invalid"
        self.assertFalse(validator.is_valid(instance))

    def test_probe_order_and_fixture_only(self):
        a = PROBE.index("$r.stage='functional-guarantee'")
        original = PROBE.rindex("'-f',$smoke", 0, a)
        b = PROBE.index("$r.functional.serverStopped=$true", a)
        c = PROBE.index("$r.stage='zip'", b)
        self.assertLess(original, a)
        self.assertLess(a, b)
        self.assertLess(b, c)
        self.assertIn("-ExistingProbeServer -ExistingProbeDataDir $data", PROBE)
        self.assertIn("uploaded=$false", PROBE)
        self.assertIn("candidateOnly=$true", PROBE)
        ps = (TESTS / "smoke-test.ps1").read_text(encoding="utf-8")
        self.assertIn("SHOW data_directory", ps)
        self.assertIn("-v ON_ERROR_STOP=1 -h 127.0.0.1", ps)
        self.assertIn("Where-Object { $_ -ceq ('FUNCTIONAL_OK:'+$id) }", ps)

    def test_upstream_calls_and_expected_errors(self):
        for api in ("json_matches_schema", "jsonb_matches_schema", "jsonschema_is_valid", "jsonschema_validation_errors"):
            self.assertIn(api+"(", SQL)
        for message in ('"123456789" is longer than 4 characters',
                        '[] is not of type "number"',
                        '"1" is not of type "boolean"',
                        '1 is not of type "string"'):
            self.assertIn(message, SQL)
        self.assertIn("cardinality(bad_schema) = 1", SQL)

def validate_existing_contract(build: Path):
    # The existing validator accepts a manifest name and extension-relative
    # test files.  Name-only candidate context does not establish a complete
    # central build/packaging manifest or a formal inclusion.
    candidates = ((build/"scripts/validate-test-contract.py", "9ec17b66993a6cc581b46669ef5b7ade8a2072dc"),
                  (build/"schema/test-contract.schema.json", "dcd60a4a9e94978ca0714314b38b603e4a1d8da1"))
    for path, expected in candidates:
        data = path.read_bytes()
        git_blob = hashlib.sha1(f"blob {len(data)}\0".encode()+data).hexdigest()
        if git_blob != expected:
            raise RuntimeError(f"Existing validator/schema changed: {path.name}")
    with tempfile.TemporaryDirectory() as tmp:
        manifest = Path(tmp)/"candidate-identity.json"
        manifest.write_text(json.dumps({"name":INPUT["extension"]}), encoding="utf-8")
        subprocess.run(
            ["python3", str(candidates[0][0]), "--schema", str(candidates[1][0]),
             "--contract", str(TESTS/"test-contract.json"),
             "--extension-config", str(manifest), "--repository-root", str(ROOT)],
            check=True)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--build-checkout", type=Path)
    args = parser.parse_args()
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FunctionalInputTests))
    if not result.wasSuccessful():
        raise SystemExit(1)
    if args.build_checkout:
        validate_existing_contract(args.build_checkout.resolve())
