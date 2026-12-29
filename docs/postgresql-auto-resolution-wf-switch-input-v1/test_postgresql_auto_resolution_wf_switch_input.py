#!/usr/bin/env python3
"""Static verification suite for postgresql-auto-resolution-wf-switch-input-v1."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent.parent
JSON_PATH = BASE_DIR / "postgresql-auto-resolution-wf-switch-input.json"
MD_PATH = BASE_DIR / "POSTGRESQL-AUTO-RESOLUTION-WF-SWITCH-INPUT.md"
WORKFLOWS_DIR = REPO_ROOT / ".github" / "workflows"

JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
FORBIDDEN_TOKENS = (
    "hold" + "48",
    "private" + "-prep",
    "private" + "_prep",
    "/working_dir/",
    "TBD",
    "TODO",
    "FIXME",
)


class TestPostgresqlAutoResolutionWfSwitchInput(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.md_text = MD_PATH.read_text(encoding="utf-8")
        cls.json_text = JSON_PATH.read_text(encoding="utf-8")
        cls.data = json.loads(cls.json_text)

    def test_safety_flags_anchor_and_progress(self) -> None:
        self.assertEqual(self.data["bundleId"], "postgresql-auto-resolution-wf-switch-input-v1")
        self.assertTrue(self.data["draftOnly"])
        self.assertFalse(self.data["applied"])
        self.assertFalse(self.data["dispatched"])
        self.assertFalse(self.data["merged"])
        self.assertFalse(self.data["published"])
        self.assertFalse(self.data["signed"])
        self.assertFalse(self.data["sendUpstream"])
        self.assertFalse(self.data["productionBuildChanged"])

        anchor = self.data["provenAnchor"]
        self.assertEqual(anchor["provenRunId"], 52443275559)
        self.assertEqual(anchor["provenMajors"], [15, 16, 17, 18, 19])
        self.assertTrue((REPO_ROOT / anchor["resolverScriptPy"]).is_file())
        self.assertTrue((REPO_ROOT / anchor["resolverScriptPs1"]).is_file())

        progress = self.data["progressTracking"]
        self.assertEqual(progress["internalDirectInputReady"], "1/1")
        self.assertEqual(progress["parentInfrastructureProgress"], "3/5")
        self.assertEqual(progress["parentPostApplyTarget"], "4/5")

    def test_complete_workflow_inventory_matches_repo_main(self) -> None:
        actual_wfs = {f".github/workflows/{p.name}" for p in WORKFLOWS_DIR.glob("*.yml")}
        documented_wfs = [w["path"] for w in self.data["workflows"]]
        self.assertEqual(len(documented_wfs), len(set(documented_wfs)), "duplicate workflow paths")
        self.assertEqual(set(documented_wfs), actual_wfs, "workflow inventory drift vs .github/workflows/")

        counts: dict[str, int] = {}
        for w in self.data["workflows"]:
            counts[w["classification"]] = counts.get(w["classification"], 0) + 1
            self.assertIn(f"`{w['path']}`", self.md_text)

        summary = self.data["workflowInventorySummary"]
        self.assertEqual(summary["totalWorkflowsOnMain"], len(actual_wfs))
        self.assertEqual(counts.get("switch_target_immediate", 0), summary["switchTargetImmediate"])
        self.assertEqual(counts.get("already_migrated_reference", 0), summary["alreadyMigratedReference"])
        self.assertEqual(counts.get("deferred_candidate_branch_dot_active", 0), summary["deferredCandidateBranchDotActive"])
        self.assertEqual(counts.get("out_of_scope", 0), summary["outOfScope"])
        self.assertEqual(
            summary["switchTargetImmediate"]
            + summary["alreadyMigratedReference"]
            + summary["deferredCandidateBranchDotActive"]
            + summary["outOfScope"],
            summary["totalWorkflowsOnMain"],
        )

        # Verify the 2 immediate targets genuinely use legacy install-postgresql.ps1 or choco on main
        fleet_txt = (REPO_ROOT / ".github/workflows/fleet-rehearsal.yml").read_text(encoding="utf-8")
        self.assertIn("install-postgresql.ps1", fleet_txt)
        tok_txt = (REPO_ROOT / ".github/workflows/pg_tokenizer-candidate.yml").read_text(encoding="utf-8")
        self.assertIn("choco install", tok_txt)

    def test_guardrails_and_bilingual_copy(self) -> None:
        guardrails_joined = "\n".join(self.data["requiredGuardrails4A"])
        for token in ("versions.json", "versions.rss", ".sha256", "supported:false", "SHA-256"):
            self.assertIn(token, guardrails_joined)

        ja = self.data["humanFacingCopy"]["ja"]
        en = self.data["humanFacingCopy"]["en"]
        for key in ("title", "summary", "guardrailsSummary", "scopeBoundary"):
            self.assertTrue(ja[key].strip())
            self.assertIsNotNone(JA_CHAR_RE.search(ja[key]))
            self.assertTrue(en[key].strip())
            self.assertIsNone(JA_CHAR_RE.search(en[key]))

    def test_unconfirmed_items_and_public_safety(self) -> None:
        self.assertGreaterEqual(len(self.data["unconfirmedItems"]), 3)
        self.assertTrue(all(u.startswith("未確認:") for u in self.data["unconfirmedItems"]))

        for label, text in (("markdown", self.md_text), ("json", self.json_text)):
            self.assertNotIn("\ufffd", text, f"{label} contains U+FFFD")
            lowered = text.lower()
            for token in FORBIDDEN_TOKENS:
                self.assertNotIn(token.lower(), lowered, f"{label} contains forbidden token {token}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
