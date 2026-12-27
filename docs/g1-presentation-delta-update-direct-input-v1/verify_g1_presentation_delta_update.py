#!/usr/bin/env python3
"""Offline verifier for the G1 presentation delta update direct-input bundle (v1)."""

from __future__ import annotations

import json
import pathlib
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "g1-presentation-delta-update-manifest.json"

EXPECTED_DELTA_PRS = [1498, 1499, 1500]
EXPECTED_DELTA_HEADS = {
    1498: "2d930f77c212715d45f193977d1f605bd3a5e919",
    1499: "a03a6acbc6fac339a6edaae61141263446987c53",
    1500: "4d6a25a100666ab10c6b48197f818bdf22b19de1",
}


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "g1-presentation-delta-update-manifest.json")

    if m.get("schema") != "pgextwin.g1-presentation-delta-update-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    base = m["basePresentationRef"]
    if base.get("pr") != 1497 or base.get("head") != "cd2804ee12d71c0269824f25460e598d78cda029" or base.get("recreated") is not False:
        errors.append("basePresentationRef must anchor #1497 without recreation")

    num = m["numerator"]
    if (num["g1PresentationDeltaUpdateDirectInput"]["before"], num["g1PresentationDeltaUpdateDirectInput"]["after"]) != (0, 1):
        errors.append("g1PresentationDeltaUpdateDirectInput must be 0->1")
    if num["g1OwnerFinalConfirmationActual"]["actual"] != 0:
        errors.append("g1OwnerFinalConfirmationActual must stay 0/1")
    if num["phaseBCutoverActual"]["actual"] != 0 or num["phaseBCutoverActual"]["denominator"] != 2:
        errors.append("phaseBCutoverActual must stay 0/2")
    if (num["nonIncludedLiveDisplayed"]["actual"], num["nonIncludedLiveDisplayed"]["denominator"]) != (8, 29):
        errors.append("nonIncludedLiveDisplayed must stay 8/29")
    if (num["nonIncludedLivePageSwitched"]["actual"], num["nonIncludedLivePageSwitched"]["denominator"]) != (0, 21):
        errors.append("nonIncludedLivePageSwitched must stay 0/21")
    if (num["nonIncludedCandidateReflectionPatchReady"]["actual"], num["nonIncludedCandidateReflectionPatchReady"]["denominator"]) != (21, 21):
        errors.append("nonIncludedCandidateReflectionPatchReady must be 21/21")
    if num["cliCandidateCompleteActual"]["actual"] != 0:
        errors.append("cliCandidateCompleteActual must stay 0/1")
    if num["cleanProductionAppliedDocs"]["actual"] != 0:
        errors.append("cleanProductionAppliedDocs must stay 0/68")

    # Delta PRs: exact 3, zero duplicates, zero missing
    deltas = m["deltasSincePr1497"]
    seen_prs: set[int] = set()
    seen_ids: set[str] = set()
    for idx, d in enumerate(deltas, 1):
        pr = d["pr"]
        did = d["id"]
        if d["deltaIndex"] != idx:
            errors.append(f"delta {did}: deltaIndex={d['deltaIndex']} != {idx}")
        if pr in seen_prs:
            errors.append(f"duplicate delta PR: #{pr}")
        if did in seen_ids:
            errors.append(f"duplicate delta id: {did}")
        seen_prs.add(pr)
        seen_ids.add(did)
        if pr in EXPECTED_DELTA_HEADS and d["head"] != EXPECTED_DELTA_HEADS[pr]:
            errors.append(f"PR #{pr} HEAD mismatch: got {d['head']}, want {EXPECTED_DELTA_HEADS[pr]}")
    if sorted(seen_prs) != EXPECTED_DELTA_PRS:
        errors.append(f"delta PR set mismatch: got {sorted(seen_prs)}, want {EXPECTED_DELTA_PRS}")

    # No-delta items: unique IDs, all NO_DELTA with evidence
    no_deltas = m["noDeltaItemsSincePr1497"]
    if len(no_deltas) != 9:
        errors.append(f"expected 9 no-delta items, got {len(no_deltas)}")
    nd_ids: set[str] = set()
    for nd in no_deltas:
        if nd["id"] in nd_ids or nd["id"] in seen_ids:
            errors.append(f"duplicate id in noDeltaItemsSincePr1497: {nd['id']}")
        nd_ids.add(nd["id"])
        if nd.get("status") != "NO_DELTA" or not nd.get("evidence"):
            errors.append(f"no-delta item {nd['id']} missing NO_DELTA status or evidence")

    # Coverage summary consistency
    cov = m["coverageSummary"]
    if cov["deltaPrCount"] != len(deltas) or cov["noDeltaAnchorCount"] != len(no_deltas):
        errors.append("coverageSummary counts do not match arrays")
    if cov["duplicateItemCount"] != 0 or cov["missingDeltaPrCount"] != 0:
        errors.append("duplicateItemCount and missingDeltaPrCount must be 0")
    if cov["placeholder12DecidedCount"] != 12 or cov["inheritedDocNullTokensCount"] != 18 or cov["inheritedAdminNullObservationsCount"] != 5 or cov["deltaAddedNullFieldsCount"] != 7:
        errors.append("coverageSummary placeholder/null counts mismatch")

    # Placeholder 12 policy
    p12 = m["placeholder12DecidedPolicy"]
    if p12.get("reQuestioningForbidden") is not True:
        errors.append("placeholder12DecidedPolicy.reQuestioningForbidden must be true")

    # Null tokens strictly null
    np = m["nullTokensPreservation"]
    if np.get("allValuesStrictlyNull") is not True:
        errors.append("allValuesStrictlyNull must be true")
    added = np["deltaAddedNullFields"]
    checked_nulls = 0
    for group_name, group in added.items():
        for k, v in group.items():
            checked_nulls += 1
            if v is not None:
                errors.append(f"nullTokensPreservation.deltaAddedNullFields.{group_name}.{k} must remain null, got {v!r}")
    if checked_nulls != 7:
        errors.append(f"expected 7 delta-added null fields, got {checked_nulls}")

    # Governance
    gov = m["governance"]
    for true_key in ("draftOnly", "deltaOnlyNoRecreationOfPr1497", "noOverlapWithDotLane"):
        if gov.get(true_key) is not True:
            errors.append(f"governance.{true_key} must be true")
    for k, v in gov.items():
        if k in ("draftOnly", "deltaOnlyNoRecreationOfPr1497", "noOverlapWithDotLane"):
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    # Companion doc check
    doc_path = bundle_dir / "G1-PRESENTATION-DELTA-UPDATE.md"
    if not doc_path.is_file():
        errors.append("missing G1-PRESENTATION-DELTA-UPDATE.md")
    else:
        doc_text = doc_path.read_text(encoding="utf-8")
        for needle in ("#1497", "#1498", "#1499", "#1500", "0/1", "0/2", "8/29", "0/21"):
            if needle not in doc_text:
                errors.append(f"G1-PRESENTATION-DELTA-UPDATE.md missing {needle}")

    return errors


def main() -> int:
    errors = verify_bundle()
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: G1 delta update verified (3 delta PRs #1498/#1499/#1500, 9 no-delta anchors, 0 duplicates, 0 missing, all null tokens preserved).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
