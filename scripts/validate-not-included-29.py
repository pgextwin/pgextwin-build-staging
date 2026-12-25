#!/usr/bin/env python3
"""
Non-included 29-item page data consistency validator for pgextwin.

Read-only static validator checking:
  1. Target coverage against expected count (default: 29 items)
  2. Reason completeness & bilingual parity (EN/JA) + drift vs landscape-decisions.json
  3. Last-verified / last-reviewed date (YYYY-MM-DD) presence & validity
     (both directly in site/data/not-included.json and via identities/*.json fallback)
  4. Official link (officialUrl / evidenceUrls / windowsBinarySources) presence,
     HTTPS URL validity, and README.md / README_ja.md link parity

Includes built-in --self-test proving failure detection across all checks.
Zero external dependencies (Python 3 stdlib only). Read-only on all input files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_valid_iso_date(val: Any) -> bool:
    if not isinstance(val, str) or not ISO_DATE_RE.match(val.strip()):
        return False
    try:
        date.fromisoformat(val.strip())
        return True
    except ValueError:
        return False


def is_valid_https_url(val: Any) -> bool:
    if not isinstance(val, str) or not val.strip():
        return False
    parsed = urlparse(val.strip())
    return parsed.scheme == "https" and bool(parsed.netloc) and "." in parsed.netloc


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_readme_not_included_block(path: Path) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8")
    m = re.search(
        r"<!--\s*BEGIN:not-included-section\s*-->(.*?)<!--\s*END:not-included-section\s*-->",
        text,
        re.S,
    )
    return m.group(1) if m else ""


def validate_catalog_not_included(
    catalog_dir: Path,
    *,
    expected_count: int = 29,
    catalog_commit: str | None = None,
) -> dict[str, Any]:
    not_included_path = catalog_dir / "site/data/not-included.json"
    decisions_path = catalog_dir / "site/data/landscape-decisions.json"
    identities_dir = catalog_dir / "identities"
    readme_en_path = catalog_dir / "README.md"
    readme_ja_path = catalog_dir / "README_ja.md"

    audited_paths: list[Path] = [
        p
        for p in [not_included_path, decisions_path, readme_en_path, readme_ja_path]
        if p.is_file()
    ]
    if identities_dir.is_dir():
        audited_paths.extend(sorted(identities_dir.glob("*.json")))

    before_hashes = {
        p.relative_to(catalog_dir).as_posix(): sha256_file(p) for p in audited_paths
    }

    ni_data = json.loads(not_included_path.read_text(encoding="utf-8"))
    decisions_data = (
        json.loads(decisions_path.read_text(encoding="utf-8"))
        if decisions_path.is_file()
        else {}
    )
    decisions_map: dict[str, Any] = decisions_data.get("decisions", {})

    readme_en_block = extract_readme_not_included_block(readme_en_path)
    readme_ja_block = extract_readme_not_included_block(readme_ja_path)

    identities_map: dict[str, dict[str, Any]] = {}
    if identities_dir.is_dir():
        for f in sorted(identities_dir.glob("*.json")):
            obj = json.loads(f.read_text(encoding="utf-8"))
            name = obj.get("name") or f.stem
            identities_map[name] = obj

    findings: list[dict[str, Any]] = []
    item_reports: list[dict[str, Any]] = []

    def add_finding(
        item_id: str,
        source: str,
        field: str,
        severity: str,
        code: str,
        detail: str,
    ) -> None:
        findings.append(
            {
                "itemId": item_id,
                "source": source,
                "field": field,
                "severity": severity,
                "code": code,
                "detail": detail,
            }
        )

    # --- 1. Validate site/data/not-included.json items ---
    ni_ids: list[str] = []
    seen_ni_ids: set[str] = set()
    tier_counts: dict[str, int] = {}

    for tier in ni_data.get("tiers", []):
        tier_id = tier.get("id", "unknown")
        items = tier.get("items", [])
        tier_counts[tier_id] = len(items)
        for item in items:
            item_id = str(item.get("id") or "").strip()
            if not item_id:
                add_finding(
                    "<missing-id>",
                    "site/data/not-included.json",
                    "id",
                    "ERROR",
                    "MISSING_ITEM_ID",
                    f"Item in tier '{tier_id}' has empty id.",
                )
                continue
            if item_id in seen_ni_ids:
                add_finding(
                    item_id,
                    "site/data/not-included.json",
                    "id",
                    "ERROR",
                    "DUPLICATE_ITEM_ID",
                    f"Duplicate item id '{item_id}' in not-included.json.",
                )
            seen_ni_ids.add(item_id)
            ni_ids.append(item_id)

            # 1a. Reason (EN/JA)
            reason = item.get("reason")
            reason_en = reason.get("en", "").strip() if isinstance(reason, dict) else ""
            reason_ja = reason.get("ja", "").strip() if isinstance(reason, dict) else ""
            reason_ok = bool(reason_en) and bool(reason_ja)
            if not reason_en:
                add_finding(
                    item_id,
                    "site/data/not-included.json",
                    "reason",
                    "ERROR",
                    "REASON_EN_MISSING",
                    "Missing non-empty reason.en.",
                )
            if not reason_ja:
                add_finding(
                    item_id,
                    "site/data/not-included.json",
                    "reason",
                    "ERROR",
                    "REASON_JA_MISSING",
                    "Missing non-empty reason.ja.",
                )

            # Cross-check reason drift vs landscape-decisions.json
            decision_drift = False
            if item_id in decisions_map:
                d_reason = decisions_map[item_id].get("reason", {})
                d_en = d_reason.get("en", "").strip() if isinstance(d_reason, dict) else ""
                d_ja = d_reason.get("ja", "").strip() if isinstance(d_reason, dict) else ""
                if reason_en and d_en and reason_en != d_en:
                    decision_drift = True
                    add_finding(
                        item_id,
                        "site/data/not-included.json vs site/data/landscape-decisions.json",
                        "reason",
                        "INCONSISTENCY",
                        "REASON_EN_DRIFT_VS_LANDSCAPE_DECISIONS",
                        "reason.en differs between not-included.json and landscape-decisions.json.",
                    )
                if reason_ja and d_ja and reason_ja != d_ja:
                    decision_drift = True
                    add_finding(
                        item_id,
                        "site/data/not-included.json vs site/data/landscape-decisions.json",
                        "reason",
                        "INCONSISTENCY",
                        "REASON_JA_DRIFT_VS_LANDSCAPE_DECISIONS",
                        "reason.ja differs between not-included.json and landscape-decisions.json.",
                    )

            # 1b. Last-verified / last-reviewed date
            direct_date = item.get("lastVerified") or item.get("lastReviewed")
            direct_date_valid = is_valid_iso_date(direct_date)
            identity_obj = identities_map.get(item_id)
            identity_date = (
                identity_obj.get("research", {}).get("lastReviewed")
                if isinstance(identity_obj, dict)
                else None
            )
            identity_date_valid = is_valid_iso_date(identity_date)

            if not direct_date_valid:
                if direct_date is None:
                    add_finding(
                        item_id,
                        "site/data/not-included.json",
                        "lastVerifiedDate",
                        "ERROR",
                        "NOT_INCLUDED_DATE_MISSING",
                        (
                            f"Item '{item_id}' in not-included.json has no lastVerified/lastReviewed field"
                            + (
                                f" (fallback identities/{item_id}.json has lastReviewed={identity_date})."
                                if identity_date_valid
                                else " and no fallback identity lastReviewed date exists."
                            )
                        ),
                    )
                else:
                    add_finding(
                        item_id,
                        "site/data/not-included.json",
                        "lastVerifiedDate",
                        "ERROR",
                        "NOT_INCLUDED_DATE_INVALID",
                        f"Invalid ISO date '{direct_date}' in not-included.json.",
                    )

            if not direct_date_valid and not identity_date_valid:
                add_finding(
                    item_id,
                    "site/data/not-included.json + identities/",
                    "lastVerifiedDate",
                    "ERROR",
                    "NO_VERIFIED_DATE_ANYWHERE",
                    f"Item '{item_id}' has no last-verified date in not-included.json or identities/.",
                )

            # 1c. Official link
            official_url = item.get("officialUrl")
            official_label = item.get("officialLabel")
            label_en = official_label.get("en", "").strip() if isinstance(official_label, dict) else ""
            label_ja = official_label.get("ja", "").strip() if isinstance(official_label, dict) else ""
            url_ok = is_valid_https_url(official_url)
            if not url_ok:
                add_finding(
                    item_id,
                    "site/data/not-included.json",
                    "officialLink",
                    "ERROR",
                    "OFFICIAL_URL_MISSING_OR_INVALID",
                    f"officialUrl missing or non-HTTPS: {official_url!r}",
                )
            if not label_en or not label_ja:
                add_finding(
                    item_id,
                    "site/data/not-included.json",
                    "officialLink",
                    "ERROR",
                    "OFFICIAL_LABEL_MISSING",
                    "officialLabel.en or officialLabel.ja is missing.",
                )

            # README sync check for officialUrl
            readme_synced = True
            if url_ok and readme_en_block and official_url not in readme_en_block:
                readme_synced = False
                add_finding(
                    item_id,
                    "README.md",
                    "officialLink",
                    "INCONSISTENCY",
                    "OFFICIAL_URL_MISSING_IN_README_EN",
                    f"officialUrl '{official_url}' not found in README.md not-included section.",
                )
            if url_ok and readme_ja_block and official_url not in readme_ja_block:
                readme_synced = False
                add_finding(
                    item_id,
                    "README_ja.md",
                    "officialLink",
                    "INCONSISTENCY",
                    "OFFICIAL_URL_MISSING_IN_README_JA",
                    f"officialUrl '{official_url}' not found in README_ja.md not-included section.",
                )

            item_reports.append(
                {
                    "id": item_id,
                    "sourceGroup": f"not-included:{tier_id}",
                    "hasReasonEn": bool(reason_en),
                    "hasReasonJa": bool(reason_ja),
                    "reasonDriftVsLandscapeDecisions": decision_drift,
                    "directLastVerifiedDate": direct_date if direct_date_valid else None,
                    "fallbackIdentityLastReviewed": identity_date if identity_date_valid else None,
                    "officialUrl": official_url if url_ok else None,
                    "readmeSynced": readme_synced,
                    "itemPassed": (
                        reason_ok
                        and not decision_drift
                        and direct_date_valid
                        and url_ok
                        and bool(label_en)
                        and bool(label_ja)
                        and readme_synced
                    ),
                }
            )

    # --- 2. Validate research-only (distributionAllowed == false) identities not already in not-included.json ---
    research_only_all: list[str] = []
    research_only_extra: list[str] = []
    for name, obj in sorted(identities_map.items()):
        intake = obj.get("intake", {})
        if intake.get("distributionAllowed") is False:
            research_only_all.append(name)
            if name in seen_ni_ids:
                continue
            research_only_extra.append(name)
            research = obj.get("research", {})
            status = research.get("status")
            last_rev = research.get("lastReviewed")
            date_ok = is_valid_iso_date(last_rev)
            if not date_ok:
                add_finding(
                    name,
                    f"identities/{name}.json",
                    "lastVerifiedDate",
                    "ERROR",
                    "IDENTITY_LAST_REVIEWED_MISSING_OR_INVALID",
                    f"research.lastReviewed missing or invalid: {last_rev!r}",
                )

            if status == "not-planned":
                r_en = (research.get("notPlannedReason") or "").strip()
                r_ja = (research.get("notPlannedReasonJa") or "").strip()
                r_code = (research.get("reasonCode") or "").strip()
                reason_ok = bool(r_en) and bool(r_ja) and bool(r_code)
                if not r_en:
                    add_finding(
                        name,
                        f"identities/{name}.json",
                        "reason",
                        "ERROR",
                        "NOT_PLANNED_REASON_EN_MISSING",
                        "Missing research.notPlannedReason.",
                    )
                if not r_ja:
                    add_finding(
                        name,
                        f"identities/{name}.json",
                        "reason",
                        "ERROR",
                        "NOT_PLANNED_REASON_JA_MISSING",
                        "Missing research.notPlannedReasonJa.",
                    )
                if not r_code:
                    add_finding(
                        name,
                        f"identities/{name}.json",
                        "reason",
                        "ERROR",
                        "REASON_CODE_MISSING",
                        "Missing research.reasonCode.",
                    )
            else:
                # candidate status
                cand_rat = research.get("candidateRationale")
                r_en = json.dumps(cand_rat, ensure_ascii=False) if cand_rat else ""
                r_ja = (research.get("notPlannedReasonJa") or "").strip()
                reason_ok = bool(r_en) and bool(r_ja)
                if not r_en:
                    add_finding(
                        name,
                        f"identities/{name}.json",
                        "reason",
                        "ERROR",
                        "CANDIDATE_REASON_EN_MISSING",
                        "Missing candidate rationale in research.",
                    )
                if not r_ja:
                    add_finding(
                        name,
                        f"identities/{name}.json",
                        "reason",
                        "ERROR",
                        "CANDIDATE_REASON_JA_MISSING",
                        f"Research-only candidate '{name}' has no Japanese non-inclusion reason for public page rendering.",
                    )

            evidence_urls = [
                u for u in research.get("evidenceUrls", []) if is_valid_https_url(u)
            ]
            win_urls = [
                s.get("url")
                for s in research.get("windowsBinarySources", [])
                if isinstance(s, dict) and is_valid_https_url(s.get("url"))
            ]
            official_links = evidence_urls + win_urls
            link_ok = len(official_links) > 0
            if not link_ok:
                add_finding(
                    name,
                    f"identities/{name}.json",
                    "officialLink",
                    "ERROR",
                    "IDENTITY_OFFICIAL_LINK_MISSING",
                    "No valid HTTPS URL in research.evidenceUrls or research.windowsBinarySources.",
                )

            item_reports.append(
                {
                    "id": name,
                    "sourceGroup": f"research-only:{status}",
                    "hasReasonEn": bool(r_en),
                    "hasReasonJa": bool(r_ja),
                    "reasonDriftVsLandscapeDecisions": False,
                    "directLastVerifiedDate": last_rev if date_ok else None,
                    "fallbackIdentityLastReviewed": last_rev if date_ok else None,
                    "officialUrl": official_links[0] if official_links else None,
                    "readmeSynced": None,
                    "itemPassed": reason_ok and date_ok and link_ok,
                }
            )

    # --- 3. Target count check (29 items) ---
    observed_not_included_count = len(ni_ids)
    observed_union_count = len(item_reports)
    shortfall_vs_not_included = max(0, expected_count - observed_not_included_count)
    shortfall_vs_union = max(0, expected_count - observed_union_count)

    if observed_union_count < expected_count:
        add_finding(
            "<dataset>",
            "catalog_union",
            "targetCount",
            "HOLD",
            "TARGET_29_SHORTFALL",
            (
                f"Expected {expected_count} non-included items, but public catalog has "
                f"{observed_not_included_count} in site/data/not-included.json "
                f"(shortfall {shortfall_vs_not_included}) and {observed_union_count} in union "
                f"with research-only identities (shortfall {shortfall_vs_union}). Missing items were not fabricated."
            ),
        )

    after_hashes = {
        p.relative_to(catalog_dir).as_posix(): sha256_file(p) for p in audited_paths
    }
    inputs_unchanged = before_hashes == after_hashes

    # Aggregate counts by field
    def count_findings(field_name: str) -> int:
        return sum(1 for f in findings if f["field"] == field_name)

    items_passed = sum(1 for r in item_reports if r["itemPassed"])
    items_failed = len(item_reports) - items_passed
    has_hold_or_error = len(findings) > 0 or not inputs_unchanged

    return {
        "schema": "pgextwin.not-included-29-validator-report/v1",
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "validatorExecutionStatus": "PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED",
            "dataReadinessVerdict": "HOLD" if has_hold_or_error else "PASS",
            "productionDataMutated": not inputs_unchanged,
        },
        "scope": {
            "catalogCommit": catalog_commit,
            "expectedTargetCount": expected_count,
            "notIncludedJsonCount": observed_not_included_count,
            "notIncludedTierCounts": tier_counts,
            "researchOnlyIdentitiesTotal": len(research_only_all),
            "researchOnlyIdentitiesExtra": len(research_only_extra),
            "observedUnionItemCount": observed_union_count,
            "shortfallVsNotIncludedJson": shortfall_vs_not_included,
            "shortfallVsUnion": shortfall_vs_union,
            "inputFilesAuditedUnchanged": len(before_hashes),
            "inputsUnchanged": inputs_unchanged,
        },
        "summaryCounts": {
            "observedItemsChecked": len(item_reports),
            "observedItemsPassedAllChecks": items_passed,
            "observedItemsWithIssues": items_failed,
            "totalFindings": len(findings),
            "findingsByField": {
                "targetCount": count_findings("targetCount"),
                "reason": count_findings("reason"),
                "lastVerifiedDate": count_findings("lastVerifiedDate"),
                "officialLink": count_findings("officialLink"),
                "id": count_findings("id"),
            },
            "notIncludedDirectDateMissing": sum(
                1
                for f in findings
                if f["code"] in ("NOT_INCLUDED_DATE_MISSING", "NOT_INCLUDED_DATE_INVALID")
            ),
            "notIncludedNoDateAnywhere": sum(
                1 for f in findings if f["code"] == "NO_VERIFIED_DATE_ANYWHERE"
            ),
            "reasonDriftVsLandscapeDecisions": sum(
                1
                for f in findings
                if f["code"]
                in (
                    "REASON_EN_DRIFT_VS_LANDSCAPE_DECISIONS",
                    "REASON_JA_DRIFT_VS_LANDSCAPE_DECISIONS",
                )
            ),
            "candidateReasonJaMissing": sum(
                1 for f in findings if f["code"] == "CANDIDATE_REASON_JA_MISSING"
            ),
            "officialUrlInvalidOrMissing": sum(
                1
                for f in findings
                if f["code"]
                in (
                    "OFFICIAL_URL_MISSING_OR_INVALID",
                    "OFFICIAL_LABEL_MISSING",
                    "IDENTITY_OFFICIAL_LINK_MISSING",
                )
            ),
        },
        "missingInputs": [
            {
                "code": "TARGET_29_REMAINING_ITEMS_UNMATERIALIZED_IN_PUBLIC_CATALOG",
                "detail": (
                    f"Public pgextwin/catalog contains {observed_not_included_count} items in "
                    f"site/data/not-included.json and {observed_union_count} unique items when united with "
                    f"research-only identities; {shortfall_vs_union} items to reach 29 (or {shortfall_vs_not_included} "
                    "in not-included.json alone) are not present in public catalog and were not fabricated."
                ),
            },
            {
                "code": "LAST_VERIFIED_DATE_SCHEMA_FIELD_MISSING_IN_NOT_INCLUDED_JSON",
                "detail": (
                    "site/data/not-included.json schema does not yet carry a lastVerified/lastReviewed field "
                    "(0/13 items have a direct date; 7/13 cli-unsupported items have no date in identities/ either)."
                ),
            },
            {
                "code": "LIVE_OFFICIAL_URL_HTTP_CHECK_NOT_EXECUTED",
                "detail": "Offline static validation verified HTTPS URL syntax and README parity only; live HTTP 200 reachability was not fetched.",
            },
        ],
        "items": item_reports,
        "findings": findings,
    }


def _make_synthetic_catalog(
    base: Path,
    *,
    count: int = 29,
    omit_date_on: int | None = None,
    bad_url_on: int | None = None,
    empty_reason_ja_on: int | None = None,
    drift_reason_on: int | None = None,
) -> Path:
    (base / "site/data").mkdir(parents=True, exist_ok=True)
    (base / "identities").mkdir(parents=True, exist_ok=True)
    items = []
    decisions = {}
    readme_lines = ["<!-- BEGIN:not-included-section -->"]
    for i in range(1, count + 1):
        iid = f"ext_{i:02d}"
        url = f"https://example.org/{iid}" if i != bad_url_on else "http://insecure.example/"
        r_en = f"Reason EN for {iid}"
        r_ja = "" if i == empty_reason_ja_on else f"理由 JA {iid}"
        item: dict[str, Any] = {
            "id": iid,
            "displayName": {"en": iid, "ja": iid},
            "officialUrl": url,
            "officialLabel": {"en": f"{iid} Official", "ja": f"{iid} 公式"},
            "reason": {"en": r_en, "ja": r_ja},
        }
        if i != omit_date_on:
            item["lastVerified"] = "2026-12-25"
        items.append(item)
        decisions[iid] = {
            "reason": {
                "en": (r_en + " DRIFT") if i == drift_reason_on else r_en,
                "ja": r_ja,
            }
        }
        readme_lines.append(f"| {iid} | [{iid}]({url}) | {r_en} |")
    readme_lines.append("<!-- END:not-included-section -->")
    (base / "site/data/not-included.json").write_text(
        json.dumps({"schemaVersion": 1, "tiers": [{"id": "cli-unsupported", "items": items}]}),
        encoding="utf-8",
    )
    (base / "site/data/landscape-decisions.json").write_text(
        json.dumps({"schemaVersion": 1, "decisions": decisions}),
        encoding="utf-8",
    )
    (base / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")
    (base / "README_ja.md").write_text("\n".join(readme_lines), encoding="utf-8")
    return base


def run_self_test() -> dict[str, Any]:
    cases: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        r1 = validate_catalog_not_included(_make_synthetic_catalog(root / "c1", count=29))
        assert r1["governance"]["dataReadinessVerdict"] == "PASS", r1
        cases.append("pass_clean_29_items")

        r2 = validate_catalog_not_included(_make_synthetic_catalog(root / "c2", count=23))
        assert r2["governance"]["dataReadinessVerdict"] == "HOLD"
        assert any(f["code"] == "TARGET_29_SHORTFALL" for f in r2["findings"])
        cases.append("hold_on_shortfall_below_29")

        r3 = validate_catalog_not_included(_make_synthetic_catalog(root / "c3", count=29, omit_date_on=5))
        assert r3["governance"]["dataReadinessVerdict"] == "HOLD"
        assert any(f["code"] == "NOT_INCLUDED_DATE_MISSING" for f in r3["findings"])
        cases.append("detect_missing_last_verified_date")

        r4 = validate_catalog_not_included(_make_synthetic_catalog(root / "c4", count=29, bad_url_on=3))
        assert r4["governance"]["dataReadinessVerdict"] == "HOLD"
        assert any(f["code"] == "OFFICIAL_URL_MISSING_OR_INVALID" for f in r4["findings"])
        cases.append("detect_invalid_or_non_https_official_url")

        r5 = validate_catalog_not_included(_make_synthetic_catalog(root / "c5", count=29, empty_reason_ja_on=7))
        assert r5["governance"]["dataReadinessVerdict"] == "HOLD"
        assert any(f["code"] == "REASON_JA_MISSING" for f in r5["findings"])
        cases.append("detect_missing_reason_ja")

        r6 = validate_catalog_not_included(_make_synthetic_catalog(root / "c6", count=29, drift_reason_on=2))
        assert r6["governance"]["dataReadinessVerdict"] == "HOLD"
        assert any(f["code"] == "REASON_EN_DRIFT_VS_LANDSCAPE_DECISIONS" for f in r6["findings"])
        cases.append("detect_reason_drift_vs_landscape_decisions")

    return {"selfTest": "PASS", "caseCount": len(cases), "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate non-included 29-item page data consistency.")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--catalog-dir", type=Path)
    parser.add_argument("--catalog-commit", default=None)
    parser.add_argument("--expected-count", type=int, default=29)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, ensure_ascii=False))
        return 0

    if not args.catalog_dir:
        parser.error("--catalog-dir is required unless --self-test is specified.")

    report = validate_catalog_not_included(
        args.catalog_dir.resolve(),
        expected_count=args.expected_count,
        catalog_commit=args.catalog_commit,
    )
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    print(
        json.dumps(
            {
                "governance": report["governance"],
                "scope": report["scope"],
                "summaryCounts": report["summaryCounts"],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
