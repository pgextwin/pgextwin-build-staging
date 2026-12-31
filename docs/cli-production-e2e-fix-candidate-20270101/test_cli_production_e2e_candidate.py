import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


def evaluate_versioned_branch(package: str, version: str, revision: str, pg: str = "19"):
    """Mirror the single fail-closed versioned input branch in cli-production-e2e.yml."""
    has_pkg = bool((package or "").strip())
    has_ver = bool((version or "").strip())
    has_rev = bool((revision or "").strip())
    if not (has_pkg or has_ver or has_rev):
        return ("skip", None)
    if not (has_pkg and has_ver and has_rev):
        raise ValueError(
            "incomplete versioned download inputs: versioned_package, versioned_version, and versioned_revision are all required together"
        )
    args = [
        "download",
        package.strip(),
        "--pg",
        pg.strip(),
        "--arch",
        "x64",
        "--version",
        version.strip(),
        "--revision",
        revision.strip(),
    ]
    return ("run", args)


class TestCliProductionE2eCandidate(unittest.TestCase):
    def setUp(self):
        self.report = json.loads((DIR / "mechanical-reconciliation.json").read_text(encoding="utf-8"))
        self.patch = (DIR / "cli-production-e2e.yml.patch").read_text(encoding="utf-8")

    def test_all_mechanical_assertions_pass(self):
        assertions = self.report["assertions"]
        self.assertTrue(assertions)
        for key, val in assertions.items():
            self.assertTrue(val, f"Assertion failed: {key}")

    def test_registry_369_breakdown(self):
        c = self.report["registryAssetCounts"]
        self.assertEqual(c["rawTotal"], 373)
        self.assertEqual(c["officialFirstTotal"], 369)
        self.assertEqual(c["officialFirstCentral"], 343)
        self.assertEqual(c["officialFirstExternalPlusStandalone"], 26)
        self.assertEqual(c["excludedOverlapCount"], 4)
        self.assertEqual(
            sorted(o["pgMajor"] for o in c["excludedOverlaps"]),
            [15, 16, 17, 18],
        )
        self.assertTrue(all(o["package"] == "pg_show_plans" for o in c["excludedOverlaps"]))

    def test_workflow_patch_target_and_guards(self):
        headers = [line for line in self.patch.splitlines() if line.startswith("diff --git ")]
        self.assertEqual(
            headers,
            ["diff --git a/.github/workflows/cli-production-e2e.yml b/.github/workflows/cli-production-e2e.yml"],
        )
        self.assertIn("+        default: true", self.patch)
        self.assertIn("$expectedTotal = 369", self.patch)
        self.assertIn("$expectedCentral = 343", self.patch)
        self.assertIn("$expectedExternal = 26", self.patch)
        self.assertIn("if ($hasVersionedPkg -or $hasVersionedVer -or $hasVersionedRev)", self.patch)
        self.assertIn("if (-not ($hasVersionedPkg -and $hasVersionedVer -and $hasVersionedRev))", self.patch)
        self.assertIn("incomplete versioned download inputs", self.patch)
        self.assertIn("'--revision', $env:VERSIONED_REVISION.Trim()", self.patch)

    def test_versioned_partial_inputs_fail_explicitly(self):
        # Package only -> fail
        with self.assertRaisesRegex(ValueError, "incomplete versioned download inputs"):
            evaluate_versioned_branch("pg_hint_plan", "", "")
        # Version only -> fail
        with self.assertRaisesRegex(ValueError, "incomplete versioned download inputs"):
            evaluate_versioned_branch("", "1.9.0", "")
        # Revision omitted (package + version without revision) -> fail
        with self.assertRaisesRegex(ValueError, "incomplete versioned download inputs"):
            evaluate_versioned_branch("pg_hint_plan", "1.9.0", "")
        # Revision only -> fail
        with self.assertRaisesRegex(ValueError, "incomplete versioned download inputs"):
            evaluate_versioned_branch("", "", "1")

    def test_versioned_empty_skips_and_complete_runs(self):
        # All empty -> skip (default cli-v1.0.0 full-catalog E2E path)
        self.assertEqual(evaluate_versioned_branch("", "", ""), ("skip", None))
        # Complete valid inputs -> runs with required --version and --revision
        status, args = evaluate_versioned_branch("pg_hint_plan", "1.9.0", "1", "19")
        self.assertEqual(status, "run")
        self.assertEqual(
            args,
            ["download", "pg_hint_plan", "--pg", "19", "--arch", "x64", "--version", "1.9.0", "--revision", "1"],
        )


if __name__ == "__main__":
    unittest.main()
