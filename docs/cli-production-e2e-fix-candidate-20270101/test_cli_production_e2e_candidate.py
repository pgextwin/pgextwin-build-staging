import json
import pathlib
import unittest

DIR = pathlib.Path(__file__).resolve().parent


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
        self.assertIn("VERSIONED_PACKAGE", self.patch)


if __name__ == "__main__":
    unittest.main()
