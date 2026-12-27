#!/usr/bin/env python3
"""Offline verifier for post-public external verification direct-input bundle."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "post-public-external-verification-manifest.json"
MAILTO_RE = re.compile(r"mailto:", re.IGNORECASE)

EXPECTED_TRACK_IDS = [
    "UNAUTH_SITE_AND_README",
    "RELEASE_AND_SIGNED_FEED",
    "WINDOWS_FRESH_INSTALL_E2E",
]


def verify_manifest(manifest: dict[str, Any], bundle_dir: Path) -> list[str]:
    errors: list[str] = []

    if manifest.get("schema") != "pgextwin.post_public_external_verification_direct_input_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    num = manifest.get("numerator", {})
    if num.get("postPublicExternalVerificationDirectInput", {}).get("after") != 1:
        errors.append("postPublicExternalVerificationDirectInput.after must be 1")
    if num.get("postPublicExternalVerificationActual", {}).get("actual") != 0:
        errors.append("postPublicExternalVerificationActual.actual must stay 0")
    if num.get("cleanProductionAppliedDocs", {}).get("actual") != 0:
        errors.append("cleanProductionAppliedDocs.actual must stay 0")
    if num.get("nonIncludedLiveDisplayed", {}).get("actual") != 8:
        errors.append("nonIncludedLiveDisplayed.actual must stay 8")
    if num.get("phaseBCutoverActual", {}).get("actual") != 0:
        errors.append("phaseBCutoverActual.actual must stay 0")

    cov = manifest.get("coverageSummary", {})
    if cov.get("trackCount") != 3:
        errors.append(f"expected 3 tracks, got {cov.get('trackCount')}")
    if cov.get("duplicateTrackCount") != 0 or cov.get("missingTrackCount") != 0:
        errors.append("duplicateTrackCount and missingTrackCount must be 0")

    tracks = manifest.get("tracks", [])
    if len(tracks) != 3:
        errors.append(f"expected 3 tracks in list, got {len(tracks)}")

    track_ids = [t.get("id") for t in tracks]
    if track_ids != EXPECTED_TRACK_IDS:
        errors.append(f"track IDs mismatch: {track_ids} != {EXPECTED_TRACK_IDS}")
    if len(set(track_ids)) != len(track_ids):
        errors.append("duplicate track IDs found")

    seen_step_ids: set[str] = set()
    tokens_ledger = manifest.get("nullTokensPreservation", {}).get("tokens", {})
    if not isinstance(tokens_ledger, dict) or len(tokens_ledger) != 14:
        errors.append(f"expected 14 preserved null tokens, got {len(tokens_ledger) if isinstance(tokens_ledger, dict) else 'n/a'}")
    else:
        for tok, entry in tokens_ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"token {tok} must be null / UNINJECTED_NULL")

    for t in tracks:
        tid = t.get("id")
        steps = t.get("executionSteps", [])
        if len(steps) < 3:
            errors.append(f"track {tid} has too few executionSteps: {len(steps)}")
        for st in steps:
            sid = st.get("stepId")
            if sid in seen_step_ids:
                errors.append(f"duplicate stepId: {sid}")
            seen_step_ids.add(sid)

        pfc = t.get("passFailCriteria", {})
        for key in ("pass", "fail", "holdOrNeedsDecision"):
            if not pfc.get(key):
                errors.append(f"track {tid} missing passFailCriteria.{key}")

        ev = t.get("evidenceSpec", {})
        if not ev.get("requiredItems") or not ev.get("redactionRule"):
            errors.append(f"track {tid} incomplete evidenceSpec")

        ab = t.get("abortAndRollbackConditions", {})
        if not ab.get("abortTrigger") or not ab.get("rollbackReference"):
            errors.append(f"track {tid} incomplete abortAndRollbackConditions")

        for req_tok in t.get("requiredNullTokensBeforeExecution", []):
            if req_tok not in tokens_ledger:
                errors.append(f"track {tid} references unknown token {req_tok}")

    if len(seen_step_ids) != cov.get("totalExecutionStepCount"):
        errors.append(
            f"totalExecutionStepCount mismatch: {len(seen_step_ids)} != {cov.get('totalExecutionStepCount')}"
        )

    gov = manifest.get("governance", {})
    for key, val in gov.items():
        if key.endswith("Executed") and val is not False:
            errors.append(f"governance.{key} must be False, got {val}")

    # Ensure zero real email addresses (mailto:user@...) in manifest or runbook
    for fname in ("post-public-external-verification-manifest.json", "POST-PUBLIC-EXTERNAL-VERIFICATION-RUNBOOK.md"):
        fpath = bundle_dir / fname
        if not fpath.exists():
            errors.append(f"missing companion file: {fname}")
            continue
        text = fpath.read_text(encoding="utf-8")
        if re.search(r"mailto:[A-Za-z0-9._%+-]+@", text, re.IGNORECASE):
            errors.append(f"forbidden personal mailto: address detected in {fname}")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    args = parser.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    errors = verify_manifest(manifest, args.manifest.resolve().parent)
    if errors:
        for e in errors:
            print(f"FAIL: {e}")
        return 1

    print("PASS: post-public external verification direct-input bundle (3 tracks, 15 steps, 14 null tokens) succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
