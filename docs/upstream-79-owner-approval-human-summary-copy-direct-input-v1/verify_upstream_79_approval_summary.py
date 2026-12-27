#!/usr/bin/env python3
"""Offline verifier for the upstream-79 owner approval human summary copy direct-input bundle."""

from __future__ import annotations

import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "upstream-79-owner-approval-summary-manifest.json"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "upstream-79-owner-approval-summary-manifest.json")

    if m.get("schema") != "pgextwin.upstream-79-owner-approval-human-summary-copy-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    sn = num["upstream79OwnerApprovalHumanSummaryDirectInput"]
    if (sn["before"], sn["after"], sn["denominator"]) != (0, 1, 1):
        errors.append("summary direct-input numerator must be 0->1/1")
    if (num["upstreamOwnerApprovedActual"]["actual"], num["upstreamOwnerApprovedActual"]["denominator"]) != (0, 79):
        errors.append("upstreamOwnerApprovedActual must stay 0/79")
    if (num["upstreamActualSent"]["actual"], num["upstreamActualSent"]["denominator"]) != (0, 79):
        errors.append("upstreamActualSent must stay 0/79")

    refs = m["authoritativeRefs"]
    if refs.get("ownerApprovalPresentationPackPR") != 1418 or refs.get("actualSendExecutionDirectInputPR") != 1420:
        errors.append("authoritativeRefs must anchor #1418 and #1420")
    if refs.get("recreatedExistingPacks") is not False:
        errors.append("recreatedExistingPacks must be false")

    rc = m["reconciledCounts"]
    if rc["totalItems"] != 79:
        errors.append(f"totalItems must be 79, got {rc['totalItems']}")
    if (rc["contributionOrReportCount"], rc["permissionRequestCount"]) != (25, 54):
        errors.append("category split must be 25/54")
    if rc["contributionOrReportCount"] + rc["permissionRequestCount"] != rc["totalItems"]:
        errors.append("25 + 54 must equal totalItems")
    if (rc["readyCount"], rc["deferCount"], rc["watchCount"], rc["holdCount"]) != (24, 1, 6, 48):
        errors.append("status split must be ready24/defer1/watch6/hold48")
    if rc["readyCount"] + rc["deferCount"] != 25 or rc["watchCount"] + rc["holdCount"] != 54:
        errors.append("sub-breakdowns must sum to 25 and 54")
    if rc["duplicateIdCount"] != 0 or rc["missingItemCount"] != 0:
        errors.append("duplicateIdCount and missingItemCount must be 0")
    if sum(rc["byDestinationType"].values()) != 79:
        errors.append("byDestinationType must sum to 79")
    if rc["watchSubBreakdown"]["alreadyPostedPublicWatch"] + rc["watchSubBreakdown"]["nonPublicOrUnidentifiedWatch"] != 6:
        errors.append("watchSubBreakdown must sum to 6")
    if rc["holdSubBreakdown"]["withReceiptPr"] + rc["holdSubBreakdown"]["withoutReceiptPr"] != 48:
        errors.append("holdSubBreakdown must sum to 48")

    # Owner numbered options
    opts = m["ownerDecisionOptions"]
    if [o["optionNumber"] for o in opts] != [1, 2, 3]:
        errors.append("ownerDecisionOptions must have numbered options 1, 2, 3")

    # Null registry
    null_reg = m["unconfirmedValuesNullRegistry"]
    for k, v in null_reg.items():
        if v is not None:
            errors.append(f"unconfirmedValuesNullRegistry.{k} must remain null, got {v!r}")

    # Governance
    gov = m["governance"]
    true_keys = (
        "draftOnly",
        "publicSafeMinimalInfoOnly",
        "noPrivateMappingOrRecipientOrBodyTranscribed",
        "noDuplicationOfPr1418OrPr1420",
        "allUnconfirmedValuesStrictlyNull",
    )
    for k in true_keys:
        if gov.get(k) is not True:
            errors.append(f"governance.{k} must be true")
    for k, v in gov.items():
        if k in true_keys:
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    # Human summary markdown checks (4 sections, zero email/mailto leakage)
    doc_path = bundle_dir / "UPSTREAM-79-OWNER-APPROVAL-HUMAN-SUMMARY-JA.md"
    if not doc_path.is_file():
        errors.append("missing UPSTREAM-79-OWNER-APPROVAL-HUMAN-SUMMARY-JA.md")
    else:
        txt = doc_path.read_text(encoding="utf-8")
        for needle in (
            "79件",
            "25件",
            "54件",
            "24件",
            "defer",
            "watch",
            "hold",
            "48件",
            "6件",
            "1件",
            "#1418",
            "#1420",
            "1. ",
            "2. ",
            "3. ",
        ):
            if needle not in txt:
                errors.append(f"summary markdown missing {needle!r}")
        if "mailto:" in txt or EMAIL_RE.search(txt):
            errors.append("summary markdown must not contain email addresses or mailto:")

    return errors


def main() -> int:
    errors = verify_bundle()
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: upstream-79 owner approval human summary verified (79=25+54, ready24/defer1/watch6/hold48, 0 duplicates, 0 missing, 0/79 approved/sent).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
