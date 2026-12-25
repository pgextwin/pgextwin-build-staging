"""Inert, metadata-only classifier for pg_tle canary *review*; no database or network access.

Consumes a deliberately normalized, sanitized summary (not raw artifact or auth logs).
It never certifies a new target or increments a diagnostic/formal count.
"""
import argparse
import json
from pathlib import Path

CASES = (
    "shmemOwnership",
    "pendingRestartContract",
    "activeClientauthReadinessAndPolicy",
    "invalidClientauthDbFailClosed",
    "clusterwidePasscheckLifecycle",
    "maxWorkerExhaustionStartup",
)
OLD_KIND = "SUPERSEDED_V1_BASELINE_PR532"
CATEGORIES = {
    "PASS", "BEHAVIOR_MISMATCH", "INFRASTRUCTURE_FAILURE",
    "TIMEOUT", "NOT_RUN", "UNKNOWN",
}


def as_dict(v):
    return v if isinstance(v, dict) else {}


def exact_int(v, expected):
    return type(v) is int and v == expected


def classify(metadata):
    """Review only; booleans must be genuine booleans, not nonempty strings."""
    m = as_dict(metadata)
    identity = as_dict(m.get("identity"))
    approval = as_dict(m.get("approval"))
    fixed = as_dict(m.get("fixedRegress"))
    clean = as_dict(m.get("cleanup"))
    supply = as_dict(m.get("supply"))
    cases = as_dict(m.get("cases"))
    result = {
        "classification": "HOLD_UNVERIFIED",
        "formalBindingCount": 0,
        "diagnosticSlotsAccepted": 0,
        "certifiesTarget": False,
        "approvalConfirmed": approval.get("actualRecordRehashMatches") is True,
        "missingOrUnverified": [],
        "caseCategories": {},
    }

    def missing(path):
        if path not in result["missingOrUnverified"]:
            result["missingOrUnverified"].append(path)

    if identity.get("exactRunHeadArtifactVerified") is not True:
        missing("identity.exactRunHeadArtifactVerified")
    if not result["approvalConfirmed"]:
        missing("approval.actualRecordRehashMatches")

    for k, expected in (("declared", 10), ("matched", 10), ("exit", 0), ("launchCount", 1)):
        if not exact_int(fixed.get(k), expected):
            missing("fixedRegress." + k)
    for k in ("actualRan", "fixedPassed"):
        if fixed.get(k) is not True:
            missing("fixedRegress." + k)

    # A stage-1 clean stop and the outer wrapper cleanup are separate.
    # A missing flag, timeout or partial data is never clean or passed.
    for k in ("stage1CleanStop", "allCaseCleanupVerified", "cleanupSafe",
              "workspaceRemoved", "taskRemoved", "egressRulesRemoved"):
        if clean.get(k) is not True:
            missing("cleanup." + k)

    valid_cases = True
    failures = False
    infra = False
    for name in CASES:
        c = as_dict(cases.get(name))
        category = c.get("category")
        if not isinstance(category, str) or category not in CATEGORIES:
            category = "UNKNOWN"
        result["caseCategories"][name] = category
        if c.get("startedAndCompletedVerified") is not True:
            missing("cases." + name + ".startedAndCompletedVerified")
            valid_cases = False
        if c.get("evidenceSufficient") is not True:
            missing("cases." + name + ".evidenceSufficient")
            valid_cases = False
        if c.get("cleanupVerified") is not True:
            missing("cases." + name + ".cleanupVerified")
            valid_cases = False
        if category in {"INFRASTRUCTURE_FAILURE", "TIMEOUT", "NOT_RUN", "UNKNOWN"}:
            infra = True
        if category == "BEHAVIOR_MISMATCH":
            failures = True

    if supply.get("actualInstalledPackageBindingVerified") is not True:
        missing("supply.actualInstalledPackageBindingVerified")
    if supply.get("kind") != OLD_KIND:
        missing("supply.exactBaselineKind")
    # This classifier reviews the two old baseline runs only. Even a complete
    # record for that baseline can never be a pass for the replacement.
    # Do not rewrite an incomplete runner status as a positive/negative pass.
    status = m.get("reportedStatus")
    if status not in (
        "PASS_HARNESS_BASELINE_V1_NOT_TARGET_PATCH",
        "CANARY_CORE_FAILED",
        "SUITE_INCOMPLETE",
        "SUITE_TIMEOUT",
        "SUITE_FAILED",
        "HOLD_NOT_RUN",
    ):
        missing("reportedStatus")
    structural_missing = [k for k in result["missingOrUnverified"]
                          if k != "approval.actualRecordRehashMatches"]
    if structural_missing or not valid_cases:
        result["classification"] = "HOLD_BASELINE_EVIDENCE_INCOMPLETE"
    elif infra:
        result["classification"] = "HOLD_BASELINE_INFRASTRUCTURE_OR_TIMEOUT"
    elif status in {"SUITE_INCOMPLETE", "SUITE_TIMEOUT", "SUITE_FAILED", "HOLD_NOT_RUN"}:
        result["classification"] = "HOLD_RUNNER_STATUS_UNRESOLVED"
    elif status != "PASS_HARNESS_BASELINE_V1_NOT_TARGET_PATCH":
        # The actual old runner cannot emit CANARY_CORE_FAILED with a bound
        # old baseline plus complete fixed regressions and cleanup.
        result["classification"] = "HOLD_BASELINE_STATUS_CONTRADICTION"
    elif not result["approvalConfirmed"]:
        result["classification"] = "HOLD_BASELINE_APPROVAL_REHASH_PENDING"
    elif failures:
        result["classification"] = "BASELINE_BEHAVIOR_MISMATCH_OBSERVED_NOT_TARGET"
    else:
        result["classification"] = "BASELINE_BEHAVIOR_CONFIRMED_NOT_TARGET"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sanitized_metadata_json", type=Path)
    args = parser.parse_args()
    p = args.sanitized_metadata_json
    # A small explicitly supplied metadata summary, never an artifact archive.
    if not p.is_file() or p.suffix.lower() != ".json" or p.stat().st_size > 65536:
        raise SystemExit("HOLD: normalized metadata JSON required")
    try:
        m = json.loads(p.read_bytes())
    except (OSError, ValueError):
        raise SystemExit("HOLD: invalid normalized metadata JSON")
    # The output includes only fixed field names and finite categories.
    print(json.dumps(classify(m), indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
