#!/usr/bin/env python3
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC_PATH = ROOT / "clean-repos-2-executable-direct-inputs.json"
README_PATH = ROOT / "README.md"


class TestCleanRepos2DirectInputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
        cls.readme = README_PATH.read_text(encoding="utf-8")

    def test_01_counts_and_governance(self):
        c = self.spec["counts"]
        self.assertEqual(c["executableDirectInputReady"], 2)
        self.assertEqual(c["executableDirectInputTotal"], 2)
        self.assertEqual(c["actualCleanRepoIds"], 0)
        self.assertEqual(c["actualCreated"], 0)
        self.assertEqual(c["ownerFinalConfirmationActual"], 0)
        self.assertEqual(c["formalBindingCount"], 0)

        g = self.spec["governance"]
        for key in (
            "repoCreationExecuted",
            "repoRenameExecuted",
            "visibilityChangeExecuted",
            "repoDeletionExecuted",
            "workflowDispatchExecuted",
            "formalClosureExecuted",
            "externalSubmissionExecuted",
        ):
            self.assertFalse(g[key], f"{key} must be False")

    def test_02_two_repos_complete_and_ready(self):
        repos = self.spec["repositories"]
        self.assertEqual(len(repos), 2)
        slot_ids = [r["slotId"] for r in repos]
        self.assertEqual(slot_ids, ["CLEAN-REPO-01-BUILD", "CLEAN-REPO-02-CATALOG"])
        for r in repos:
            self.assertTrue(r["countedInReadyNumerator"])
            self.assertEqual(r["readyStatus"], "READY_FOR_EXECUTION_AFTER_OWNER_FINAL_CONFIRMATION")
            self.assertEqual(r["repositorySettings"]["initialVisibility"], "private")
            self.assertEqual(r["repositorySettings"]["finalVisibility"], "public")
            self.assertEqual(r["repositorySettings"]["defaultBranch"], "main")
            self.assertFalse(r["repositorySettings"]["autoInit"])
            self.assertGreaterEqual(len(r["repositorySettings"]["topics"]), 5)
            self.assertFalse(r["unexecutedCommands"]["executed"])

    def test_03_branch_protection_actions_and_pages(self):
        build, catalog = self.spec["repositories"]

        # Build
        bp_b = build["branchProtection"]["exactApiPayload"]
        self.assertTrue(bp_b["required_status_checks"]["strict"])
        self.assertEqual(bp_b["required_status_checks"]["contexts"], ["resolver"])
        self.assertTrue(bp_b["enforce_admins"])
        self.assertFalse(bp_b["allow_force_pushes"])
        self.assertFalse(bp_b["allow_deletions"])
        self.assertFalse(build["pagesSettings"]["enabled"])

        # Catalog
        bp_c = catalog["branchProtection"]["exactApiPayload"]
        self.assertTrue(bp_c["required_status_checks"]["strict"])
        self.assertEqual(bp_c["required_status_checks"]["contexts"], ["validate"])
        self.assertTrue(bp_c["enforce_admins"])
        self.assertTrue(bp_c["required_pull_request_reviews"]["dismiss_stale_reviews"])
        self.assertTrue(catalog["pagesSettings"]["enabled"])
        self.assertEqual(catalog["pagesSettings"]["buildType"], "workflow")
        self.assertTrue(catalog["pagesSettings"]["httpsEnforced"])
        self.assertEqual(catalog["pagesSettings"]["expectedHtmlUrl"], "https://pgextwin.github.io/catalog/")

        # Actions both
        for r in (build, catalog):
            p1 = r["actionsPermissions"]["phase1InitialPrivate"]["payload"]
            p2_perm = r["actionsPermissions"]["phase2AfterAuditedWorkflows"]["permissionsPayload"]
            p2_wf = r["actionsPermissions"]["phase2AfterAuditedWorkflows"]["workflowPayload"]
            self.assertFalse(p1["enabled"])
            self.assertTrue(p1["sha_pinning_required"])
            self.assertTrue(p2_perm["enabled"])
            self.assertTrue(p2_perm["sha_pinning_required"])
            self.assertEqual(p2_wf["default_workflow_permissions"], "read")

    def test_04_runtime_and_owner_fields_strictly_null(self):
        for r in self.spec["repositories"]:
            pending = r["runtimeAndOwnerPendingFields"]
            self.assertGreaterEqual(len(pending), 8)
            for k, v in pending.items():
                self.assertIsNone(v, f"{r['slotId']}.{k} must be null")
        for item in self.spec["ownerDecisionPendingBeforeExecution"]:
            self.assertIsNone(item["currentValue"])

    def test_05_migration_boundary_and_commands_present(self):
        for r in self.spec["repositories"]:
            self.assertGreaterEqual(len(r["migrationBoundary"]["carryIn"]), 4)
            self.assertGreaterEqual(len(r["migrationBoundary"]["doNotCarryIn"]), 4)
            cmds = r["unexecutedCommands"]
            for phase in (
                "phase1_create_private_empty",
                "phase2_configure_private_metadata_and_actions",
                "phase3_owner_final_confirmation_cutover",
                "phase5_post_execution_verification",
            ):
                self.assertGreaterEqual(len(cmds[phase]), 2)
            self.assertGreaterEqual(len(r["postExecutionVerification"]["assertions"]), 7)

    def test_06_no_private_master_leak_and_readme_sync(self):
        raw_text = SPEC_PATH.read_text(encoding="utf-8") + "\n" + self.readme
        for forbidden in ("OWNER_PRIVATE_EVIDENCE_STORE", "bbcb6e440e", "9cad39bc0e"):
            self.assertNotIn(forbidden, raw_text)
        self.assertIn("0/2 → 2/2", self.readme)
        self.assertIn("1405931353", self.readme)
        self.assertIn("1405939279", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
