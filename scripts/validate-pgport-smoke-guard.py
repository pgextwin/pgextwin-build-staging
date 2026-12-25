#!/usr/bin/env python3
"""Read-only PGPORT dynamic exclusion range (49152-65535) smoke & metadata validator.

Scans actual repository files (metadata/postgresql.json, extensions/*/tests/*.ps1,
and scripts/*.ps1) without mutating any input file, without running netsh/postgres,
and without fabricating unobserved private files.

Detects:
  1. metadata/postgresql.json testPort values inside the default Windows dynamic TCP
     range 49152-65535 (e.g. legacy 55432) or outside valid unprivileged port bounds.
  2. Smoke scripts containing exact 55432 guards (e.g. `$PgPort -ne 55432`) that would
     break if testPort is moved to a non-dynamic candidate such as 15432.
  3. Smoke scripts containing local dynamic-range fallback reassignments
     (e.g. `if ($PgPort -ge 49152 -and $PgPort -le 65535) { $PgPort = 15432 }`).
  4. Direct hardcoded dynamic-range port assignments/flags in smoke scripts
     (ignoring non-port numeric literals like SQL generate_series or statement_timeout).
  5. PGPORT / TestPort lexical candidates (scripts/*.ps1) with/without both range markers.

All script matches are heuristic findings, not proof of PowerShell control flow,
an effective caller guard, or actual host/runtime readiness. Repository guard
readiness stays HOLD until the existing independent implementation review.

Provides `--self-test` to verify rejection of in-range ports (49152, 55432, 65535),
acceptance of out-of-range static candidates (1024, 15432, 49151), and detection of
exact-55432 guards, local fallbacks, and hardcoded dynamic ports.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DYNAMIC_RANGE_START = 49152
DYNAMIC_RANGE_END = 65535
MIN_UNPRIVILEGED_PORT = 1024
MAX_TCP_PORT = 65535
CENTRAL_ACTIVE_MAJORS = {15, 16, 17, 18, 19}

RE_EXACT_55432_GUARD = re.compile(
    r"(\$PgPort|\$env:PGPORT|\$TestPort)\s*-(?:ne|eq)\s*55432\b|\bPGPORT\s*(?:!=|==)\s*55432\b",
    re.IGNORECASE,
)
RE_LOCAL_FALLBACK_COND = re.compile(
    r"(?:\$PgPort\s*-ge\s*49152\s*-and\s*\$PgPort\s*-le\s*65535|"
    r"\$PgPort\s*-le\s*65535\s*-and\s*\$PgPort\s*-ge\s*49152)",
    re.IGNORECASE,
)
RE_LOCAL_FALLBACK_ASSIGN = re.compile(
    r"\$PgPort\s*=\s*(\d+)",
    re.IGNORECASE,
)
RE_HARDCODED_PORT_ASSIGN = re.compile(
    r"(?:\$PgPort\s*=\s*|\$TestPort\s*=\s*|-PgPort\s+|\bPGPORT\s*=\s*|-p\s+)(\d{4,5})\b",
    re.IGNORECASE,
)
RE_PGPORT_REF = re.compile(r"\$PgPort\b|\$env:PGPORT\b|\bPGPORT\b", re.IGNORECASE)
RE_INSTALL_TESTPORT_PARAM = re.compile(r"\$TestPort\b", re.IGNORECASE)
# These are only lexical boundary markers; never a proof of control flow,
# an executable rejection guard, or the caller consuming that port.
RE_DYNAMIC_RANGE_GUARD = re.compile(r"\b49152\b.*\b65535\b|\b65535\b.*\b49152\b", re.DOTALL)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def desc_bytes(data: bytes) -> dict[str, Any]:
    return {"bytes": len(data), "sha256": sha256_bytes(data)}


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def evaluate_port(port: Any) -> dict[str, Any]:
    """Classify a candidate PGPORT value against Windows default dynamic range 49152-65535."""
    if type(port) is not int or port < MIN_UNPRIVILEGED_PORT or port > MAX_TCP_PORT:
        return {
            "port": port,
            "passed": False,
            "verdict": "INVALID_PORT_RANGE",
            "reason": f"Port must be an integer in [{MIN_UNPRIVILEGED_PORT}, {MAX_TCP_PORT}] (non-bool).",
        }
    if DYNAMIC_RANGE_START <= port <= DYNAMIC_RANGE_END:
        return {
            "port": port,
            "passed": False,
            "verdict": "REJECT_DYNAMIC_EXCLUSION_RANGE",
            "reason": f"Port {port} falls inside Windows default dynamic TCP range {DYNAMIC_RANGE_START}-{DYNAMIC_RANGE_END}.",
        }
    return {
        "port": port,
        "passed": True,
        "verdict": "PASS_STATIC_CANDIDATE",
        "reason": f"Port {port} is outside {DYNAMIC_RANGE_START}-{DYNAMIC_RANGE_END} (static candidate only; live Windows host observation still required).",
    }


def strip_ps_comment(line: str) -> str:
    """Skip whole-line comments; remaining text is only a heuristic, not an AST."""
    stripped = line.lstrip()
    if stripped.startswith("#"):
        return ""
    return line


def scan_smoke_file(path: Path, repo_root: Path, text: str) -> dict[str, Any]:
    rel = str(path.relative_to(repo_root)).replace("\\", "/")
    lines = text.splitlines()
    lexical_text = "\n".join(strip_ps_comment(line) for line in lines)
    has_pgport_ref = bool(RE_PGPORT_REF.search(lexical_text))

    exact_55432_guards: list[dict[str, Any]] = []
    local_fallbacks: list[dict[str, Any]] = []
    hardcoded_dynamic_ports: list[dict[str, Any]] = []

    in_fallback_block = False
    for idx, raw_line in enumerate(lines, 1):
        code = strip_ps_comment(raw_line)
        if not code:
            continue

        if RE_EXACT_55432_GUARD.search(code):
            exact_55432_guards.append({"line": idx, "code": raw_line.strip()})

        if RE_LOCAL_FALLBACK_COND.search(code):
            in_fallback_block = True
            target_port = None
            m_inline = RE_LOCAL_FALLBACK_ASSIGN.search(code)
            if m_inline:
                target_port = int(m_inline.group(1))
                in_fallback_block = False
            local_fallbacks.append(
                {
                    "line": idx,
                    "code": raw_line.strip(),
                    "fallbackTargetPort": target_port,
                }
            )
            continue

        if in_fallback_block:
            m_assign = RE_LOCAL_FALLBACK_ASSIGN.search(code)
            if m_assign and local_fallbacks and local_fallbacks[-1]["fallbackTargetPort"] is None:
                local_fallbacks[-1]["fallbackTargetPort"] = int(m_assign.group(1))
                local_fallbacks[-1]["assignLine"] = idx
                local_fallbacks[-1]["assignCode"] = raw_line.strip()
            if "}" in code:
                in_fallback_block = False

        for m in RE_HARDCODED_PORT_ASSIGN.finditer(code):
            val = int(m.group(1))
            if DYNAMIC_RANGE_START <= val <= DYNAMIC_RANGE_END:
                hardcoded_dynamic_ports.append(
                    {"line": idx, "port": val, "code": raw_line.strip()}
                )

    issues: list[str] = []
    if not has_pgport_ref:
        issues.append("NO_PGPORT_REFERENCE")
    if exact_55432_guards:
        issues.append(f"EXACT_55432_GUARD_UNSYNCED ({len(exact_55432_guards)})")
    if local_fallbacks:
        issues.append(f"LOCAL_DYNAMIC_FALLBACK_PRESENT ({len(local_fallbacks)})")
    if hardcoded_dynamic_ports:
        issues.append(f"HARDCODED_DYNAMIC_RANGE_PORT ({len(hardcoded_dynamic_ports)})")

    return {
        "path": rel,
        "hasPgPortReference": has_pgport_ref,
        "exact55432Guards": exact_55432_guards,
        "localFallbacks": local_fallbacks,
        "hardcodedDynamicPorts": hardcoded_dynamic_ports,
        "passed": len(issues) == 0,
        "classification": "LEXICAL_FINDINGS_ONLY",
        "actualGuardProved": False,
        "issues": issues,
    }


def scan_entry_scripts(repo_root: Path, watched: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    scripts_dir = repo_root / "scripts"
    if not scripts_dir.exists():
        return results

    for sp in sorted(scripts_dir.glob("*.ps1")):
        raw = sp.read_bytes()
        watched[str(sp)] = desc_bytes(raw)
        text = raw.decode("utf-8-sig", errors="replace")
        rel = str(sp.relative_to(repo_root)).replace("\\", "/")

        anchors: list[dict[str, Any]] = []
        for idx, raw_line in enumerate(text.splitlines(), 1):
            code = strip_ps_comment(raw_line)
            if not code:
                continue
            if (RE_PGPORT_REF.search(code) or RE_INSTALL_TESTPORT_PARAM.search(code)
                    or re.search(r"\btestport\b|\b55432\b", code, re.IGNORECASE)):
                anchors.append({"line": idx, "code": raw_line.strip()})

        lexical_text = "\n".join(strip_ps_comment(line) for line in text.splitlines())
        is_testport_entry = bool(RE_INSTALL_TESTPORT_PARAM.search(lexical_text))
        if not anchors and not is_testport_entry:
            continue

        boundary_text = bool(RE_DYNAMIC_RANGE_GUARD.search(lexical_text))
        guard_status = "NOT_APPLICABLE_CALLER"
        passed = True
        if is_testport_entry:
            guard_status = ("RANGE_BOUNDARY_TEXT_ONLY_NOT_VERIFIED" if boundary_text
                            else "NO_RANGE_BOUNDARY_TEXT_OBSERVED")
            passed = False

        results.append(
            {
                "path": rel,
                "role": "testport_entry_script" if is_testport_entry else "pgport_caller_script",
                "roleEvidence": "LEXICAL_REFERENCE_ONLY",
                "hasDynamicRangeGuard": False,
                "rangeBoundaryTextObserved": boundary_text,
                "guardStatus": guard_status,
                "passed": passed,
                "anchors": anchors,
            }
        )
    return results


def validate_repository(
    repo_root: Path,
    candidate_ports: list[int] | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    watched: dict[str, dict[str, Any]] = {}

    # 1. Validate metadata/postgresql.json
    meta_path = repo_root / "metadata" / "postgresql.json"
    require(meta_path.exists(), f"metadata/postgresql.json not found under {repo_root}")
    meta_raw = meta_path.read_bytes()
    watched[str(meta_path)] = desc_bytes(meta_raw)
    meta_json = json.loads(meta_raw.decode("utf-8-sig"))

    require(type(meta_json) is dict and type(meta_json.get("postgresql")) is list,
            "metadata postgresql must be a list")
    central_majors_seen: list[int] = []
    malformed_majors = 0
    meta_rows: list[dict[str, Any]] = []
    meta_fail_total = 0
    meta_fail_central = 0
    meta_pass_total = 0
    for entry in meta_json.get("postgresql", []):
        require(type(entry) is dict, "metadata postgresql rows must be objects")
        major = entry.get("major")
        port = entry.get("testPort")
        ev = evaluate_port(port)
        if type(major) is not int:
            scope = "invalid_major"
            malformed_majors += 1
        elif major in CENTRAL_ACTIVE_MAJORS:
            scope = "central_active"
            central_majors_seen.append(major)
        else:
            scope = "archived_non_central"
        if ev["passed"]:
            meta_pass_total += 1
        else:
            meta_fail_total += 1
            if scope == "central_active":
                meta_fail_central += 1
        meta_rows.append(
            {
                "major": major,
                "minor": entry.get("minor"),
                "scope": scope,
                "testPort": port,
                **ev,
            }
        )

    central_coverage_complete = (
        type(meta_json.get("schemaVersion")) is int and meta_json["schemaVersion"] == 1
        and malformed_majors == 0
        and len(central_majors_seen) == len(CENTRAL_ACTIVE_MAJORS)
        and set(central_majors_seen) == CENTRAL_ACTIVE_MAJORS
    )

    # 2. Scan all extensions/*/tests/*.ps1
    smoke_results: list[dict[str, Any]] = []
    smoke_files = sorted(repo_root.glob("extensions/*/tests/*.ps1"))
    for sf in smoke_files:
        raw = sf.read_bytes()
        watched[str(sf)] = desc_bytes(raw)
        txt = raw.decode("utf-8-sig", errors="replace")
        smoke_results.append(scan_smoke_file(sf, repo_root, txt))

    smoke_exact_55432 = [r for r in smoke_results if r["exact55432Guards"]]
    smoke_local_fallbacks = [r for r in smoke_results if r["localFallbacks"]]
    smoke_hardcoded_dyn = [r for r in smoke_results if r["hardcodedDynamicPorts"]]
    smoke_no_pgport = [r for r in smoke_results if not r["hasPgPortReference"]]
    smoke_passed = [r for r in smoke_results if r["passed"]]

    # 3. Scan scripts/*.ps1 PGPORT/TestPort anchors
    script_results = scan_entry_scripts(repo_root, watched)
    entry_missing_guard = [r for r in script_results if r["guardStatus"] == "NO_RANGE_BOUNDARY_TEXT_OBSERVED"]
    entry_text_unproved = [r for r in script_results if r["guardStatus"] == "RANGE_BOUNDARY_TEXT_ONLY_NOT_VERIFIED"]

    # 4. Evaluate explicit candidate ports (default: 55432 and 15432)
    ports_to_check = candidate_ports if candidate_ports is not None else [55432, 15432]
    candidate_checks = [evaluate_port(p) for p in ports_to_check]

    # 5. Verify zero input file mutation
    for fpath, expected in watched.items():
        require(desc_bytes(Path(fpath).read_bytes()) == expected, f"input file mutated: {fpath}")

    # Existing static diagnostics can report lexical findings, but neither
    # marker hits nor the absence of a finding proves the effective guard.
    no_matched_lexical_findings = (
        central_coverage_complete
        and bool(smoke_files)
        and bool(entry_missing_guard or entry_text_unproved)
        and meta_fail_central == 0
        and len(smoke_exact_55432) == 0
        and len(smoke_local_fallbacks) == 0
        and len(smoke_hardcoded_dyn) == 0
        and len(smoke_no_pgport) == 0
        and len(entry_missing_guard) == 0
    )

    missing_inputs = [
        {
            "code": "WINDOWS_HOST_DYNAMIC_AND_EXCLUDED_PORT_RANGE_UNOBSERVED",
            "detail": "Live Windows IPv4 TCP dynamicport / excludedportrange (netsh) and active local listeners have not been observed on the target trusted host. Static pass on 15432 does not prove host-side availability.",
        },
        {
            "code": "METADATA_TESTPORT_PRODUCTION_UPDATE_PENDING",
            "detail": f"{meta_fail_total}/{len(meta_rows)} observed rows fail the static port range screen (central PG15-19 failures {meta_fail_central}; archived rows separate). Production update is deferred per post-publication order.",
        },
        {
            "code": "INSTALL_SCRIPT_DYNAMIC_RANGE_GUARD_PENDING",
            "detail": f"{len(entry_missing_guard)} lexical TestPort candidates without both boundary markers; {len(entry_text_unproved)} with boundary text only. Neither marker absence nor marker presence proves the actual rejection guard.",
        },
        {
            "code": "SMOKE_LOCAL_FALLBACK_REMOVAL_PENDING",
            "detail": f"{len(smoke_local_fallbacks)} smoke files have lexical local fallback matches; review actual caller-supplied port use in the existing private route.",
        },
        {
            "code": "PRIVATE_CANDIDATE_ONLY_SMOKE_FILES_UNOBSERVED_IN_PUBLIC_STAGING",
            "detail": f"The selected tree contains {len(smoke_files)} extensions/*/tests/*.ps1 files. The historical public staging baseline had 53 and #609 recorded 64 private-candidate files; the selected tree/path roster must be independently identified before claiming coverage. No private-only files are invented.",
        },
    ]

    summary = {
        "schema": "pgextwin.pgport-smoke-guard-validator-summary/v1",
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "policy": {
            "defaultDynamicExclusionRange": [DYNAMIC_RANGE_START, DYNAMIC_RANGE_END],
            "minUnprivilegedPort": MIN_UNPRIVILEGED_PORT,
            "maxTcpPort": MAX_TCP_PORT,
            "windowsHostObserved": False,
            "liveNetshExecuted": False,
            "productionCodeMutated": False,
            "lexicalScanOnly": True,
        },
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "validatorExecutionStatus": "PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED",
            "repositoryGuardReadiness": "HOLD_NOT_YET_APPLIED",
            "staticFindingClassification": ("NO_MATCHED_LEXICAL_FINDINGS_NOT_PROOF" if no_matched_lexical_findings
                                            else "LEXICAL_FINDINGS_OR_INCOMPLETE_COVERAGE"),
            "actualGuardProved": False,
        },
        "counts": {
            "metadataRowsTotal": len(meta_rows),
            "metadataRowsPassed": meta_pass_total,
            "metadataRowsFailedDynamicRange": meta_fail_total,
            "metadataCentralActiveRowsFailed": meta_fail_central,
            "metadataCentralMajorCoverageComplete": central_coverage_complete,
            "metadataCentralMajorRowsObserved": len(central_majors_seen),
            "metadataMalformedMajorRows": malformed_majors,
            "smokeFilesScanned": len(smoke_files),
            "smokeFilesWithPgPortReference": len(smoke_files) - len(smoke_no_pgport),
            "smokeFilesWithoutPgPortReference": len(smoke_no_pgport),
            "smokeFilesCleanPassed": len(smoke_passed),
            "smokeFilesNoMatchedLexicalFindings": len(smoke_passed),
            "smokeFilesWithExact55432Guard": len(smoke_exact_55432),
            "smokeFilesWithLocalFallback": len(smoke_local_fallbacks),
            "smokeFilesWithHardcodedDynamicPort": len(smoke_hardcoded_dyn),
            "entryScriptsScannedWithPgPort": len(script_results),
            "entryScriptsMissingDynamicGuard": len(entry_missing_guard),
            "entryScriptsBoundaryTextUnverified": len(entry_text_unproved),
            "inputFilesAuditedUnchanged": len(watched),
        },
        "candidatePortChecks": candidate_checks,
        "detectedFindings": {
            "metadataDynamicRangeViolations": [
                {"major": r["major"], "scope": r["scope"], "testPort": r["testPort"], "verdict": r["verdict"]}
                for r in meta_rows
                if not r["passed"]
            ],
            "smokeExact55432Guards": [
                {"path": r["path"], "hits": r["exact55432Guards"]} for r in smoke_exact_55432
            ],
            "smokeLocalFallbacks": [
                {"path": r["path"], "hits": r["localFallbacks"]} for r in smoke_local_fallbacks
            ],
            "smokeHardcodedDynamicPorts": [
                {"path": r["path"], "hits": r["hardcodedDynamicPorts"]} for r in smoke_hardcoded_dyn
            ],
            "entryScriptsMissingDynamicGuard": [
                {"path": r["path"], "guardStatus": r["guardStatus"], "anchors": r["anchors"]}
                for r in entry_missing_guard
            ],
            "entryScriptsBoundaryTextUnverified": [
                {"path": r["path"], "guardStatus": r["guardStatus"], "anchors": r["anchors"]}
                for r in entry_text_unproved
            ],
        },
        "missingInputs": missing_inputs,
    }

    details = {
        "schema": "pgextwin.pgport-smoke-guard-validator-details/v1",
        "generatedAtUtc": summary["generatedAtUtc"],
        "metadataFile": {
            "path": "metadata/postgresql.json",
            "descriptor": watched[str(meta_path)],
            "rows": meta_rows,
        },
        "entryScripts": script_results,
        "smokeFiles": smoke_results,
    }
    return summary, details


def run_self_test() -> dict[str, Any]:
    # 1. Port boundary & range checks
    for p in (49152, 55432, 65535):
        r = evaluate_port(p)
        require(not r["passed"] and r["verdict"] == "REJECT_DYNAMIC_EXCLUSION_RANGE", f"must reject {p}")
    for p in (1024, 15432, 49151):
        r = evaluate_port(p)
        require(r["passed"] and r["verdict"] == "PASS_STATIC_CANDIDATE", f"must pass {p}")
    for p in (0, 1023, 65536, True, "55432"):
        r = evaluate_port(p)
        require(not r["passed"] and r["verdict"] == "INVALID_PORT_RANGE", f"must invalidate {p!r}")

    # 2. End-to-end synthetic repository scan (failing case + clean case)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "metadata").mkdir()
        (root / "scripts").mkdir()
        for ext in ("clean_ext", "exact_guard_ext", "fallback_ext", "hardcoded_ext"):
            (root / "extensions" / ext / "tests").mkdir(parents=True)

        (root / "metadata" / "postgresql.json").write_text(
            json.dumps(
                {
                    "schemaVersion": 1,
                    "postgresql": [
                        {"major": 15, "minor": "15.20", "testPort": 55432},
                        {"major": 18, "minor": "18.7", "testPort": 15432},
                    ],
                }
            ),
            encoding="utf-8",
        )
        (root / "scripts" / "install-postgresql.ps1").write_text(
            "param([int]$TestPort)\n\"PGPORT=$TestPort\" >> $env:GITHUB_ENV\n",
            encoding="utf-8",
        )
        (root / "extensions" / "clean_ext" / "tests" / "smoke-test.ps1").write_text(
            "param([int]$PgPort)\nWrite-Host \"SET statement_timeout = 60000; port=$PgPort\"\n",
            encoding="utf-8",
        )
        (root / "extensions" / "exact_guard_ext" / "tests" / "smoke-test.ps1").write_text(
            "param([int]$PgPort)\nif ($PgPort -ne 55432) { throw 'expected 55432' }\n",
            encoding="utf-8",
        )
        (root / "extensions" / "fallback_ext" / "tests" / "smoke-test.ps1").write_text(
            "param([int]$PgPort)\nif ($PgPort -ge 49152 -and $PgPort -le 65535) { $PgPort = 15432 }\n",
            encoding="utf-8",
        )
        (root / "extensions" / "hardcoded_ext" / "tests" / "smoke-test.ps1").write_text(
            "param([int]$PgPort)\n$PgPort = 55432\n",
            encoding="utf-8",
        )

        s, _ = validate_repository(root)
        c = s["counts"]
        require(c["metadataRowsPassed"] == 1 and c["metadataRowsFailedDynamicRange"] == 1, "metadata split")
        require(c["smokeFilesCleanPassed"] == 1, "clean smoke pass (ignores SQL 60000)")
        require(c["smokeFilesWithExact55432Guard"] == 1, "exact 55432 guard detected")
        require(c["smokeFilesWithLocalFallback"] == 1, "local fallback detected")
        require(c["smokeFilesWithHardcodedDynamicPort"] == 1, "hardcoded dynamic port detected")
        require(c["entryScriptsMissingDynamicGuard"] == 1, "missing entry guard detected")
        require(s["governance"]["repositoryGuardReadiness"] == "HOLD_NOT_YET_APPLIED", "hold readiness")

    return {
        "selfTest": "PASS",
        "cases": [
            "reject_dynamic_range_49152_55432_65535",
            "pass_static_candidates_1024_15432_49151",
            "reject_invalid_ports_0_1023_65536_bool_str",
            "detect_metadata_55432_vs_15432",
            "detect_exact_55432_guard_unsynced",
            "detect_local_dynamic_fallback",
            "detect_hardcoded_dynamic_port_without_sql_false_positive",
            "detect_missing_entry_script_guard",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests and exit")
    parser.add_argument("--repo-root", type=Path, help="Path to repository root to scan")
    parser.add_argument(
        "--check-port",
        type=int,
        action="append",
        help="Additional candidate port(s) to evaluate (default: 55432 and 15432)",
    )
    parser.add_argument("--out-summary", type=Path, help="Write summary JSON to path")
    parser.add_argument("--out-details", type=Path, help="Write full scan details JSON to path")
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2))
        return 0

    if args.repo_root is None:
        parser.error("--repo-root is required unless --self-test is set")

    summary, details = validate_repository(
        repo_root=args.repo_root.resolve(),
        candidate_ports=args.check_port,
    )

    if args.out_summary:
        args.out_summary.parent.mkdir(parents=True, exist_ok=True)
        args.out_summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.out_details:
        args.out_details.parent.mkdir(parents=True, exist_ok=True)
        args.out_details.write_text(json.dumps(details, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
