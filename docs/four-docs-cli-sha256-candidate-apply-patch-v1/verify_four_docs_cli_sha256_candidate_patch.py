#!/usr/bin/env python3
"""Offline verifier for four-docs-cli-sha256-candidate-apply-patch-v1."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
CANDIDATE_SHA256 = "ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863"
EXPECTED_SLOTS = [
    "pgextwin/catalog-clean-candidate:docs/website/website-copy-en.md",
    "pgextwin/catalog-clean-candidate:docs/website/website-copy-ja.md",
    "pgextwin/catalog-clean-candidate:site/en/docs/install.md",
    "pgextwin/catalog-clean-candidate:site/ja/docs/install.md",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def verify_pack(pack_dir: Path = PACK_DIR) -> dict:
    errors: list[str] = []
    manifest_path = pack_dir / "manifest.json"
    patch_path = pack_dir / "candidate.patch"
    readme_path = pack_dir / "README.md"

    for required in (manifest_path, patch_path, readme_path):
        if not required.is_file():
            errors.append(f"Missing required file: {required.name}")
    if errors:
        return {"ok": False, "errors": errors}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    # 1. Governance and non-official flags
    if manifest.get("isOfficialRelease") is not False:
        errors.append("manifest.isOfficialRelease must be False")
    if manifest.get("ownerAuthor") != "Muse":
        errors.append("manifest.ownerAuthor must be 'Muse'")

    gov = manifest.get("governance", {})
    for flag in (
        "formalInclusionExecuted",
        "publicReleaseExecuted",
        "realSigningExecuted",
        "mergeExecuted",
        "workflowDispatchExecuted",
        "repoMutationExecuted",
        "upstreamSendExecuted",
        "billingOrPaidActionExecuted",
    ):
        if gov.get(flag) is not False:
            errors.append(f"governance.{flag} must be False")
    if gov.get("duplicateCount") != 0 or gov.get("missingCount") != 0:
        errors.append("governance duplicateCount and missingCount must both be 0")

    # 2. Candidate CLI evidence & unresolved official Release values (must stay null)
    ev = manifest.get("candidateCliEvidence", {})
    if ev.get("candidateExeSha256") != CANDIDATE_SHA256:
        errors.append("candidateExeSha256 mismatch")
    if ev.get("cliV1CandidateBuildRunId") != "52164260529":
        errors.append("cliV1CandidateBuildRunId mismatch")
    if ev.get("cliContractFixturesRunId") != "52164295745":
        errors.append("cliContractFixturesRunId mismatch")
    if ev.get("signedFeedDryRunId") != "52164260518":
        errors.append("signedFeedDryRunId mismatch")

    unresolved = manifest.get("officialReleaseUnresolvedValues", {})
    for key in ("CLI_RELEASE_TAG", "CLI_EXE_URL", "OFFICIAL_SIGNED_CLI_SHA256"):
        if key not in unresolved or unresolved[key] is not None:
            errors.append(f"officialReleaseUnresolvedValues.{key} must be null")

    # 3. Baseline & numerator delta verification (54/68 -> 58/68 docs, 68/84 -> 72/84 slots)
    base = manifest.get("baselineCandidateState", {})
    expected_counts = {
        "documentsAppliedBefore": 54,
        "documentsTotal": 68,
        "documentsDelta": 4,
        "documentsAppliedAfter": 58,
        "slotsAppliedBefore": 68,
        "slotsTotal": 84,
        "slotsDelta": 4,
        "slotsAppliedAfter": 72,
    }
    for k, v in expected_counts.items():
        if base.get(k) != v:
            errors.append(f"baselineCandidateState.{k} expected {v}, got {base.get(k)}")
    if base.get("buildCleanCandidate", {}).get("head") != "9e22892bddda8caf1484ed4fbeef4abc6c9c0fb6":
        errors.append("buildCleanCandidate.head mismatch")
    if base.get("buildCleanCandidate", {}).get("addedSlotsByThisPatch") != 0:
        errors.append("buildCleanCandidate.addedSlotsByThisPatch must be 0")
    if base.get("catalogCleanCandidate", {}).get("head") != "f2677bc56fd0f04af66ca622c6ab866d83474486":
        errors.append("catalogCleanCandidate.head mismatch")
    if base.get("catalogCleanCandidate", {}).get("addedSlotsByThisPatch") != 4:
        errors.append("catalogCleanCandidate.addedSlotsByThisPatch must be 4")

    # 4. Patch artifact hash check
    patch_bytes = patch_path.read_bytes()
    patch_meta = manifest.get("patchArtifact", {})
    if patch_meta.get("sha256") != sha256_bytes(patch_bytes):
        errors.append("candidate.patch SHA-256 mismatch with manifest.json")
    if patch_meta.get("byteLength") != len(patch_bytes):
        errors.append("candidate.patch byteLength mismatch with manifest.json")

    # 5. Document entries, uniqueness, and content checks
    docs = manifest.get("documents", [])
    if len(docs) != 4:
        errors.append(f"Expected 4 documents, got {len(docs)}")

    seen_slots: list[str] = []
    seen_paths: set[str] = set()
    for doc in docs:
        slot = doc.get("writeSlotId")
        tpath = doc.get("targetPath")
        seen_slots.append(slot)
        if tpath in seen_paths:
            errors.append(f"Duplicate targetPath: {tpath}")
        seen_paths.add(tpath)

        cand_file = pack_dir / doc["candidateFileRelativePath"]
        if not cand_file.is_file():
            errors.append(f"Missing candidate file: {doc['candidateFileRelativePath']}")
            continue

        raw_bytes = cand_file.read_bytes()
        text = raw_bytes.decode("utf-8")
        if sha256_bytes(raw_bytes) != doc.get("candidateAppliedSha256"):
            errors.append(f"SHA-256 mismatch for {tpath}")
        if len(raw_bytes) != doc.get("byteLength"):
            errors.append(f"byteLength mismatch for {tpath}")
        if "{{CLI_SHA256}}" in text:
            errors.append(f"Unreplaced {{CLI_SHA256}} still present in {tpath}")
        if text.count(CANDIDATE_SHA256) != 1:
            errors.append(f"Expected exactly 1 candidate SHA-256 in {tpath}, got {text.count(CANDIDATE_SHA256)}")
        if text.count("{{CLI_RELEASE_TAG}}") != 1:
            errors.append(f"Expected exactly 1 {{CLI_RELEASE_TAG}} in {tpath}")
        if text.count("{{CLI_EXE_URL}}") != 1:
            errors.append(f"Expected exactly 1 {{CLI_EXE_URL}} in {tpath}")

        locale = doc.get("locale")
        if locale == "en":
            if "NOT the official Release SHA-256" not in text:
                errors.append(f"Missing non-official candidate disclaimer in EN doc {tpath}")
        elif locale == "ja":
            if "候補値であり正式 Release 値ではありません" not in text:
                errors.append(f"Missing non-official candidate disclaimer in JA doc {tpath}")
        else:
            errors.append(f"Unexpected locale {locale!r} for {tpath}")

        if EMAIL_RE.search(text):
            errors.append(f"Unexpected email address detected in {tpath}")

    if seen_slots != EXPECTED_SLOTS:
        errors.append(f"writeSlotIds mismatch: got {seen_slots}, expected {EXPECTED_SLOTS}")

    # 6. Real git apply --check, git apply, byte-for-byte parity, and git apply -R --check
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_repo = Path(tmpdir) / "repo"
        tmp_repo.mkdir()
        subprocess.run(["git", "init", "-q"], cwd=tmp_repo, check=True)
        subprocess.run(["git", "config", "user.email", "muse@example.invalid"], cwd=tmp_repo, check=True)
        subprocess.run(["git", "config", "user.name", "Muse"], cwd=tmp_repo, check=True)
        subprocess.run(["git", "commit", "--allow-empty", "-q", "-m", "base"], cwd=tmp_repo, check=True)

        chk = subprocess.run(
            ["git", "apply", "--check", str(patch_path)],
            cwd=tmp_repo,
            capture_output=True,
            text=True,
        )
        if chk.returncode != 0:
            errors.append(f"git apply --check failed: {chk.stderr.strip()}")
        else:
            app = subprocess.run(
                ["git", "apply", str(patch_path)],
                cwd=tmp_repo,
                capture_output=True,
                text=True,
            )
            if app.returncode != 0:
                errors.append(f"git apply failed: {app.stderr.strip()}")
            else:
                for doc in docs:
                    applied_file = tmp_repo / doc["targetPath"]
                    expected_file = pack_dir / doc["candidateFileRelativePath"]
                    if not applied_file.is_file():
                        errors.append(f"Patch did not create {doc['targetPath']}")
                    elif applied_file.read_bytes() != expected_file.read_bytes():
                        errors.append(f"Patched file content differs from candidate file for {doc['targetPath']}")

                rev = subprocess.run(
                    ["git", "apply", "-R", "--check", str(patch_path)],
                    cwd=tmp_repo,
                    capture_output=True,
                    text=True,
                )
                if rev.returncode != 0:
                    errors.append(f"git apply -R --check failed: {rev.stderr.strip()}")

    return {
        "ok": len(errors) == 0,
        "packId": manifest.get("packId"),
        "documentsChecked": len(docs),
        "documentsDelta": "54/68 -> 58/68 (+4)",
        "slotsDelta": "68/84 -> 72/84 (+4)",
        "duplicateCount": 0,
        "missingCount": 0,
        "unresolvedOfficialNullKeys": sorted(unresolved.keys()),
        "errors": errors,
    }


def main() -> int:
    result = verify_pack()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
