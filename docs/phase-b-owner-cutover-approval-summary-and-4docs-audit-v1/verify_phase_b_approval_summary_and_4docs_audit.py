#!/usr/bin/env python3
"""Offline verifier for Phase B Owner Cutover Approval Summary and 4-Doc Consistency Audit."""

import json
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = BASE_DIR / "manifest.json"
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
CANDIDATE_SHA = "ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863"


def verify_pack() -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    summary_text = (BASE_DIR / manifest["files"]["approvalSummaryJa"]).read_text(encoding="utf-8")
    audit_text = (BASE_DIR / manifest["files"]["fourDocsAudit"]).read_text(encoding="utf-8")

    # 1. Required measured run IDs & candidate SHA-256 caveat present in both docs
    for run_id in ("52164260529", "52164295745", "52164260518", "9db2ef3"):
        if run_id not in summary_text:
            raise AssertionError(f"Missing measured value {run_id} in approval summary")
    for label, text in [("summary", summary_text), ("audit", audit_text)]:
        if CANDIDATE_SHA not in text:
            raise AssertionError(f"Missing candidate SHA-256 in {label}")
        if "正式 Release" not in text:
            raise AssertionError(f"Missing candidate-vs-official Release distinction in {label}")
        if EMAIL_RE.findall(text):
            raise AssertionError(f"Forbidden email address in {label}")

    # 2. Four documents symmetry and uniqueness
    docs = manifest["fourDocsAudit"]["documents"]
    ids = [d["id"] for d in docs]
    duplicates = len(ids) - len(set(ids))
    missing = 0
    if len(docs) != 4:
        missing += abs(4 - len(docs))
    for doc in docs:
        if doc["status"] != "PASS":
            raise AssertionError(f"Doc {doc['id']} not PASS")
        if doc["targetPath"] not in summary_text or doc["targetPath"] not in audit_text:
            missing += 1
        if doc["sourceSha256"] not in audit_text:
            missing += 1

    # 3. Official release values strictly null
    null_vals = manifest["nullMaintainedOfficialReleaseValues"]
    for entry in null_vals:
        if entry["value"] is not None:
            raise AssertionError(f"Official release value {entry['token']} must remain null")
        if not entry.get("resolutionCondition"):
            raise AssertionError(f"Missing resolutionCondition for {entry['token']}")

    # 4. Measured candidate flag & governance flags
    ev = manifest["measuredCandidateEvidence"]
    if ev["candidateCliExeSha256"] != CANDIDATE_SHA or ev["isOfficialReleaseSha256"] is not False:
        raise AssertionError("Candidate SHA-256 metadata invalid")

    gov = manifest["governance"]
    if not gov.get("stagingDraftPrOnly"):
        raise AssertionError("stagingDraftPrOnly must be true")
    for k, v in gov.items():
        if k != "stagingDraftPrOnly" and v is not False:
            raise AssertionError(f"Governance flag {k} must remain false")

    if duplicates != 0 or missing != 0:
        raise AssertionError(f"Verification failed: duplicates={duplicates}, missing={missing}")

    return {
        "status": "PASS",
        "approvalSummaryReady": manifest["counters"]["cutoverApprovalSummaryAfter"],
        "fourDocsVerified": manifest["counters"]["fourDocsConsistencyVerified"],
        "officialReleaseNullValues": len(null_vals),
        "duplicates": duplicates,
        "missing": missing,
    }


def main() -> int:
    print(json.dumps(verify_pack(), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
