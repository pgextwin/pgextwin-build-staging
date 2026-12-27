#!/usr/bin/env python3
"""Pre-cutover remaining-3-pillar auditor (read-only settings parity + rollback runbook check).

Audits:
  1. Org appearance & repository settings handover gaps (description, homepage, topics,
     Discussions, Private Vulnerability Reporting, wiki).
  2. Pages, Actions permissions, main branch protection, and rulesets handover gaps.
  3. Phase B rollback runbook existence and alignment of repository names & restore sequence.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_REPOS = (
    "pgextwin/build",
    "pgextwin/build-clean-candidate",
    "pgextwin/catalog",
    "pgextwin/catalog-clean-candidate",
)

REQUIRED_RUNBOOK_TOKENS = (
    "pgextwin/build",
    "pgextwin/build-clean-candidate",
    "pgextwin/catalog",
    "pgextwin/catalog-clean-candidate",
    "Step 1",
    "Step 2",
    "Step 3",
    "Step 4",
    "https://pgextwin.github.io/catalog/",
    "workflow",
    "resolver",
    "validate",
)


def _pair_settings_gaps(current: dict[str, Any], candidate: dict[str, Any], pair_name: str) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    if current.get("description") != candidate.get("description"):
        gaps.append({"pair": pair_name, "field": "description", "current": current.get("description"), "candidate": candidate.get("description")})
    if current.get("homepage") != candidate.get("homepage"):
        gaps.append({"pair": pair_name, "field": "homepage", "current": current.get("homepage"), "candidate": candidate.get("homepage")})
    if sorted(current.get("topics") or []) != sorted(candidate.get("topics") or []):
        gaps.append({"pair": pair_name, "field": "topics", "current": sorted(current.get("topics") or []), "candidate": sorted(candidate.get("topics") or [])})
    if current.get("hasDiscussions") != candidate.get("hasDiscussions"):
        gaps.append({"pair": pair_name, "field": "hasDiscussions", "current": current.get("hasDiscussions"), "candidate": candidate.get("hasDiscussions")})
    if current.get("privateVulnerabilityReporting") != candidate.get("privateVulnerabilityReporting"):
        gaps.append({"pair": pair_name, "field": "privateVulnerabilityReporting", "current": current.get("privateVulnerabilityReporting"), "candidate": candidate.get("privateVulnerabilityReporting")})
    if current.get("hasWiki") != candidate.get("hasWiki"):
        gaps.append({"pair": pair_name, "field": "hasWiki", "current": current.get("hasWiki"), "candidate": candidate.get("hasWiki")})
    return gaps


def _pair_infra_gaps(current: dict[str, Any], candidate: dict[str, Any], pair_name: str) -> list[dict[str, Any]]:
    gaps: list[dict[str, Any]] = []
    if current.get("pages") != candidate.get("pages"):
        gaps.append({"pair": pair_name, "field": "pages", "current": current.get("pages"), "candidate": candidate.get("pages")})
    if current.get("actions") != candidate.get("actions"):
        gaps.append({"pair": pair_name, "field": "actions", "current": current.get("actions"), "candidate": candidate.get("actions")})
    if current.get("branchProtectionMain") != candidate.get("branchProtectionMain"):
        gaps.append({"pair": pair_name, "field": "branchProtectionMain", "current": current.get("branchProtectionMain"), "candidate": candidate.get("branchProtectionMain")})
    cur_rules = sorted(r.get("name", "") for r in (current.get("rulesets") or []))
    cand_rules = sorted(r.get("name", "") for r in (candidate.get("rulesets") or []))
    if cur_rules != cand_rules:
        gaps.append({"pair": pair_name, "field": "rulesets", "current": cur_rules, "candidate": cand_rules})
    return gaps


def audit_snapshot_and_runbook(snapshot_path: Path, runbook_path: Path) -> dict[str, Any]:
    """Audit live settings snapshot and Phase B rollback runbook without mutating any remote state."""
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    if snapshot.get("readOnlyObservation") is not True or snapshot.get("settingsModified") is not False:
        raise ValueError("snapshot must confirm readOnlyObservation=true and settingsModified=false")

    repos = snapshot.get("repositories") or {}
    missing_repos = [r for r in REQUIRED_REPOS if r not in repos]
    if missing_repos:
        raise ValueError(f"missing required repositories in snapshot: {missing_repos}")

    org = snapshot.get("organization") or {}
    if org.get("login") != "pgextwin" or not org.get("blog"):
        raise ValueError("organization metadata incomplete")

    settings_gaps = (
        _pair_settings_gaps(repos["pgextwin/build"], repos["pgextwin/build-clean-candidate"], "build")
        + _pair_settings_gaps(repos["pgextwin/catalog"], repos["pgextwin/catalog-clean-candidate"], "catalog")
    )
    infra_gaps = (
        _pair_infra_gaps(repos["pgextwin/build"], repos["pgextwin/build-clean-candidate"], "build")
        + _pair_infra_gaps(repos["pgextwin/catalog"], repos["pgextwin/catalog-clean-candidate"], "catalog")
    )

    runbook_exists = runbook_path.is_file()
    runbook_text = runbook_path.read_text(encoding="utf-8") if runbook_exists else ""
    missing_tokens = [tok for tok in REQUIRED_RUNBOOK_TOKENS if tok not in runbook_text]

    # Verify reverse-order sequence: Step 1 -> Step 2 (catalog) -> Step 3 (build) -> Step 4 (verify)
    step_positions = [runbook_text.find(f"Step {i}") for i in (1, 2, 3, 4)]
    sequence_ordered = all(pos >= 0 for pos in step_positions) and step_positions == sorted(step_positions)
    runbook_ok = runbook_exists and not missing_tokens and sequence_ordered

    return {
        "schemaVersion": "pgextwin.pre-cutover-settings-audit-result/v1",
        "readOnlyObservation": True,
        "settingsModified": False,
        "pillarsMeasured": {
            "orgAppearanceAndSettingsHandover": True,
            "pagesActionsBranchProtection": True,
            "rollbackProcedureVerifiedAndSupplemented": runbook_ok,
        },
        "measuredPillarCount": 3 if runbook_ok else 2,
        "settingsHandoverGapCount": len(settings_gaps),
        "settingsHandoverGaps": settings_gaps,
        "infraHandoverGapCount": len(infra_gaps),
        "infraHandoverGaps": infra_gaps,
        "rollbackRunbook": {
            "path": str(runbook_path),
            "exists": runbook_exists,
            "missingTokens": missing_tokens,
            "sequenceOrdered": sequence_ordered,
            "ok": runbook_ok,
        },
    }


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    result = audit_snapshot_and_runbook(
        base / "live-settings-snapshot.json",
        base / "phase-b-cutover-rollback-runbook.md",
    )
    print(json.dumps(result, indent=2, sort_keys=True))
