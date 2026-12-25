#!/usr/bin/env python3
"""
Read-only resolver & validator for the 16-item shortfall (29 - 13 = 16) of the
pgextwin non-included 29-item page, using ONLY existing public pgextwin/catalog
and pgextwin/pgextwin-build-staging records (zero new external lookups).

Hardened (v2 cross-review fix):
- Strict HTTPS URL host validation (rejects empty-host 'https://', localhost/loopback).
- Rejects placeholder reasons ('TBD'/'TODO'/'N/A') and requires Japanese characters in reason.ja.
- Detects duplicate identity names across files and intake.distributionAllowed contradictions
  so supplement counts can never be inflated or unidentified HOLD slots falsely reduced.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
JA_CHAR_RE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff]")
PLACEHOLDER_VALUES = {"tbd", "todo", "n/a", "na", "fixme", "pending", "unknown", "-", "none", "null"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def is_valid_iso_date(val: Any) -> bool:
    if not isinstance(val, str) or not DATE_RE.match(val):
        return False
    try:
        parsed = dt.date.fromisoformat(val)
    except ValueError:
        return False
    # Reject implausible future dates (allow +1 day for timezone skew)
    max_allowed = dt.date.today() + dt.timedelta(days=1)
    return dt.date(2020, 1, 1) <= parsed <= max_allowed


def is_valid_https_url(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s or any(ch.isspace() for ch in s):
        return False
    parsed = urlparse(s)
    if parsed.scheme != "https":
        return False
    host = (parsed.hostname or "").lower()
    if not host or "." not in host:
        return False
    if host in ("localhost", "0.0.0.0") or host.startswith("127.") or host == "::1":
        return False
    return True


def is_valid_reason_en(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    return bool(s) and s.lower() not in PLACEHOLDER_VALUES


def is_valid_reason_ja(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    s = val.strip()
    if not s or s.lower() in PLACEHOLDER_VALUES:
        return False
    return bool(JA_CHAR_RE.search(s))


def split_bilingual_rationale(text: Any) -> tuple[str | None, str | None]:
    """Split 'EN / JA' bilingual candidateRationale into (en, ja) without fabricating."""
    if not isinstance(text, str) or not text.strip():
        return None, None
    if " / " in text:
        en_part, ja_part = text.split(" / ", 1)
        en_s = en_part.strip() or None
        ja_s = ja_part.strip() or None
        return en_s, ja_s
    return text.strip(), None


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def resolve_gap(
    catalog_dir: Path,
    pr610_worksheet_path: Path,
    target_total: int = 29,
) -> dict[str, Any]:
    not_included_path = catalog_dir / "site" / "data" / "not-included.json"
    direct_get_path = catalog_dir / "external" / "direct-get.json"
    standalone_get_path = catalog_dir / "external" / "standalone-get.json"
    identities_dir = catalog_dir / "identities"

    tracked_inputs = [
        not_included_path,
        direct_get_path,
        standalone_get_path,
        pr610_worksheet_path,
    ] + sorted(identities_dir.glob("*.json"))
    pre_hashes = {str(p): sha256_file(p) for p in tracked_inputs if p.is_file()}

    ni_data = load_json(not_included_path)
    existing_ids: set[str] = set()
    tier_counts: dict[str, int] = {}
    for tier in ni_data.get("tiers", []):
        tid = tier.get("id", "unknown")
        items = tier.get("items", [])
        tier_counts[tid] = len(items)
        for item in items:
            iid = item.get("id")
            if iid:
                existing_ids.add(iid)

    pr610 = load_json(pr610_worksheet_path)
    pr610_current = pr610.get("current", {})
    pr610_private = pr610.get("privateOwnerSource", {})
    recorded_non_included_total = int(pr610_current.get("nonIncluded29", target_total))
    shortfall_count = max(0, recorded_non_included_total - len(existing_ids))

    fully_supplementable: list[dict[str, Any]] = []
    partially_supplementable_scope_hold: list[dict[str, Any]] = []
    incomplete_catalog_candidates: list[dict[str, Any]] = []
    seen_candidate_names: set[str] = set()

    for id_file in sorted(identities_dir.glob("*.json")):
        rec = load_json(id_file)
        name = rec.get("name") or id_file.stem
        intake = rec.get("intake") or {}
        if intake.get("class") != "research-only" and intake.get("distributionAllowed", True):
            continue
        if name in existing_ids:
            continue

        res = rec.get("research") or {}
        status = res.get("status", "unknown")
        last_reviewed = res.get("lastReviewed")
        date_ok = is_valid_iso_date(last_reviewed)

        wbs = res.get("windowsBinarySources") or []
        ev_urls = [u for u in (res.get("evidenceUrls") or []) if is_valid_https_url(u)]
        wbs_urls = [
            s.get("url")
            for s in wbs
            if isinstance(s, dict) and is_valid_https_url(s.get("url"))
        ]

        # If windowsBinarySources is declared, require its primary URL to be valid HTTPS (do not silently mask a broken primary URL with evidenceUrls)
        raw_wbs_present = isinstance(wbs, list) and len(wbs) > 0
        if raw_wbs_present:
            primary_wbs_url = wbs[0].get("url") if isinstance(wbs[0], dict) else None
            official_url = primary_wbs_url if is_valid_https_url(primary_wbs_url) else None
            url_source = "research.windowsBinarySources[0].url" if official_url else None
        else:
            official_url = ev_urls[0] if ev_urls else None
            url_source = "research.evidenceUrls[0]" if official_url else None
        url_ok = is_valid_https_url(official_url)

        if status == "not-planned":
            reason_en = (res.get("notPlannedReason") or "").strip() or None
            reason_ja = (res.get("notPlannedReasonJa") or "").strip() or None
            reason_source = "research.notPlannedReason / research.notPlannedReasonJa"
        else:
            reason_en, reason_ja = split_bilingual_rationale(res.get("candidateRationale"))
            reason_source = "research.candidateRationale (EN / JA split)"

        missing_fields: list[str] = []
        if not is_valid_reason_en(reason_en):
            missing_fields.append("reason.en")
        if not is_valid_reason_ja(reason_ja):
            missing_fields.append("reason.ja")
        if not date_ok:
            missing_fields.append("lastReviewed")
        if not url_ok:
            missing_fields.append("officialUrl")
        if intake.get("class") == "research-only" and intake.get("distributionAllowed") is True:
            missing_fields.append("intake.distributionAllowed_contradiction")
        if name in seen_candidate_names:
            missing_fields.append("duplicate_identity_name")
        if id_file.stem != name:
            missing_fields.append("filename_name_mismatch")
        seen_candidate_names.add(name)

        entry = {
            "id": name,
            "sourceFile": f"identities/{id_file.name}",
            "upstreamRepository": rec.get("upstreamRepository"),
            "researchStatus": status,
            "reasonCode": res.get("reasonCode"),
            "reason": {
                "en": reason_en if is_valid_reason_en(reason_en) else None,
                "ja": reason_ja if is_valid_reason_ja(reason_ja) else None,
                "sourceField": reason_source,
            },
            "lastReviewed": last_reviewed if date_ok else None,
            "officialUrl": official_url if url_ok else None,
            "officialUrlSourceField": url_source,
            "evidenceUrlsCount": len(ev_urls),
            "windowsBinarySourcesCount": len(wbs_urls),
            "missingFields": missing_fields,
        }

        if not missing_fields and status == "not-planned":
            entry["resolutionClass"] = "FULLY_SUPPLEMENTABLE_NOT_PLANNED"
            entry["holdReason"] = None
            fully_supplementable.append(entry)
        elif not missing_fields and status == "candidate":
            entry["resolutionClass"] = "DATA_COMPLETE_SCOPE_HOLD_CANDIDATE"
            entry["holdReason"] = (
                "CANDIDATE_INCLUSION_SCOPE_HOLD: All 3 fields (EN/JA rationale, lastReviewed, "
                "official https:// release URL) exist in public catalog, but research.status is "
                "'candidate' with windowsBinarySources=[] rather than finalized 'not-planned'. "
                "Requires owner/private-master confirmation whether candidate items belong in the "
                "non-included-29 page."
            )
            partially_supplementable_scope_hold.append(entry)
        else:
            entry["resolutionClass"] = "INCOMPLETE_PUBLIC_CANDIDATE_HOLD"
            entry["holdReason"] = (
                f"MISSING_OR_INVALID_FIELDS_HOLD: {', '.join(missing_fields)}."
            )
            incomplete_catalog_candidates.append(entry)

    candidate_ids = {
        x["id"]
        for x in (
            fully_supplementable
            + partially_supplementable_scope_hold
            + incomplete_catalog_candidates
        )
    }
    excluded_cli_supported: list[dict[str, Any]] = []
    if direct_get_path.is_file():
        dg = load_json(direct_get_path)
        for ext in sorted(
            {r.get("extension") for r in dg.get("records", []) if isinstance(r, dict) and r.get("extension")}
        ):
            if ext not in existing_ids and ext not in candidate_ids:
                excluded_cli_supported.append(
                    {
                        "id": ext,
                        "sourceFile": "external/direct-get.json",
                        "reason": "CLI-supported external extension (--source external), not excluded from CLI.",
                    }
                )
    if standalone_get_path.is_file():
        sg = load_json(standalone_get_path)
        for item in sorted(
            {r.get("item") for r in sg.get("records", []) if isinstance(r, dict) and r.get("item")}
        ):
            if item not in existing_ids and item not in candidate_ids:
                excluded_cli_supported.append(
                    {
                        "id": item,
                        "sourceFile": "external/standalone-get.json",
                        "reason": "CLI-supported standalone tool/driver, not excluded from CLI.",
                    }
                )

    # Count ONLY unique valid candidates (never let duplicate/invalid files reduce unidentified HOLD slots)
    valid_unique_in_gap = len(fully_supplementable) + len(partially_supplementable_scope_hold)
    unidentified_min = max(0, shortfall_count - valid_unique_in_gap)
    unidentified_if_candidates_excluded = max(0, shortfall_count - len(fully_supplementable))

    unidentified_slots = [
        {
            "slot": f"unidentified_remainder_{idx:02d}",
            "status": "HOLD",
            "holdCode": "UNIDENTIFIED_REMAINDER_HOLD",
            "reason": None,
            "lastReviewed": None,
            "officialUrl": None,
            "explanation": (
                "Item identity, reason, lastReviewed, and officialUrl are not published in "
                "public pgextwin/catalog or public pgextwin/pgextwin-build-staging records. "
                "Not fabricated; awaiting owner-authorized public-safe export from the private master."
            ),
        }
        for idx in range(1, unidentified_min + 1)
    ]

    staging_hints_unmaterialized: list[dict[str, Any]] = []
    if (
        pr610_current.get("kcacheNotCentral") is True
        and "pg_stat_kcache" not in existing_ids
        and "pg_stat_kcache" not in candidate_ids
    ):
        staging_hints_unmaterialized.append(
            {
                "id": "pg_stat_kcache",
                "stagingEvidence": "PR #610 unified-outreach-public-safe-worksheet.json: current.kcacheNotCentral == true",
                "publicCatalogIdentityExists": (identities_dir / "pg_stat_kcache.json").is_file(),
                "status": "HOLD",
                "holdCode": "STAGING_HINT_UNMATERIALIZED_IN_PUBLIC_CATALOG",
                "missingFields": ["reason.en", "reason.ja", "lastReviewed", "officialUrl"],
                "note": (
                    "Referenced as non-central in staging PR #610, but no public identity file, "
                    "bilingual non-inclusion reason, lastReviewed date, or official URL exists in "
                    "public pgextwin/catalog. Counted within the unidentified remainder HOLD slots."
                ),
            }
        )

    post_hashes = {str(p): sha256_file(p) for p in tracked_inputs if p.is_file()}
    immutability_verified = pre_hashes == post_hashes

    hold_items = [
        {
            "holdCode": "UNIDENTIFIED_REMAINDER_HOLD",
            "count": unidentified_min,
            "summary": (
                f"{unidentified_min} of {shortfall_count} shortfall slots cannot be identified from "
                "existing public catalog + staging records because the authoritative 29-item master "
                "is private-only (PR #610: sourcePrivateAudienceOnly=true, sourceRowsPublicExportFalse=79)."
            ),
        },
        {
            "holdCode": "CANDIDATE_INCLUSION_SCOPE_HOLD",
            "count": len(partially_supplementable_scope_hold),
            "summary": (
                f"{len(partially_supplementable_scope_hold)} research-only 'candidate' items "
                f"({', '.join(x['id'] for x in partially_supplementable_scope_hold)}) have complete "
                "EN/JA rationale, lastReviewed, and https:// official release URL in public catalog, "
                "but are status='candidate' rather than 'not-planned'; inclusion in the 29-item "
                "excluded page requires owner confirmation (if excluded, unidentified remainder becomes "
                f"{unidentified_if_candidates_excluded})."
            ),
        },
    ]
    if staging_hints_unmaterialized:
        hold_items.append(
            {
                "holdCode": "STAGING_HINT_UNMATERIALIZED_IN_PUBLIC_CATALOG",
                "count": len(staging_hints_unmaterialized),
                "summary": (
                    "pg_stat_kcache is flagged kcacheNotCentral=true in PR #610, but has no public "
                    "catalog identity record (reason/date/officialUrl missing); kept in HOLD without fabrication."
                ),
            }
        )
    if incomplete_catalog_candidates:
        hold_items.append(
            {
                "holdCode": "MISSING_OR_INVALID_FIELDS_HOLD",
                "count": len(incomplete_catalog_candidates),
                "summary": (
                    f"{len(incomplete_catalog_candidates)} public research-only candidate files failed "
                    "strict validation (missing/placeholder reason, invalid URL/date, duplicate name, or intake contradiction)."
                ),
            }
        )

    return {
        "schema": "pgextwin.not_included_16_gap_resolution.v2",
        "generatedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "mode": "read-only-no-external-lookup",
        "inputImmutabilityVerified": immutability_verified,
        "trackedInputFilesCount": len(pre_hashes),
        "governanceBaseline": {
            "diagnostic": f"{pr610_current.get('diagnostic', 296)}/296",
            "repairPending": pr610_current.get("repairPending", 0),
            "formalBinding": f"{pr610_current.get('formalBindingCount', 0)}/296",
            "noExternalLookup": True,
            "noFormalBindingOrPublication": True,
        },
        "counts": {
            "targetNonIncludedTotal": recorded_non_included_total,
            "existingNotIncludedJson": len(existing_ids),
            "existingByTier": tier_counts,
            "shortfallToResolve": shortfall_count,
            "fullySupplementableNotPlanned": len(fully_supplementable),
            "dataCompleteScopeHoldCandidate": len(partially_supplementable_scope_hold),
            "incompletePublicCandidateHold": len(incomplete_catalog_candidates),
            "totalValidUniqueSupplementCandidates": valid_unique_in_gap,
            "unidentifiedRemainderHoldMin": unidentified_min,
            "unidentifiedRemainderHoldIfCandidatesExcluded": unidentified_if_candidates_excluded,
            "excludedCliSupportedExternalCount": len(excluded_cli_supported),
            "stagingHintsUnmaterializedCount": len(staging_hints_unmaterialized),
        },
        "privateMasterReference": {
            "source": "PR #610 unified-outreach-public-safe-worksheet.json",
            "sha256": pr610_private.get("sha256"),
            "sourcePrivateAudienceOnly": pr610_private.get("sourcePrivateAudienceOnly"),
            "sourceRowsPublicExportFalse": pr610_private.get("sourceRowsPublicExportFalse"),
            "noPrivateContentExported": pr610_private.get("noPrivateContentExported"),
        },
        "fullySupplementableCandidates": fully_supplementable,
        "scopeHoldCandidates": partially_supplementable_scope_hold,
        "incompletePublicCandidates": incomplete_catalog_candidates,
        "unidentifiedRemainderSlots": unidentified_slots,
        "stagingHintsUnmaterialized": staging_hints_unmaterialized,
        "excludedCliSupportedExternal": excluded_cli_supported,
        "holds": hold_items,
        "overallVerdict": "PARTIAL_SUPPLEMENT_WITH_HOLD" if (unidentified_min > 0 or hold_items) else "COMPLETE",
    }


def run_self_test() -> dict[str, Any]:
    """Run synthetic self-tests including adversarial false-acceptance counter-examples."""
    checks: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="ni16_selftest_v2_") as tmp:
        root = Path(tmp)
        cat = root / "catalog"
        (cat / "site" / "data").mkdir(parents=True)
        (cat / "identities").mkdir(parents=True)
        (cat / "external").mkdir(parents=True)

        (cat / "site" / "data" / "not-included.json").write_text(
            json.dumps({
                "schemaVersion": 1,
                "tiers": [{
                    "id": "cli-unsupported",
                    "items": [
                        {"id": "existing_a", "officialUrl": "https://example.org/a", "reason": {"en": "Reason A", "ja": "理由A"}},
                        {"id": "existing_b", "officialUrl": "https://example.org/b", "reason": {"en": "Reason B", "ja": "理由B"}},
                    ],
                }],
            }),
            encoding="utf-8",
        )

        # Valid not-planned
        (cat / "identities" / "cand_full.json").write_text(
            json.dumps({
                "name": "cand_full",
                "intake": {"class": "research-only", "distributionAllowed": False},
                "research": {
                    "status": "not-planned",
                    "lastReviewed": "2026-12-20",
                    "reasonCode": "existing-windows-distribution",
                    "notPlannedReason": "Official Windows binary exists.",
                    "notPlannedReasonJa": "公式Windowsバイナリが存在します。",
                    "windowsBinarySources": [{"url": "https://example.org/cand_full"}],
                    "evidenceUrls": ["https://example.org/cand_full/docs"],
                },
            }),
            encoding="utf-8",
        )
        # Valid candidate -> scope HOLD
        (cat / "identities" / "cand_scope_hold.json").write_text(
            json.dumps({
                "name": "cand_scope_hold",
                "intake": {"class": "research-only", "distributionAllowed": False},
                "research": {
                    "status": "candidate",
                    "lastReviewed": "2026-12-18",
                    "candidateRationale": "Needs MSVC testing. / MSVC検証が必要です。",
                    "evidenceUrls": ["https://example.org/cand_scope_hold/v1"],
                    "windowsBinarySources": [],
                },
            }),
            encoding="utf-8",
        )
        # Counter-example 627-D1 & D2: placeholder JA "TBD", empty-host "https://", future date "2099-01-01"
        (cat / "identities" / "cand_placeholder.json").write_text(
            json.dumps({
                "name": "cand_placeholder",
                "intake": {"class": "research-only", "distributionAllowed": True},
                "research": {
                    "status": "not-planned",
                    "lastReviewed": "2099-01-01",
                    "notPlannedReason": "TBD",
                    "notPlannedReasonJa": "TBD",
                    "windowsBinarySources": [{"url": "https://"}],
                    "evidenceUrls": ["https://example.org/fallback"],
                },
            }),
            encoding="utf-8",
        )
        # Counter-example 627-D3: duplicate name in another file must NOT inflate count
        (cat / "identities" / "cand_full_dup.json").write_text(
            json.dumps({
                "name": "cand_full",
                "intake": {"class": "research-only", "distributionAllowed": False},
                "research": {
                    "status": "not-planned",
                    "lastReviewed": "2026-12-20",
                    "notPlannedReason": "Official Windows binary exists.",
                    "notPlannedReasonJa": "公式Windowsバイナリが存在します。",
                    "windowsBinarySources": [{"url": "https://example.org/cand_full"}],
                    "evidenceUrls": [],
                },
            }),
            encoding="utf-8",
        )
        (cat / "external" / "direct-get.json").write_text(
            json.dumps({"schemaVersion": 1, "records": [{"extension": "cli_supported_ext"}]}),
            encoding="utf-8",
        )
        (cat / "external" / "standalone-get.json").write_text(
            json.dumps({"schemaVersion": 1, "records": [{"item": "cli_standalone_tool"}]}),
            encoding="utf-8",
        )
        ws = root / "pr610.json"
        ws.write_text(
            json.dumps({
                "current": {"diagnostic": 296, "repairPending": 0, "formalBindingCount": 0, "nonIncluded29": 7, "kcacheNotCentral": True},
                "privateOwnerSource": {"sha256": "0" * 64, "sourcePrivateAudienceOnly": True, "sourceRowsPublicExportFalse": 79, "noPrivateContentExported": True},
            }),
            encoding="utf-8",
        )

        res = resolve_gap(cat, ws, target_total=7)
        c = res["counts"]
        inc = {x["sourceFile"]: x for x in res["incompletePublicCandidates"]}

        def assert_case(cid: str, cond: bool, detail: str) -> None:
            checks.append({"id": cid, "passed": bool(cond), "detail": detail})

        assert_case("shortfall_math", c["shortfallToResolve"] == 5, f"got {c['shortfallToResolve']}")
        assert_case("full_not_planned_not_inflated_by_dup", c["fullySupplementableNotPlanned"] == 1, f"got {c['fullySupplementableNotPlanned']}")
        assert_case("candidate_scope_hold_detected", c["dataCompleteScopeHoldCandidate"] == 1, f"got {c['dataCompleteScopeHoldCandidate']}")
        assert_case(
            "rejects_placeholder_tbd_and_empty_host_and_future_date_and_intake_contradiction",
            "identities/cand_placeholder.json" in inc
            and {"reason.en", "reason.ja", "lastReviewed", "officialUrl", "intake.distributionAllowed_contradiction"}.issubset(
                set(inc["identities/cand_placeholder.json"]["missingFields"])
            ),
            f"missing={inc.get('identities/cand_placeholder.json', {}).get('missingFields')}",
        )
        assert_case(
            "rejects_duplicate_identity_name_and_filename_mismatch",
            "identities/cand_full_dup.json" in inc
            and {"duplicate_identity_name", "filename_name_mismatch"}.issubset(
                set(inc["identities/cand_full_dup.json"]["missingFields"])
            ),
            f"missing={inc.get('identities/cand_full_dup.json', {}).get('missingFields')}",
        )
        assert_case(
            "unidentified_remainder_not_shrunk_by_invalid_candidates",
            c["unidentifiedRemainderHoldMin"] == 3,
            f"got {c['unidentifiedRemainderHoldMin']}",
        )
        assert_case("cli_supported_external_excluded", c["excludedCliSupportedExternalCount"] == 2, f"got {c['excludedCliSupportedExternalCount']}")
        assert_case("kcache_hint_recorded", c["stagingHintsUnmaterializedCount"] == 1, f"got {c['stagingHintsUnmaterializedCount']}")
        assert_case("rejects_localhost_url", is_valid_https_url("https://localhost/foo") is False and is_valid_https_url("https://127.0.0.1/a") is False, "localhost rejected")
        assert_case("rejects_english_only_ja_reason", is_valid_reason_ja("English only text") is False, "non-JA rejected")
        assert_case("read_only_immutability", res["inputImmutabilityVerified"] is True, f"got {res['inputImmutabilityVerified']}")

    passed_count = sum(1 for x in checks if x["passed"])
    return {
        "schema": "pgextwin.not_included_16_gap_selftest.v2",
        "executedAtUtc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "passed": passed_count == len(checks),
        "passedCount": passed_count,
        "totalCount": len(checks),
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Resolve the 16-item shortfall of non-included-29 using existing public catalog + staging records only (v2 hardened)."
    )
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--catalog-dir", type=Path)
    parser.add_argument("--pr610-worksheet", type=Path)
    parser.add_argument("--out-dir", type=Path)
    args = parser.parse_args()

    if args.self_test:
        st = run_self_test()
        if args.out_dir:
            args.out_dir.mkdir(parents=True, exist_ok=True)
            (args.out_dir / "self-test.json").write_text(json.dumps(st, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(st, ensure_ascii=False, indent=2))
        return 0 if st["passed"] else 1

    if not args.catalog_dir or not args.pr610_worksheet:
        parser.error("--catalog-dir and --pr610-worksheet are required unless --self-test is set.")

    result = resolve_gap(args.catalog_dir, args.pr610_worksheet)
    if args.out_dir:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        summary = {
            k: result[k]
            for k in (
                "schema", "generatedAtUtc", "mode", "inputImmutabilityVerified",
                "trackedInputFilesCount", "governanceBaseline", "counts",
                "privateMasterReference", "holds", "overallVerdict",
            )
        }
        (args.out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["counts"], ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
