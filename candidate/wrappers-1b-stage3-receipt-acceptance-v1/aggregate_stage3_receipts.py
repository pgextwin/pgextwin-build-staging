#!/usr/bin/env python3
"""Mechanically aggregate and validate wrappers 1B stage3 probe receipts (18 FDWs x PG15-18).

Reuses the exact receipt-validation, placeholder-detection, manifest/directory loading,
and aggregation contract established for stage2 in PR #2136 (HEAD 25392178), extended
for stage3's 18 FDWs (adding s3_fdw, iceberg_fdw, duckdb_fdw, wasm_fdw) and PR #2133
HEAD 383141fb's duckdbNativeLicenses receipt section.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "config.json"

HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
DUMMY_HEX_RE = re.compile(r"^(0{40}|0{64}|f{40}|f{64}|1234567890.*)$", re.IGNORECASE)
PLACEHOLDER_TOKEN_RE = re.compile(
    r"(^|[\s_\-:\[\(<])(TBD|TODO|FIXME|PLACEHOLDER|PENDING|UNCONFIRMED|DUMMY|XXX|INSERT[_\s-]|CHANGE[_\s-]?ME)($|[\s_\-:\]\)>])",
    re.IGNORECASE,
)
ANGLE_OR_BRACKET_PLACEHOLDER_RE = re.compile(r"^(\[[^\]]+\]|<[^>]+>)$")


def detect_placeholders(obj: Any, path: str = "$") -> list[dict[str, str]]:
    """Recursively detect placeholder or dummy values in receipt/manifest JSON."""
    findings: list[dict[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            findings.extend(detect_placeholders(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            findings.extend(detect_placeholders(item, f"{path}[{i}]"))
    elif isinstance(obj, str):
        s = obj.strip()
        if not s:
            findings.append({"path": path, "value": obj, "reason": "empty_string"})
        elif DUMMY_HEX_RE.match(s):
            findings.append({"path": path, "value": obj, "reason": "dummy_hex_placeholder"})
        elif PLACEHOLDER_TOKEN_RE.search(s) or ANGLE_OR_BRACKET_PLACEHOLDER_RE.match(s):
            findings.append({"path": path, "value": obj, "reason": "placeholder_token"})
    return findings


def validate_duckdb_native_licenses(receipt: dict[str, Any], expected: dict[str, Any]) -> list[str]:
    """Validate stage3 duckdbNativeLicenses receipt block emitted by PR #2133 HEAD 383141fb."""
    errors: list[str] = []
    native = receipt.get("duckdbNativeLicenses")
    if not isinstance(native, dict):
        return ["duckdbNativeLicenses_missing"]
    for key in ("repository", "commit", "engineVersion", "crateVersion", "bundledArchiveSha256"):
        if native.get(key) != expected[key]:
            errors.append(f"duckdbNativeLicenses_{key}_mismatch:{native.get(key)}")
    if native.get("originalsCount") != expected["originalsCount"]:
        errors.append(
            f"duckdbNativeLicenses_originalsCount_mismatch:expected={expected['originalsCount']},actual={native.get('originalsCount')}"
        )
    originals = native.get("originals")
    if not isinstance(originals, list) or len(originals) != expected["originalsCount"]:
        errors.append("duckdbNativeLicenses_originals_length_mismatch")
    else:
        for i, row in enumerate(originals):
            if not isinstance(row, dict):
                errors.append(f"duckdbNativeLicenses_original_{i}_not_dict")
                continue
            if not isinstance(row.get("path"), str) or not row["path"]:
                errors.append(f"duckdbNativeLicenses_original_{i}_path_invalid")
            if not isinstance(row.get("bytes"), int) or row["bytes"] <= 0:
                errors.append(f"duckdbNativeLicenses_original_{i}_bytes_invalid")
            if not isinstance(row.get("sha256"), str) or not HEX64_RE.match(row["sha256"]):
                errors.append(f"duckdbNativeLicenses_original_{i}_sha256_invalid")
    return errors


def validate_slot_receipt(
    pg_major: int,
    receipt: dict[str, Any],
    cfg: dict[str, Any],
    *,
    run_id: int | None = None,
    head_sha: str | None = None,
    receipt_path: str | None = None,
) -> dict[str, Any]:
    """Validate a single PG slot receipt against #2133 stage3 probe schema."""
    errors: list[str] = []
    placeholders = detect_placeholders(receipt, f"pg{pg_major}.receipt")

    expected_fdws: list[str] = list(cfg["expectedFdws"])
    expected_head: str = cfg["candidatePr"]["expectedHeadSha"]
    superseded_head: str = cfg["candidatePr"]["supersededHeadSha"]

    if head_sha is not None:
        if not isinstance(head_sha, str) or not HEX40_RE.match(head_sha):
            errors.append(f"invalid_head_sha:{head_sha}")
            if isinstance(head_sha, str):
                placeholders.extend(detect_placeholders(head_sha, f"pg{pg_major}.headSha"))
        elif head_sha == superseded_head:
            errors.append(f"head_sha_is_superseded_old_head:{superseded_head[:8]}")
        elif head_sha != expected_head:
            errors.append(f"head_sha_mismatch:expected={expected_head},actual={head_sha}")

    # Core identity & boundary fields (reused from #2136)
    if receipt.get("candidateOnly") is not True:
        errors.append("candidateOnly_not_true")
    if receipt.get("extension") != cfg["extension"]:
        errors.append(f"extension_mismatch:{receipt.get('extension')}")
    if receipt.get("arch") != cfg["architecture"]:
        errors.append(f"arch_mismatch:{receipt.get('arch')}")
    if receipt.get("pgMajor") != pg_major:
        errors.append(f"pgMajor_mismatch:expected={pg_major},actual={receipt.get('pgMajor')}")
    if receipt.get("measurementStage") != cfg["measurementStage"]:
        errors.append(
            f"measurementStage_mismatch:expected={cfg['measurementStage']},actual={receipt.get('measurementStage')}"
        )
    if receipt.get("sourceCommit") != cfg["upstreamSourceCommit"]:
        errors.append(f"sourceCommit_mismatch:{receipt.get('sourceCommit')}")
    if receipt.get("formalInclusion") is not False:
        errors.append("formalInclusion_not_false")
    if receipt.get("signature") is not False:
        errors.append("signature_not_false")
    if receipt.get("formalFeatureScopeSelected") is not False:
        errors.append("formalFeatureScopeSelected_not_false")

    # Execution outcome
    if receipt.get("stage") != "complete":
        errors.append(f"stage_not_complete:{receipt.get('stage')}")
    if receipt.get("success") is not True:
        errors.append(f"success_not_true:{receipt.get('success')}")
    if receipt.get("failure"):
        errors.append(f"failure_present:{receipt.get('failure')}")

    pg_ver = receipt.get("pgVersion")
    if not isinstance(pg_ver, str) or not re.match(rf"^PostgreSQL {pg_major}\.", pg_ver):
        errors.append(f"pgVersion_mismatch:{pg_ver}")

    # FDWs & smoke verification
    actual_fdws = receipt.get("fdws")
    missing_fdws: list[str] = []
    extra_fdws: list[str] = []
    if not isinstance(actual_fdws, list):
        errors.append("fdws_not_list")
        missing_fdws = list(expected_fdws)
    else:
        missing_fdws = [f for f in expected_fdws if f not in actual_fdws]
        extra_fdws = [f for f in actual_fdws if f not in expected_fdws]
        if missing_fdws:
            errors.append(f"missing_fdws:{','.join(missing_fdws)}")
        if extra_fdws:
            errors.append(f"extra_fdws:{','.join(extra_fdws)}")
        if actual_fdws != expected_fdws and not missing_fdws and not extra_fdws:
            errors.append("fdws_order_or_duplicate_mismatch")

    if receipt.get("fdwCount") != len(expected_fdws):
        errors.append(f"fdwCount_mismatch:expected={len(expected_fdws)},actual={receipt.get('fdwCount')}")
    if receipt.get("representativeSqlPassed") is not True:
        errors.append("representativeSqlPassed_not_true")
    if receipt.get("fdwObjectsCreated") != len(expected_fdws):
        errors.append(
            f"fdwObjectsCreated_mismatch:expected={len(expected_fdws)},actual={receipt.get('fdwObjectsCreated')}"
        )

    # Lock & license checks
    lock = receipt.get("lock")
    if not isinstance(lock, dict):
        errors.append("lock_missing")
    else:
        if lock.get("packages") != cfg["expectedLockPackages"]:
            errors.append(f"lock_packages_mismatch:{lock.get('packages')}")
        if not isinstance(lock.get("sha256"), str) or not HEX64_RE.match(lock["sha256"]):
            errors.append("lock_sha256_invalid")

    binding = receipt.get("localLicenseBinding")
    if not isinstance(binding, dict):
        errors.append("localLicenseBinding_missing")
    else:
        if binding.get("rootGitBlob") != cfg["expectedRootLicenseBlob"]:
            errors.append(f"rootLicenseBlob_mismatch:{binding.get('rootGitBlob')}")
        if binding.get("metadataOnly") is not True:
            errors.append("localLicenseBinding_metadataOnly_not_true")

    notices = receipt.get("notices")
    if not isinstance(notices, dict):
        errors.append("notices_missing")
    else:
        if not isinstance(notices.get("licenseTexts"), int) or notices["licenseTexts"] < 1:
            errors.append("notices_licenseTexts_invalid")
        if not isinstance(notices.get("noticeSha256"), str) or not HEX64_RE.match(notices["noticeSha256"]):
            errors.append("notices_noticeSha256_invalid")
        if not isinstance(notices.get("licenseJsonSha256"), str) or not HEX64_RE.match(
            notices["licenseJsonSha256"]
        ):
            errors.append("notices_licenseJsonSha256_invalid")
        if notices.get("candidatePolicyOnly") is not True:
            errors.append("notices_candidatePolicyOnly_not_true")

    # stage3-specific bundled DuckDB native license originals verification (#2133 383141fb)
    if "expectedDuckdbNativeLicenses" in cfg:
        errors.extend(validate_duckdb_native_licenses(receipt, cfg["expectedDuckdbNativeLicenses"]))

    # Receipt-only ZIP boundary (includes 28 duckdb native license members in stage3)
    z = receipt.get("zip")
    if not isinstance(z, dict):
        errors.append("zip_missing")
    else:
        if z.get("uploaded") is not False:
            errors.append("zip_uploaded_not_false")
        if not isinstance(z.get("bytes"), int) or z["bytes"] <= 0:
            errors.append("zip_bytes_invalid")
        if not isinstance(z.get("sha256"), str) or not HEX64_RE.match(z["sha256"]):
            errors.append("zip_sha256_invalid")
        min_members = 5 + cfg.get("expectedDuckdbNativeLicenses", {}).get("originalsCount", 0)
        if not isinstance(z.get("members"), int) or z["members"] < min_members:
            errors.append(f"zip_members_invalid:min={min_members},actual={z.get('members')}")

    passed = (len(errors) == 0) and (len(placeholders) == 0)
    per_fdw_status: dict[str, str] = {}
    for fdw in expected_fdws:
        if passed:
            per_fdw_status[fdw] = "PASS"
        elif fdw in missing_fdws:
            per_fdw_status[fdw] = "MISSING_FDW"
        else:
            per_fdw_status[fdw] = "FAIL"

    native = receipt.get("duckdbNativeLicenses")
    return {
        "pgMajor": pg_major,
        "status": "PASS" if passed else "FAIL",
        "present": True,
        "runId": run_id,
        "headSha": head_sha,
        "receiptPath": receipt_path,
        "stage": receipt.get("stage"),
        "pgVersion": pg_ver,
        "fdwCount": receipt.get("fdwCount"),
        "fdwObjectsCreated": receipt.get("fdwObjectsCreated"),
        "duckdbNativeOriginalsCount": native.get("originalsCount") if isinstance(native, dict) else None,
        "noticeSha256": notices.get("noticeSha256") if isinstance(notices, dict) else None,
        "zipSha256": z.get("sha256") if isinstance(z, dict) else None,
        "missingFdws": missing_fdws,
        "extraFdws": extra_fdws,
        "placeholderDetected": len(placeholders) > 0,
        "placeholders": placeholders,
        "errors": errors,
        "perFdwStatus": per_fdw_status,
    }


def load_inputs_from_manifest(manifest_path: Path) -> dict[int, dict[str, Any]]:
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    base_dir = manifest_path.parent
    slots: dict[int, dict[str, Any]] = {}
    entries = raw.get("slots") if isinstance(raw, dict) else None
    if not isinstance(entries, dict):
        raise ValueError("Manifest JSON must contain a top-level 'slots' object keyed by PG major ('15'..'18')")
    for pg_key, meta in entries.items():
        pg = int(pg_key)
        if not isinstance(meta, dict):
            raise ValueError(f"Manifest slot '{pg_key}' must be an object")
        rpath_raw = meta.get("receiptPath")
        receipt = None
        resolved_path = None
        if rpath_raw:
            p = Path(rpath_raw)
            if not p.is_absolute():
                p = (base_dir / p).resolve()
            resolved_path = str(p)
            if p.exists():
                receipt = json.loads(p.read_text(encoding="utf-8"))
        slots[pg] = {
            "runId": meta.get("runId"),
            "headSha": meta.get("headSha"),
            "receiptPath": resolved_path,
            "receipt": receipt,
        }
    return slots


def load_inputs_from_dir(receipt_dir: Path, head_sha: str | None) -> dict[int, dict[str, Any]]:
    slots: dict[int, dict[str, Any]] = {}
    for path in sorted(receipt_dir.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        if data.get("extension") != "wrappers" or data.get("measurementStage") != "stage3":
            continue
        pg = data.get("pgMajor")
        if isinstance(pg, int):
            if pg in slots:
                raise ValueError(f"Duplicate stage3 receipt found for PG{pg}: {path}")
            slots[pg] = {
                "runId": None,
                "headSha": head_sha,
                "receiptPath": str(path),
                "receipt": data,
            }
    return slots


def aggregate_stage3(slots_input: dict[int, dict[str, Any]], cfg: dict[str, Any]) -> dict[str, Any]:
    pg_majors: list[int] = list(cfg["pgMajors"])
    expected_fdws: list[str] = list(cfg["expectedFdws"])
    stage3_added: set[str] = set(cfg["stage3AddedFdws"])

    slot_results: dict[str, dict[str, Any]] = {}
    all_placeholders: list[dict[str, str]] = []
    missing_pg_slots: list[int] = []
    failed_pg_slots: list[int] = []
    passed_pg_slots: list[int] = []

    for pg in pg_majors:
        entry = slots_input.get(pg)
        if not entry or entry.get("receipt") is None:
            missing_pg_slots.append(pg)
            slot_results[str(pg)] = {
                "pgMajor": pg,
                "status": "MISSING",
                "present": False,
                "runId": entry.get("runId") if entry else None,
                "headSha": entry.get("headSha") if entry else None,
                "receiptPath": entry.get("receiptPath") if entry else None,
                "stage": None,
                "pgVersion": None,
                "fdwCount": None,
                "fdwObjectsCreated": None,
                "duckdbNativeOriginalsCount": None,
                "noticeSha256": None,
                "zipSha256": None,
                "missingFdws": list(expected_fdws),
                "extraFdws": [],
                "placeholderDetected": False,
                "placeholders": [],
                "errors": ["receipt_missing"],
                "perFdwStatus": {fdw: "MISSING" for fdw in expected_fdws},
            }
        else:
            res = validate_slot_receipt(
                pg,
                entry["receipt"],
                cfg,
                run_id=entry.get("runId"),
                head_sha=entry.get("headSha"),
                receipt_path=entry.get("receiptPath"),
            )
            slot_results[str(pg)] = res
            all_placeholders.extend(res["placeholders"])
            if res["status"] == "PASS":
                passed_pg_slots.append(pg)
            else:
                failed_pg_slots.append(pg)

    matrix: list[dict[str, Any]] = []
    passed_pairs = 0
    total_pairs = len(expected_fdws) * len(pg_majors)
    stage3_added_passed_pairs = 0
    stage3_added_total_pairs = len(stage3_added) * len(pg_majors)

    for fdw in expected_fdws:
        pg_statuses = {str(pg): slot_results[str(pg)]["perFdwStatus"][fdw] for pg in pg_majors}
        fdw_pass_count = sum(1 for st in pg_statuses.values() if st == "PASS")
        passed_pairs += fdw_pass_count
        if fdw in stage3_added:
            stage3_added_passed_pairs += fdw_pass_count
        matrix.append(
            {
                "fdw": fdw,
                "tierGroup": "stage3_added" if fdw in stage3_added else "stage1_2_baseline",
                "pgStatuses": pg_statuses,
                "passedSlots": fdw_pass_count,
                "totalSlots": len(pg_majors),
                "allPassed": fdw_pass_count == len(pg_majors),
            }
        )

    missing_pairs = total_pairs - passed_pairs
    placeholder_detected = len(all_placeholders) > 0
    overall_pass = (
        len(missing_pg_slots) == 0
        and len(failed_pg_slots) == 0
        and not placeholder_detected
        and missing_pairs == 0
    )

    return {
        "schema": "pgextwin.wrappers-1b-stage3-receipt-acceptance-report/v1",
        "candidateOnly": True,
        "formalInclusion": False,
        "publication": False,
        "signature": False,
        "addsNewDenominatorsOrGates": False,
        "reusesStage2AcceptancePr": cfg["reusesStage2AcceptancePr"],
        "expectedCandidatePr": cfg["candidatePr"]["number"],
        "expectedHeadSha": cfg["candidatePr"]["expectedHeadSha"],
        "measurementStage": cfg["measurementStage"],
        "summary": {
            "overallPass": overall_pass,
            "verdict": "ACCEPTED_STAGE3_CANDIDATE" if overall_pass else "INCOMPLETE_OR_FAILED",
            "passedPgSlots": passed_pg_slots,
            "failedPgSlots": failed_pg_slots,
            "missingPgSlots": missing_pg_slots,
            "passedPgSlotsCount": len(passed_pg_slots),
            "failedPgSlotsCount": len(failed_pg_slots),
            "missingPgSlotsCount": len(missing_pg_slots),
            "totalPgSlots": len(pg_majors),
            "passedFdwSlotPairs": passed_pairs,
            "missingOrFailedFdwSlotPairs": missing_pairs,
            "totalFdwSlotPairs": total_pairs,
            "stage3AddedPassedPairs": stage3_added_passed_pairs,
            "stage3AddedTotalPairs": stage3_added_total_pairs,
            "placeholderDetected": placeholder_detected,
            "placeholderCount": len(all_placeholders),
        },
        "placeholders": all_placeholders,
        "slots": slot_results,
        "fdwMatrix": matrix,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# wrappers 1B stage3 receipt 集約・検収結果",
        "",
        f"- 判定: **{s['verdict']}** (`overallPass={str(s['overallPass']).lower()}`)",
        f"- 対象候補: `#2133` 期待HEAD `{report['expectedHeadSha']}`（共通基盤再利用元: `#2136` HEAD `{report['reusesStage2AcceptancePr']['headSha']}`）",
        f"- PG枠合否: PASS `{s['passedPgSlotsCount']}/{s['totalPgSlots']}` / FAIL `{s['failedPgSlotsCount']}` / 未受領 `{s['missingPgSlotsCount']}`",
        f"- 全18 FDW × PG15-18: PASS `{s['passedFdwSlotPairs']}/{s['totalFdwSlotPairs']}` / 不足・未PASS `{s['missingOrFailedFdwSlotPairs']}`（stage3追加4件: `{s['stage3AddedPassedPairs']}/{s['stage3AddedTotalPairs']}`）",
        f"- 仮値有無: **{'あり' if s['placeholderDetected'] else 'なし'}**（検出件数 `{s['placeholderCount']}`）",
        "",
        "## PG枠別サマリ",
        "",
        "| PG枠 | 判定 | Run ID | headSha | stage | fdwObjectsCreated | duckdb原本数 | 仮値 | エラー / 不足理由 |",
        "| :-: | :-: | :--- | :--- | :--- | :-: | :-: | :-: | :--- |",
    ]
    for pg_key in ("15", "16", "17", "18"):
        slot = report["slots"][pg_key]
        run_str = str(slot["runId"]) if slot["runId"] is not None else "-"
        head_str = f"`{slot['headSha'][:8]}`" if isinstance(slot["headSha"], str) and len(slot["headSha"]) >= 8 else "-"
        stage_str = str(slot["stage"]) if slot["stage"] is not None else "-"
        obj_str = str(slot["fdwObjectsCreated"]) if slot["fdwObjectsCreated"] is not None else "-"
        duck_str = (
            str(slot["duckdbNativeOriginalsCount"])
            if slot["duckdbNativeOriginalsCount"] is not None
            else "-"
        )
        ph_str = "あり" if slot["placeholderDetected"] else "なし"
        err_str = ", ".join(slot["errors"]) if slot["errors"] else "-"
        lines.append(
            f"| PG{pg_key} | **{slot['status']}** | {run_str} | {head_str} | {stage_str} | {obj_str} | {duck_str} | {ph_str} | {err_str} |"
        )

    lines.extend(
        [
            "",
            "## 対象18 FDW × PG15-18 マトリクス",
            "",
            "| FDW | 区分 | PG15 | PG16 | PG17 | PG18 |",
            "| :--- | :--- | :-: | :-: | :-: | :-: |",
        ]
    )
    for row in report["fdwMatrix"]:
        st = row["pgStatuses"]
        grp = "stage3追加" if row["tierGroup"] == "stage3_added" else "stage1-2土台"
        lines.append(f"| `{row['fdw']}` | {grp} | {st['15']} | {st['16']} | {st['17']} | {st['18']} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Aggregate and validate wrappers 1B stage3 receipts.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--manifest", type=Path, help="Path to stage3 runs manifest JSON")
    src.add_argument("--receipt-dir", type=Path, help="Directory containing downloaded stage3 receipt JSON files")
    parser.add_argument("--head-sha", type=str, default=None, help="Optional 40-hex headSha when using --receipt-dir")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="Path to config.json")
    parser.add_argument("--out-json", type=Path, default=None, help="Write JSON report to this path")
    parser.add_argument("--out-md", type=Path, default=None, help="Write Markdown report to this path")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 unless all 4 PG slots PASS with 0 placeholders")
    args = parser.parse_args(argv)

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    if args.manifest is not None:
        slots_input = load_inputs_from_manifest(args.manifest)
    else:
        slots_input = load_inputs_from_dir(args.receipt_dir, args.head_sha)

    report = aggregate_stage3(slots_input, cfg)
    json_text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.out_json is not None:
        args.out_json.write_text(json_text, encoding="utf-8")
    else:
        sys.stdout.write(json_text)

    if args.out_md is not None:
        args.out_md.write_text(render_markdown(report), encoding="utf-8")

    if args.strict and not report["summary"]["overallPass"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
