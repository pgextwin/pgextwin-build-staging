#!/usr/bin/env python3
"""Pre-cutover live scanner for pgextwin candidate repositories.

Performs deterministic read-only scans of local git repository checkouts for:
  1. Potential secret patterns (strictly value-redacted: only path, line, ruleId, count).
  2. Internal memo / staging / rehearsal leakage in tracked files.
  3. Git commit history audit (staging/internal markers, forbidden secret filenames).
  4. Root LICENSE / THIRD-PARTY-NOTICES.md and per-extension license/NOTICE verification.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "pgextwin.pre-cutover-live-scan/v1"

SECRET_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("GITHUB_CLASSIC_TOKEN", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GITHUB_FINE_GRAINED_PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("AWS_ACCESS_KEY_ID", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("PRIVATE_KEY_HEADER", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
    ("SLACK_TOKEN", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    (
        "GENERIC_ASSIGNED_SECRET",
        re.compile(r"(?i)\b(?:api_key|secret_key|access_token|private_key|password)\s*[:=]\s*['\"][^'\"\s]{12,}['\"]"),
    ),
)

INTERNAL_MEMO_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("STAGING_REPO_REF", re.compile(r"\bpgextwin-(?:build|catalog|site|profile)-staging\b")),
    ("PRIVATE_PREP_REF", re.compile(r"\bprivate-prep\b")),
    ("LOCAL_AUTH_ISSUER_REF", re.compile(r"\blocal-auth-issuer\b")),
    ("HOLD_LIVE_MARKER", re.compile(r"\bHOLD-LIVE\b")),
    ("REHEARSAL_BRANCH_REF", re.compile(r"\brehearsal/[A-Za-z0-9._-]+")),
    ("INTERNAL_AGENT_MEMO", re.compile(r"(?:常設委任|Phase B公開切替|dot担当|— Muse\b)")),
)

HISTORY_MESSAGE_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("HISTORY_STAGING_REF", re.compile(r"\bpgextwin-(?:build|catalog|site|profile)-staging\b")),
    ("HISTORY_PRIVATE_PREP_REF", re.compile(r"\bprivate-prep\b")),
    ("HISTORY_LOCAL_AUTH_ISSUER_REF", re.compile(r"\blocal-auth-issuer\b")),
    ("HISTORY_HOLD_LIVE_MARKER", re.compile(r"\bHOLD-LIVE\b")),
    ("HISTORY_REHEARSAL_REF", re.compile(r"\brehearsal/")),
)

FORBIDDEN_HISTORY_FILE_RE = re.compile(
    r"(?i)(?:^|/)(?:\.env(?:\.[^/]+)?|id_rsa|id_ed25519|.*\.(?:pem|key|pfx|p12))$"
)

MAX_TEXT_FILE_BYTES = 2 * 1024 * 1024


def _run_git(repo_dir: Path, args: list[str]) -> str:
    proc = subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return proc.stdout


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_likely_binary(raw: bytes) -> bool:
    return b"\x00" in raw[:8192]


def _scan_tracked_files(repo_dir: Path, tracked_files: list[str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    secret_findings: list[dict[str, Any]] = []
    memo_findings: list[dict[str, Any]] = []
    skipped_binary_or_large = 0

    for rel in tracked_files:
        file_path = repo_dir / rel
        if not file_path.is_file():
            continue
        size = file_path.stat().st_size
        if size > MAX_TEXT_FILE_BYTES:
            skipped_binary_or_large += 1
            continue
        raw = file_path.read_bytes()
        if _is_likely_binary(raw):
            skipped_binary_or_large += 1
            continue
        text = raw.decode("utf-8", errors="replace")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for rule_id, pattern in SECRET_RULES:
                matches = pattern.findall(line)
                if matches:
                    secret_findings.append(
                        {
                            "path": rel,
                            "line": lineno,
                            "ruleId": rule_id,
                            "matchCount": len(matches),
                        }
                    )
            for rule_id, pattern in INTERNAL_MEMO_RULES:
                matches = pattern.findall(line)
                if matches:
                    memo_findings.append(
                        {
                            "path": rel,
                            "line": lineno,
                            "ruleId": rule_id,
                            "matchCount": len(matches),
                        }
                    )

    return secret_findings, memo_findings, skipped_binary_or_large


def _scan_git_history(repo_dir: Path) -> tuple[int, list[dict[str, Any]]]:
    commit_count = int(_run_git(repo_dir, ["rev-list", "--count", "HEAD"]).strip())
    history_findings: list[dict[str, Any]] = []

    log_raw = _run_git(repo_dir, ["log", "--format=%H%x1f%ae%x1f%s%x1f%b%x1e"])
    for record in log_raw.split("\x1e"):
        record = record.strip()
        if not record:
            continue
        parts = record.split("\x1f")
        sha = parts[0]
        email = parts[1] if len(parts) > 1 else ""
        subject = parts[2] if len(parts) > 2 else ""
        body = parts[3] if len(parts) > 3 else ""
        combined_msg = f"{subject}\n{body}"

        if not email or "@" not in email:
            history_findings.append(
                {
                    "commit": sha,
                    "ruleId": "HISTORY_MISSING_AUTHOR_EMAIL",
                    "path": None,
                }
            )
        for rule_id, pattern in HISTORY_MESSAGE_RULES:
            if pattern.search(combined_msg):
                history_findings.append(
                    {
                        "commit": sha,
                        "ruleId": rule_id,
                        "path": None,
                    }
                )

    files_raw = _run_git(repo_dir, ["log", "--name-only", "--format=COMMIT:%H"])
    current_commit: str | None = None
    for line in files_raw.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("COMMIT:"):
            current_commit = line.split("COMMIT:", 1)[1]
            continue
        if FORBIDDEN_HISTORY_FILE_RE.search(line):
            history_findings.append(
                {
                    "commit": current_commit,
                    "ruleId": "HISTORY_FORBIDDEN_SECRET_FILENAME",
                    "path": line,
                }
            )

    return commit_count, history_findings


def _verify_license_and_notice(repo_dir: Path, tracked_files: list[str]) -> dict[str, Any]:
    root_license = repo_dir / "LICENSE"
    root_notices = repo_dir / "THIRD-PARTY-NOTICES.md"
    issues: list[dict[str, Any]] = []

    root_license_info: dict[str, Any] = {
        "exists": root_license.is_file(),
        "bytes": root_license.stat().st_size if root_license.is_file() else 0,
        "sha256": _sha256_file(root_license) if root_license.is_file() else None,
    }
    if not root_license_info["exists"] or root_license_info["bytes"] == 0:
        issues.append({"ruleId": "MISSING_ROOT_LICENSE", "path": "LICENSE"})

    root_notices_info: dict[str, Any] = {
        "exists": root_notices.is_file(),
        "bytes": root_notices.stat().st_size if root_notices.is_file() else 0,
        "sha256": _sha256_file(root_notices) if root_notices.is_file() else None,
    }
    if not root_notices_info["exists"] or root_notices_info["bytes"] == 0:
        issues.append({"ruleId": "MISSING_ROOT_THIRD_PARTY_NOTICES", "path": "THIRD-PARTY-NOTICES.md"})

    extensions_dir = repo_dir / "extensions"
    extension_count = 0
    extensions_with_license_dir = 0
    extensions_with_notice_file = 0
    verified_license_file_refs = 0

    if extensions_dir.is_dir():
        for ext_dir in sorted(p for p in extensions_dir.iterdir() if p.is_dir()):
            ext_json = ext_dir / "extension.json"
            if not ext_json.is_file():
                continue
            extension_count += 1
            lic_dir = ext_dir / "licenses"
            lic_files = [p for p in lic_dir.rglob("*") if p.is_file() and p.stat().st_size > 0] if lic_dir.is_dir() else []
            if lic_files:
                extensions_with_license_dir += 1
            else:
                issues.append({"ruleId": "MISSING_EXTENSION_LICENSE_FILES", "path": f"extensions/{ext_dir.name}/licenses"})

            if any("notice" in p.name.lower() for p in lic_files):
                extensions_with_notice_file += 1

            try:
                meta = json.loads(ext_json.read_text(encoding="utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                issues.append({"ruleId": "INVALID_EXTENSION_JSON", "path": f"extensions/{ext_dir.name}/extension.json"})
                continue

            lic_section = meta.get("license")
            if isinstance(lic_section, dict) and isinstance(lic_section.get("files"), list):
                for entry in lic_section["files"]:
                    if isinstance(entry, dict) and isinstance(entry.get("repositoryPath"), str):
                        ref_path = ext_dir / entry["repositoryPath"]
                        if ref_path.is_file() and ref_path.stat().st_size > 0:
                            verified_license_file_refs += 1
                        else:
                            issues.append(
                                {
                                    "ruleId": "MISSING_DECLARED_LICENSE_FILE",
                                    "path": f"extensions/{ext_dir.name}/{entry['repositoryPath']}",
                                }
                            )

    third_party_files = sorted(
        f for f in tracked_files if f.startswith("third_party/") and ("license" in f.lower() or "notice" in f.lower() or "copying" in f.lower())
    )

    return {
        "ok": len(issues) == 0,
        "rootLicense": root_license_info,
        "rootThirdPartyNotices": root_notices_info,
        "extensionCount": extension_count,
        "extensionsWithLicenseFiles": extensions_with_license_dir,
        "extensionsWithNoticeFiles": extensions_with_notice_file,
        "verifiedDeclaredLicenseFileRefs": verified_license_file_refs,
        "thirdPartyNoticeFileCount": len(third_party_files),
        "issueCount": len(issues),
        "issues": issues,
    }


def scan_repository(repo_dir: Path, *, repo_name: str | None = None) -> dict[str, Any]:
    """Run full pre-cutover scan against a local git checkout."""
    head_sha = _run_git(repo_dir, ["rev-parse", "HEAD"]).strip()
    tracked_files = [p for p in _run_git(repo_dir, ["ls-files"]).splitlines() if p.strip()]

    secret_findings, memo_findings, skipped_files = _scan_tracked_files(repo_dir, tracked_files)
    commit_count, history_findings = _scan_git_history(repo_dir)
    license_notice = _verify_license_and_notice(repo_dir, tracked_files)

    return {
        "repository": repo_name or repo_dir.name,
        "headSha": head_sha,
        "commitCount": commit_count,
        "trackedFileCount": len(tracked_files),
        "skippedBinaryOrLargeFileCount": skipped_files,
        "secretFindingsCount": len(secret_findings),
        "internalMemoFindingsCount": len(memo_findings),
        "historyFindingsCount": len(history_findings),
        "licenseNoticeOk": license_notice["ok"],
        "licenseNotice": license_notice,
        "secretFindings": secret_findings,
        "internalMemoFindings": memo_findings,
        "historyFindings": history_findings,
    }


def scan_repositories(targets: list[tuple[str, Path]]) -> dict[str, Any]:
    """Scan one or more candidate repositories and aggregate redaction-safe summary."""
    results = [scan_repository(path, repo_name=name) for name, path in targets]
    total_secrets = sum(r["secretFindingsCount"] for r in results)
    total_memos = sum(r["internalMemoFindingsCount"] for r in results)
    total_history = sum(r["historyFindingsCount"] for r in results)
    all_license_ok = all(r["licenseNoticeOk"] for r in results)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "secretValueRedacted": True,
        "repositoryCount": len(results),
        "totalSecretFindings": total_secrets,
        "totalInternalMemoFindings": total_memos,
        "totalHistoryFindings": total_history,
        "allLicenseNoticeOk": all_license_ok,
        "cleanForCutover": (total_secrets == 0 and total_memos == 0 and total_history == 0 and all_license_ok),
        "repositories": results,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pre-cutover-scanner")
    parser.add_argument(
        "--target",
        action="append",
        required=True,
        help="Target repo in NAME=PATH format (repeatable).",
    )
    parser.add_argument("--out", default=None, help="Optional output JSON report path.")
    args = parser.parse_args(argv)

    targets: list[tuple[str, Path]] = []
    for raw in args.target:
        if "=" not in raw:
            print(f"invalid --target (expected NAME=PATH): {raw}", file=sys.stderr)
            return 2
        name, path_str = raw.split("=", 1)
        targets.append((name.strip(), Path(path_str.strip())))

    report = scan_repositories(targets)
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
