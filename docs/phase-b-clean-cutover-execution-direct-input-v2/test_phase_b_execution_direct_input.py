#!/usr/bin/env python3
"""Offline mechanical verification tests for Phase B execution direct-input pack v2."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
INPUT_JSON = PACK_DIR / "phase-b-4repo-live-audit-and-cutover-input.json"
CHECKLIST_MD = PACK_DIR / "PHASE-B-REPO-CHECKLISTS-AND-ENDPOINTS.md"
README_MD = PACK_DIR / "README.md"

EXPECTED_REPO_IDS = {
    "pgextwin/build": 1405931353,
    "pgextwin/catalog": 1405939279,
    "pgextwin/build-clean-candidate": 1512723678,
    "pgextwin/catalog-clean-candidate": 1512723737,
}

EXPECTED_PHASE_B_ENDPOINT_TOKENS = {
    "{{SIGNED_FEED_ENDPOINT_URL}}",
    "{{JSON_SCHEMA_URL}}",
    "{{EXIT_CODE_SPEC_URL}}",
}

UPPER_IDENT_RE = re.compile(r"^[A-Z0-9_]+$")


class TestPhaseBExecutionDirectInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.pack = json.loads(INPUT_JSON.read_text(encoding="utf-8"))
        cls.checklist_md = CHECKLIST_MD.read_text(encoding="utf-8")
        cls.readme_md = README_MD.read_text(encoding="utf-8")

    def test_01_four_repos_live_audit_and_rename_non_collisions(self) -> None:
        repos = self.pack["live_4repo_audit"]
        self.assertEqual(set(repos.keys()), set(EXPECTED_REPO_IDS.keys()))
        for rname, expected_id in EXPECTED_REPO_IDS.items():
            r = repos[rname]
            self.assertEqual(r["id"], expected_id)
            self.assertEqual(r["default_branch"], "main")
            self.assertTrue(r["head_sha"] and len(r["head_sha"]) == 40)
            self.assertIn("pages", r)
            self.assertIn("actions_permissions", r)
            self.assertIn("branch_protection", r)
            self.assertIn("webhooks", r)

        # Verify exact measured visibilities & rename non-collisions
        self.assertEqual(repos["pgextwin/build"]["visibility"], "public")
        self.assertEqual(repos["pgextwin/catalog"]["visibility"], "public")
        self.assertEqual(repos["pgextwin/build-clean-candidate"]["visibility"], "public")
        self.assertEqual(repos["pgextwin/catalog-clean-candidate"]["visibility"], "private")
        self.assertFalse(self.pack["rename_collisions"]["pgextwin/build-dev"]["exists"])
        self.assertFalse(self.pack["rename_collisions"]["pgextwin/catalog-dev"]["exists"])

    def test_02_secrets_and_variables_are_names_only_zero_values(self) -> None:
        for rname, r in self.pack["live_4repo_audit"].items():
            for field in ("secret_names_only", "variable_names_only"):
                self.assertIsInstance(r[field], list, f"{rname}.{field} must be list of names")
                for name in r[field]:
                    self.assertIsInstance(name, str)
                    self.assertRegex(
                        name,
                        UPPER_IDENT_RE,
                        f"Non-identifier string in {rname}.{field} (must be name only): {name!r}",
                    )

    def test_03_execution_order_and_rollback_integrity(self) -> None:
        for track in ("build", "catalog"):
            cfg = self.pack["repo_checklists"][track]
            steps = cfg["steps"]
            rollbacks = cfg["rollback_steps"]
            self.assertGreaterEqual(len(steps), 7)
            self.assertGreaterEqual(len(rollbacks), 5)

            phases = [s["phase"] for s in steps]
            old_idx = next(i for i, p in enumerate(phases) if p.startswith("old_repo_"))
            clean_idx = next(i for i, p in enumerate(phases) if p.startswith("clean_repo_"))
            self.assertLess(old_idx, clean_idx, f"{track}: old repo rename/privatize must precede clean repo rename")

            for s in steps:
                self.assertTrue(s["pre_check"].strip())
                self.assertTrue(s["post_check"].strip())
                self.assertIn(f"`{s['step_id']}`", self.checklist_md)
            for rb in rollbacks:
                self.assertIn(f"`{rb['step_id']}`", self.checklist_md)

    def test_04_phase_b_endpoints_3_tokens_conditional_and_linked_to_steps(self) -> None:
        ep_map = self.pack["phase_b_endpoints_resolution_map"]
        self.assertEqual(len(ep_map), 3)
        tokens = {e["token"] for e in ep_map}
        self.assertEqual(tokens, EXPECTED_PHASE_B_ENDPOINT_TOKENS)

        catalog_step_ids = {s["step_id"] for s in self.pack["repo_checklists"]["catalog"]["steps"]}
        for entry in ep_map:
            self.assertIsNone(entry["value"], f"{entry['token']} must stay null until Phase B executes")
            self.assertEqual(entry["status"], "conditional_pending_phase_b")
            self.assertGreaterEqual(len(entry["resolving_step_ids"]), 2)
            for sid in entry["resolving_step_ids"]:
                self.assertIn(sid, catalog_step_ids)
            self.assertGreaterEqual(len(entry["affected_doc_ids"]), 2)
            self.assertTrue(entry["conditional_value_rule"].strip())
            self.assertIn(f"`{entry['token']}`", self.checklist_md)

    def test_05_markdown_contains_all_repo_ids_and_apps(self) -> None:
        for expected_id in EXPECTED_REPO_IDS.values():
            self.assertIn(str(expected_id), self.checklist_md)
        for app in self.pack["org_app_installations"]:
            self.assertIn(app["app_slug"], self.checklist_md)

    def test_06_governance_and_numerator_guardrails(self) -> None:
        ni = self.pack["numerator_impact"]
        self.assertEqual(ni["phase_b_direct_input_before"], "0/2")
        self.assertEqual(ni["phase_b_direct_input_after"], "2/2")
        self.assertEqual(ni["phase_b_actual_cutover"], "0/2")
        self.assertTrue(ni["g1_owner_confirmation_required"])
        for k, v in self.pack["governance"].items():
            self.assertFalse(v, f"Governance guardrail {k} must remain False")


if __name__ == "__main__":
    unittest.main(verbosity=2)
