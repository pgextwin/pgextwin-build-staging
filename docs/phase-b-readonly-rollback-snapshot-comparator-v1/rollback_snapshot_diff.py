"""Read-only Phase B rollback settings comparator, using observed JSON snapshots.

No network access, authentication, command execution, or repository mutation is implemented.
The output references existing #1499/#1417 rollback step IDs; it is not an executable plan.
Usage: python3 rollback_snapshot_diff.py --baseline baseline.json --observed observed.json
"""
import argparse
import json
import re
from pathlib import Path

SCHEMA = "pgextwin.phase-b-public-rollback-snapshot/v1"
ROLES = {
    1405931353: "legacy_build",
    1405939279: "legacy_catalog",
    1512723678: "clean_build",
    1512723737: "clean_catalog",
}
FIELDS = [
    "full_name",
    "visibility",
    "default_branch",
    "default_branch_head",
    "description",
    "topics",
    "homepage",
    "has_pages",
    "has_discussions",
    "has_wiki",
    "has_issues",
    "has_projects",
    "allow_forking",
    "archived",
    "main_protected",
    "pages_build_type",
    "pages_source_branch",
    "pages_source_path",
    "pages_https_enforced",
    "pages_url",
    "private_vulnerability_reporting",
    "required_status_checks",
    "enforce_admins",
    "pr_review_required",
    "required_review_count",
    "allow_force_pushes",
    "allow_deletions",
    "actions_enabled",
    "actions_allowed",
    "actions_sha_pinning_required",
    "default_workflow_token_permissions",
    "bypass_actor_policy"
]
NAMES = {
    "pgextwin/build", "pgextwin/build-dev", "pgextwin/build-clean-candidate",
    "pgextwin/catalog", "pgextwin/catalog-dev", "pgextwin/catalog-clean-candidate",
}
BOOL_FIELDS = {
    "has_pages", "has_discussions", "has_wiki", "has_issues", "has_projects",
    "allow_forking", "archived", "main_protected", "pages_https_enforced",
    "private_vulnerability_reporting", "enforce_admins", "pr_review_required",
    "allow_force_pushes", "allow_deletions", "actions_enabled",
    "actions_sha_pinning_required",
}
LIST_FIELDS = {"topics", "required_status_checks"}
NULLABLE_FIELDS = {"homepage", "description"}
VALID_STATUS = {"known", "unknown", "not_applicable"}

def _checked_value(field, value):
    if value is None and field in NULLABLE_FIELDS:
        return None
    if field in BOOL_FIELDS:
        if type(value) is not bool:
            raise ValueError("Invalid known boolean field")
        return value
    if field == "required_review_count":
        if type(value) is not int or value < 0:
            raise ValueError("Invalid known review count")
        return value
    if field in LIST_FIELDS:
        if (not isinstance(value, list)
            or any(not isinstance(x, str) or not x or len(x) > 200 or "\n" in x for x in value)
            or len(set(value)) != len(value)):
            raise ValueError("Invalid known list field")
        return sorted(value)
    if not isinstance(value, str) or not value or len(value) > 1000 or "\n" in value:
        raise ValueError("Invalid known scalar field")
    if field == "full_name" and value not in NAMES:
        raise ValueError("Repository name outside existing Phase B scope")
    if field == "visibility" and value not in {"public", "private", "internal"}:
        raise ValueError("Invalid visibility")
    if field == "default_branch_head" and not re.fullmatch(r"[0-9a-f]{40}", value):
        raise ValueError("Invalid observed commit identity")
    return value

def _field_state(fields, field):
    state = fields.get(field, {"status": "unknown", "value": None, "source": "not_supplied"})
    if not isinstance(state, dict) or state.get("status") not in VALID_STATUS:
        raise ValueError("Invalid field state")
    status = state["status"]
    source = state.get("source", "not_supplied")
    if not isinstance(source, str) or not re.fullmatch(r"[a-z0-9_]{1,100}", source):
        raise ValueError("Invalid source attribution label")
    value = state.get("value")
    if status != "known":
        if value is not None:
            raise ValueError("Unobserved field cannot carry a value")
    else:
        value = _checked_value(field, value)
    return {"status": status, "value": value, "source": source}

def _index(snapshot, baseline=False):
    if not isinstance(snapshot, dict) or snapshot.get("schema") != SCHEMA:
        raise ValueError("Invalid rollback snapshot schema")
    repos = snapshot.get("repositories")
    if not isinstance(repos, list):
        raise ValueError("Invalid repository collection")
    out = {}
    seen_names = set()
    for row in repos:
        if not isinstance(row, dict):
            raise ValueError("Invalid repository row")
        rid = row.get("repository_id")
        if type(rid) is not int or rid not in ROLES or rid in out:
            raise ValueError("Repository identity outside the four targets or duplicate")
        if row.get("role", ROLES[rid]) != ROLES[rid]:
            raise ValueError("Repository identity role mismatch")
        fields = row.get("fields")
        if not isinstance(fields, dict) or set(fields) - set(FIELDS):
            raise ValueError("Unexpected snapshot field")
        normalized = {f: _field_state(fields, f) for f in FIELDS}
        name = normalized["full_name"]
        if name["status"] == "known":
            if name["value"] in seen_names:
                raise ValueError("Duplicate observed canonical repository name")
            seen_names.add(name["value"])
        out[rid] = normalized
    if baseline and set(out) != set(ROLES):
        raise ValueError("Baseline must identify all four repositories")
    return out

def _step_refs(role, field):
    # References only: the source runbook controls any owner-authorized operations.
    build = role.endswith("build")
    old = role.startswith("legacy")
    if field in {"full_name", "visibility"}:
        return ["BR-3" if old else "BR-2", "BR-5"] if build else ["CR-3" if old else "CR-2", "CR-6"]
    if field == "default_branch_head":
        return ["BR-5"] if build else ["CR-6"]
    if field.startswith("pages_") or field == "has_pages":
        return ["BR-5"] if build else (["CR-3", "CR-6"] if old else ["CR-2", "CR-6"])
    if field in {"has_discussions", "private_vulnerability_reporting"}:
        return ["BR-5"] if build else ["CR-5", "CR-6"]
    return ["BR-5"] if build else ["CR-6"]

def compare(baseline, observed):
    before = _index(baseline, baseline=True)
    after = _index(observed)
    counts = {"match": 0, "different": 0, "unknown_baseline": 0,
              "unknown_observation": 0, "not_applicable_baseline": 0}
    report = []
    differences = []
    for rid, role in ROLES.items():
        old = before[rid]
        current = after.get(rid, {})
        per_repo = []
        for field in FIELDS:
            expected = old[field]
            actual = current.get(field, {"status": "unknown", "value": None, "source": "repository_not_observed"})
            if expected["status"] == "unknown":
                status = "unknown_baseline"
            elif expected["status"] == "not_applicable":
                status = "not_applicable_baseline"
            elif actual["status"] == "unknown":
                status = "unknown_observation"
            elif actual["status"] == "not_applicable":
                status = "different"
            elif actual["value"] == expected["value"]:
                status = "match"
            else:
                status = "different"
            counts[status] += 1
            row = {"field": field, "comparison": status,
                   "baseline": expected, "observed": actual,
                   "existingRunbookStepRefs": _step_refs(role, field)}
            per_repo.append(row)
            if status == "different":
                differences.append({"repository_id": rid, "role": role, **row})
        report.append({"repository_id": rid, "role": role, "repositoryObserved": rid in after,
                       "fieldComparisons": per_repo})
    return {"schema": "pgextwin.phase-b-rollback-dry-run-result/v1",
            "mode": "dry_run_only", "actualRollbackPerformed": False,
            "settingsChanged": False, "executionAuthorized": False,
            "sourceRunbookPRs": [1499, 1417],
            "counts": counts, "repositories": report,
            "observedDifferencesForOwnerReview": differences,
            "unknownsAreNotMatches": True,
            "existingRunbookStepOrder": {"build": ["BR-1", "BR-2", "BR-3", "BR-4", "BR-5"],
                                         "catalog": ["CR-1", "CR-2", "CR-3", "CR-4", "CR-5", "CR-6"]},
            "actualFinalRollbackVerdict": None}

def main(argv=None):
    parser = argparse.ArgumentParser(description="Read-only comparison of pre-cutover and observed repository settings.")
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--observed", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        with args.baseline.open("r", encoding="utf-8") as f:
            baseline = json.load(f)
        with args.observed.open("r", encoding="utf-8") as f:
            observed = json.load(f)
        result = compare(baseline, observed)
    except (OSError, ValueError, TypeError, json.JSONDecodeError):
        # Don't echo filenames or input values on error.
        print(json.dumps({"mode": "dry_run_only", "error": "invalid_or_unreadable_snapshot",
                          "actualRollbackPerformed": False, "settingsChanged": False}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
