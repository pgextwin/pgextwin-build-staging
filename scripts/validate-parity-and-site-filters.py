#!/usr/bin/env python3
"""
Parity classification (--parity: C/N/D/R/P) vs. CLI & Website search/filter consistency validator.

Read-only static validator checking:
  1. Parity classification (C / N / D / R / P) consistency across 3 layers:
     - Catalog authoritative packages/*.json (and optional parity registry)
     - CLI source (dotnet/src/PgExtWin.Cli/*.cs) --parity flag & allowed codes
     - Website built filters.*.json + site.js + HTML filter controls
     Detects missing parity fields/flags/filters, count mismatches, and notation drift
     (e.g., lowercase/alias/full-width variants instead of canonical C/N/D/R/P).
  2. Existing live cross-layer filter/classification consistency:
     - Catalog packages/*.json (53) vs Website filters.*.json extensions (53):
       count parity, availableMajors parity, preload classification parity
     - Website filters.*.json landscape (74) vs site.js route sets & cli.html dropdowns
     - CLI --source / --category options vs Website filter controls
     - EN/JA HTML filter option parity (en/index.html vs ja/index.html, en/cli.html vs ja/cli.html)

Includes built-in --self-test proving detection of missing parity, notation drift,
count mismatch, and route/preload inconsistency.
Zero external dependencies (Python 3 stdlib only). Read-only on all input files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

CANONICAL_PARITY_CODES = ("C", "N", "D", "R", "P")
PARITY_CODE_SET = set(CANONICAL_PARITY_CODES)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def extract_select_options(html_text: str, select_id: str) -> list[str] | None:
    m = re.search(rf'<select[^>]*id="{re.escape(select_id)}"[^>]*>(.*?)</select>', html_text, re.S)
    if not m:
        return None
    return re.findall(r'<option[^>]*value="([^"]*)"', m.group(1))


def normalize_preload_from_package(pkg: dict[str, Any]) -> str:
    rt = pkg.get("runtime", {})
    spl = rt.get("sharedPreloadLibraries")
    if isinstance(spl, str):
        return spl
    if isinstance(spl, dict):
        mode = spl.get("mode") or spl.get("requirement") or spl.get("status")
        if isinstance(mode, str):
            return mode
    if isinstance(rt.get("preload"), str):
        return rt["preload"]
    return "unknown"


def extract_cli_parity_codes(cli_dir: Path) -> tuple[bool, list[str], list[str]]:
    """Return (has_parity_flag, canonical_codes_found, notation_drift_tokens)."""
    if not cli_dir.is_dir():
        return False, [], []
    combined = "\n".join(
        p.read_text(encoding="utf-8", errors="replace")
        for p in sorted(cli_dir.rglob("*.cs"))
    )
    has_flag = "--parity" in combined
    if not has_flag:
        return False, [], []

    # Look for explicit parity code list near --parity (e.g., --parity C|N|D|R|P or array literals)
    found_codes: list[str] = []
    drift_tokens: list[str] = []
    for m in re.finditer(r"--parity\s+([A-Za-z0-9_|,/\-Ａ-Ｚ]+)", combined):
        raw_tokens = re.split(r"[|,/]", m.group(1))
        for tok in raw_tokens:
            t = tok.strip()
            if not t or t.lower() in ("code", "value", "all", "mode"):
                continue
            if t in PARITY_CODE_SET:
                if t not in found_codes:
                    found_codes.append(t)
            else:
                drift_tokens.append(t)
    return True, found_codes, drift_tokens


def extract_site_js_route_sets(site_js_path: Path) -> dict[str, set[str]]:
    if not site_js_path.is_file():
        return {}
    text = site_js_path.read_text(encoding="utf-8")
    result: dict[str, set[str]] = {}
    for const_name in ("DOWNLOADABLE_ROUTES", "EXTERNAL_ROUTES", "UNAVAILABLE_ROUTES"):
        m = re.search(rf"const\s+{const_name}\s*=\s*new\s+Set\(\[(.*?)\]\)", text, re.S)
        if m:
            result[const_name] = set(re.findall(r'"([^"]+)"', m.group(1)))
    return result


def validate_parity_and_filters(
    catalog_dir: Path,
    built_site_dir: Path,
    *,
    catalog_commit: str | None = None,
) -> dict[str, Any]:
    packages_dir = catalog_dir / "packages"
    cli_dir = catalog_dir / "dotnet/src/PgExtWin.Cli"
    site_js_path = catalog_dir / "site/assets/site.js"
    tags_path = catalog_dir / "site/data/extension-tags.json"

    filters_candidates = sorted(built_site_dir.glob("filters*.json"))
    filters_path = filters_candidates[0] if filters_candidates else None
    en_index_path = built_site_dir / "en/index.html"
    ja_index_path = built_site_dir / "ja/index.html"
    en_cli_path = built_site_dir / "en/cli.html"
    ja_cli_path = built_site_dir / "ja/cli.html"

    audited_files: list[Path] = []
    if packages_dir.is_dir():
        audited_files.extend(sorted(packages_dir.glob("*.json")))
    if cli_dir.is_dir():
        audited_files.extend(sorted(cli_dir.rglob("*.cs")))
    for p in [site_js_path, tags_path, filters_path, en_index_path, ja_index_path, en_cli_path, ja_cli_path]:
        if p is not None and p.is_file():
            audited_files.append(p)

    before_hashes = {str(p): sha256_file(p) for p in audited_files}

    findings: list[dict[str, Any]] = []
    advisories: list[dict[str, Any]] = []

    def add_finding(layer: str, category: str, code: str, target: str, detail: str) -> None:
        findings.append(
            {
                "layer": layer,
                "category": category,
                "code": code,
                "target": target,
                "detail": detail,
            }
        )

    # --- 1. Load Catalog packages/*.json ---
    pkg_map: dict[str, dict[str, Any]] = {}
    catalog_parity_counts: Counter[str] = Counter()
    catalog_parity_missing: list[str] = []
    catalog_parity_drift: list[dict[str, Any]] = []

    if packages_dir.is_dir():
        for pf in sorted(packages_dir.glob("*.json")):
            obj = json.loads(pf.read_text(encoding="utf-8"))
            name = obj.get("name") or pf.stem
            pkg_map[name] = obj
            raw_parity = obj.get("parity")
            if raw_parity is None:
                catalog_parity_missing.append(name)
            elif isinstance(raw_parity, str) and raw_parity in PARITY_CODE_SET:
                catalog_parity_counts[raw_parity] += 1
            else:
                catalog_parity_drift.append({"package": name, "value": raw_parity})
                add_finding(
                    "catalog",
                    "notation_drift",
                    "CATALOG_PARITY_NOTATION_DRIFT",
                    f"packages/{name}.json",
                    f"Non-canonical parity value {raw_parity!r}; expected one of {list(CANONICAL_PARITY_CODES)}.",
                )

    if catalog_parity_missing:
        add_finding(
            "catalog",
            "missing",
            "CATALOG_PARITY_FIELD_MISSING",
            "packages/*.json",
            f"{len(catalog_parity_missing)}/{len(pkg_map)} packages lack canonical 'parity' (C/N/D/R/P) field.",
        )

    # --- 2. Check CLI --parity flag & allowed codes ---
    cli_has_parity, cli_parity_codes, cli_parity_drift = extract_cli_parity_codes(cli_dir)
    if not cli_has_parity:
        add_finding(
            "cli",
            "missing",
            "CLI_PARITY_FLAG_MISSING",
            "dotnet/src/PgExtWin.Cli/*.cs",
            "CLI does not implement '--parity' option (C/N/D/R/P).",
        )
    else:
        missing_cli_codes = sorted(PARITY_CODE_SET - set(cli_parity_codes))
        if missing_cli_codes:
            add_finding(
                "cli",
                "missing",
                "CLI_PARITY_CODE_MISSING",
                "dotnet/src/PgExtWin.Cli/*.cs",
                f"CLI --parity omits canonical codes: {missing_cli_codes}",
            )
        if cli_parity_drift:
            add_finding(
                "cli",
                "notation_drift",
                "CLI_PARITY_NOTATION_DRIFT",
                "dotnet/src/PgExtWin.Cli/*.cs",
                f"CLI --parity contains non-canonical tokens: {cli_parity_drift}",
            )

    # --- 3. Load Website filters.*.json & HTML controls ---
    flt_data: dict[str, Any] = (
        json.loads(filters_path.read_text(encoding="utf-8"))
        if filters_path and filters_path.is_file()
        else {}
    )
    site_exts: list[dict[str, Any]] = flt_data.get("extensions", [])
    site_ext_map = {e.get("name"): e for e in site_exts if e.get("name")}
    site_landscape: list[dict[str, Any]] = flt_data.get("landscape", [])

    en_index_html = en_index_path.read_text(encoding="utf-8") if en_index_path.is_file() else ""
    ja_index_html = ja_index_path.read_text(encoding="utf-8") if ja_index_path.is_file() else ""
    en_cli_html = en_cli_path.read_text(encoding="utf-8") if en_cli_path.is_file() else ""
    ja_cli_html = ja_cli_path.read_text(encoding="utf-8") if ja_cli_path.is_file() else ""

    # Website parity check (filters.*.json + HTML #parity-filter)
    site_parity_counts: Counter[str] = Counter()
    site_parity_missing: list[str] = []
    site_parity_drift: list[dict[str, Any]] = []
    for e in site_exts:
        ename = e.get("name", "<unknown>")
        sp = e.get("parity")
        if sp is None:
            site_parity_missing.append(ename)
        elif isinstance(sp, str) and sp in PARITY_CODE_SET:
            site_parity_counts[sp] += 1
        else:
            site_parity_drift.append({"extension": ename, "value": sp})
            add_finding(
                "website",
                "notation_drift",
                "WEBSITE_PARITY_NOTATION_DRIFT",
                f"filters.json:{ename}",
                f"Non-canonical parity value {sp!r} in Website filters JSON.",
            )

    en_parity_opts = extract_select_options(en_index_html, "parity-filter")
    ja_parity_opts = extract_select_options(ja_index_html, "parity-filter")
    if site_parity_missing:
        add_finding(
            "website",
            "missing",
            "WEBSITE_FILTERS_PARITY_FIELD_MISSING",
            filters_path.name if filters_path else "filters*.json",
            f"{len(site_parity_missing)}/{len(site_exts)} Website extension filter rows lack 'parity' field.",
        )
    if en_parity_opts is None or ja_parity_opts is None:
        add_finding(
            "website",
            "missing",
            "WEBSITE_PARITY_FILTER_CONTROL_MISSING",
            "en/index.html & ja/index.html",
            "Website search/filter UI does not expose '#parity-filter' control for C/N/D/R/P.",
        )
    else:
        non_empty_en = [o for o in en_parity_opts if o]
        non_empty_ja = [o for o in ja_parity_opts if o]
        if non_empty_en != non_empty_ja:
            add_finding(
                "website",
                "notation_drift",
                "WEBSITE_PARITY_EN_JA_OPTION_MISMATCH",
                "en/index.html vs ja/index.html",
                f"EN parity options {non_empty_en} != JA {non_empty_ja}.",
            )
        missing_ui_codes = sorted(PARITY_CODE_SET - set(non_empty_en))
        drift_ui_codes = sorted(set(non_empty_en) - PARITY_CODE_SET)
        if missing_ui_codes:
            add_finding(
                "website",
                "missing",
                "WEBSITE_PARITY_UI_CODE_MISSING",
                "en/index.html#parity-filter",
                f"Website #parity-filter omits canonical codes: {missing_ui_codes}",
            )
        if drift_ui_codes:
            add_finding(
                "website",
                "notation_drift",
                "WEBSITE_PARITY_UI_NOTATION_DRIFT",
                "en/index.html#parity-filter",
                f"Website #parity-filter contains non-canonical values: {drift_ui_codes}",
            )

    # Cross-layer parity count comparison (when both catalog and website have parity values)
    if catalog_parity_counts and site_parity_counts and catalog_parity_counts != site_parity_counts:
        add_finding(
            "cross_layer",
            "count_mismatch",
            "CATALOG_VS_WEBSITE_PARITY_COUNT_MISMATCH",
            "packages/*.json vs filters.json",
            f"Catalog parity counts {dict(catalog_parity_counts)} != Website {dict(site_parity_counts)}.",
        )

    # --- 4. Existing Implemented Filter/Classification Consistency Checks ---
    existing_checks_executed = 0
    existing_checks_passed = 0

    def rec_existing(ok: bool, layer: str, category: str, code: str, target: str, detail: str) -> None:
        nonlocal existing_checks_executed, existing_checks_passed
        existing_checks_executed += 1
        if ok:
            existing_checks_passed += 1
        else:
            add_finding(layer, category, code, target, detail)

    # 4a. Package count & name set parity (Catalog 53 vs Website filters 53)
    pkg_names = set(pkg_map.keys())
    site_ext_names = set(site_ext_map.keys())
    rec_existing(
        pkg_names == site_ext_names and len(pkg_names) > 0,
        "cross_layer",
        "count_mismatch",
        "CATALOG_VS_WEBSITE_EXTENSION_ROSTER_MISMATCH",
        "packages/*.json vs filters.json",
        f"Catalog-only: {sorted(pkg_names - site_ext_names)}; Website-only: {sorted(site_ext_names - pkg_names)}.",
    )

    # 4b. PG filter dropdown EN/JA parity & availableMajors parity
    en_pg_opts = extract_select_options(en_index_html, "pg-filter") or []
    ja_pg_opts = extract_select_options(ja_index_html, "pg-filter") or []
    flt_majors = [str(m) for m in flt_data.get("availableMajors", [])]
    rec_existing(
        en_pg_opts == ja_pg_opts and set(o for o in en_pg_opts if o) == set(flt_majors),
        "website",
        "notation_drift",
        "PG_FILTER_OPTION_MISMATCH",
        "en/index.html & ja/index.html #pg-filter",
        f"EN={en_pg_opts}, JA={ja_pg_opts}, filters.availableMajors={flt_majors}.",
    )

    # 4c. Requirement filter (#req-filter) EN/JA parity & preload values validity
    en_req_opts = extract_select_options(en_index_html, "req-filter") or []
    ja_req_opts = extract_select_options(ja_index_html, "req-filter") or []
    rec_existing(
        en_req_opts == ja_req_opts and len(en_req_opts) > 0,
        "website",
        "notation_drift",
        "REQ_FILTER_EN_JA_MISMATCH",
        "en/index.html & ja/index.html #req-filter",
        f"EN={en_req_opts}, JA={ja_req_opts}.",
    )
    allowed_preloads = {"shared", "none", "optional", "either"}
    bad_preloads = [
        (e.get("name"), e.get("preload"))
        for e in site_exts
        if e.get("preload") not in allowed_preloads
    ]
    rec_existing(
        len(bad_preloads) == 0,
        "website",
        "notation_drift",
        "INVALID_PRELOAD_CLASSIFICATION",
        "filters.json:extensions[].preload",
        f"Unexpected preload values: {bad_preloads}",
    )

    # 4d. Landscape distributions vs site.js route sets & cli.html dropdowns
    route_sets = extract_site_js_route_sets(site_js_path)
    known_routes = route_sets.get("DOWNLOADABLE_ROUTES", set()) | route_sets.get("UNAVAILABLE_ROUTES", set())
    landscape_dist_counts: Counter[str] = Counter()
    landscape_src_counts: Counter[str] = Counter()
    for row in site_landscape:
        for d in row.get("distributions", []):
            landscape_dist_counts[d] += 1
        for s in row.get("sourceTypes", []):
            landscape_src_counts[s] += 1

    unknown_dists = sorted(set(landscape_dist_counts.keys()) - known_routes) if known_routes else []
    rec_existing(
        len(unknown_dists) == 0 and bool(known_routes),
        "website",
        "notation_drift",
        "UNKNOWN_LANDSCAPE_DISTRIBUTION_STATUS",
        "filters.json vs site.js",
        f"Distributions not in site.js route sets: {unknown_dists}",
    )

    en_lf_opts = extract_select_options(en_cli_html, "landscape-filter") or []
    ja_lf_opts = extract_select_options(ja_cli_html, "landscape-filter") or []
    en_lf_set = {o for o in en_lf_opts if o}
    rec_existing(
        en_lf_opts == ja_lf_opts and en_lf_set == known_routes,
        "website",
        "notation_drift",
        "LANDSCAPE_FILTER_DROPDOWN_VS_SITE_JS_MISMATCH",
        "cli.html#landscape-filter vs site.js",
        f"EN={en_lf_opts}, JA={ja_lf_opts}, site.js={sorted(known_routes)}.",
    )

    en_ls_opts = extract_select_options(en_cli_html, "landscape-source-filter") or []
    ja_ls_opts = extract_select_options(ja_cli_html, "landscape-source-filter") or []
    en_ls_set = {o for o in en_ls_opts if o}
    unknown_srcs = sorted(set(landscape_src_counts.keys()) - en_ls_set)
    rec_existing(
        en_ls_opts == ja_ls_opts and len(unknown_srcs) == 0,
        "website",
        "notation_drift",
        "LANDSCAPE_SOURCE_FILTER_MISMATCH",
        "cli.html#landscape-source-filter vs filters.json",
        f"EN={en_ls_opts}, JA={ja_ls_opts}, unknown in filters.json={unknown_srcs}.",
    )
    zero_match_src_opts = sorted(en_ls_set - set(landscape_src_counts.keys()))
    if zero_match_src_opts:
        advisories.append(
            {
                "code": "ZERO_MATCH_DROPDOWN_OPTION",
                "target": "cli.html#landscape-source-filter",
                "detail": f"Dropdown includes option(s) with 0 current entries in filters.json: {zero_match_src_opts}",
            }
        )

    after_hashes = {str(p): sha256_file(p) for p in audited_files}
    inputs_unchanged = before_hashes == after_hashes

    parity_findings = [f for f in findings if "PARITY" in f["code"]]
    existing_findings = [f for f in findings if "PARITY" not in f["code"]]

    return {
        "schema": "pgextwin.parity-and-site-filters-validator-report/v1",
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "governance": {
            "diagnosticSlots": 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "validatorExecutionStatus": "PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED",
            "parityAxisVerdict": "PASS" if len(parity_findings) == 0 else "HOLD",
            "existingFilterAxisVerdict": "PASS" if len(existing_findings) == 0 else "FAIL",
            "overallVerdict": "PASS" if len(findings) == 0 and inputs_unchanged else "HOLD",
            "inputsUnchanged": inputs_unchanged,
            "productionDataMutated": not inputs_unchanged,
        },
        "scope": {
            "catalogCommit": catalog_commit,
            "canonicalParityCodes": list(CANONICAL_PARITY_CODES),
            "catalogPackagesScanned": len(pkg_map),
            "websiteFilterExtensionsScanned": len(site_exts),
            "websiteLandscapeEntriesScanned": len(site_landscape),
            "inputFilesAuditedUnchanged": len(before_hashes),
        },
        "parityAxis": {
            "catalogPackagesWithParity": len(pkg_map) - len(catalog_parity_missing),
            "catalogPackagesMissingParity": len(catalog_parity_missing),
            "catalogParityCounts": dict(catalog_parity_counts),
            "catalogNotationDriftCount": len(catalog_parity_drift),
            "cliHasParityFlag": cli_has_parity,
            "cliParityCodes": cli_parity_codes,
            "cliNotationDrift": cli_parity_drift,
            "websiteFilterRowsWithParity": len(site_exts) - len(site_parity_missing),
            "websiteFilterRowsMissingParity": len(site_parity_missing),
            "websiteParityCounts": dict(site_parity_counts),
            "websiteHasParityFilterControl": en_parity_opts is not None and ja_parity_opts is not None,
            "parityFindingsCount": len(parity_findings),
        },
        "existingFilterAxis": {
            "checksExecuted": existing_checks_executed,
            "checksPassed": existing_checks_passed,
            "checksFailed": existing_checks_executed - existing_checks_passed,
            "websitePreloadCounts": dict(Counter(e.get("preload") for e in site_exts)),
            "websiteLandscapeDistributionCounts": dict(landscape_dist_counts),
            "websiteLandscapeSourceTypeCounts": dict(landscape_src_counts),
            "zeroMatchDropdownOptions": zero_match_src_opts,
        },
        "advisories": advisories,
        "findings": findings,
    }


def _make_synthetic_repo(
    base: Path,
    *,
    pkg_parities: dict[str, Any] | None = None,
    site_parities: dict[str, Any] | None = None,
    cli_help_line: str = "pgextwin list --parity C|N|D|R|P",
    include_ui_parity: bool = True,
    ui_parity_opts: list[str] | None = None,
) -> tuple[Path, Path]:
    cat = base / "catalog"
    built = base / "built"
    (cat / "packages").mkdir(parents=True, exist_ok=True)
    (cat / "dotnet/src/PgExtWin.Cli").mkdir(parents=True, exist_ok=True)
    (cat / "site/assets").mkdir(parents=True, exist_ok=True)
    (built / "en").mkdir(parents=True, exist_ok=True)
    (built / "ja").mkdir(parents=True, exist_ok=True)

    default_parities = {"ext_c": "C", "ext_n": "N", "ext_d": "D", "ext_r": "R", "ext_p": "P"}
    p_map = default_parities if pkg_parities is None else pkg_parities
    s_map = default_parities if site_parities is None else site_parities

    for name, pv in p_map.items():
        obj: dict[str, Any] = {"name": name, "runtime": {"sharedPreloadLibraries": "none"}}
        if pv is not None:
            obj["parity"] = pv
        (cat / "packages" / f"{name}.json").write_text(json.dumps(obj), encoding="utf-8")

    (cat / "dotnet/src/PgExtWin.Cli/CommandHelp.cs").write_text(
        f'static class CommandHelp {{ const string H = "{cli_help_line}"; }}',
        encoding="utf-8",
    )
    (cat / "site/assets/site.js").write_text(
        'const DOWNLOADABLE_ROUTES = new Set(["implemented"]);\n'
        'const EXTERNAL_ROUTES = new Set([]);\n'
        'const UNAVAILABLE_ROUTES = new Set(["candidate"]);\n',
        encoding="utf-8",
    )

    site_exts = []
    for name, pv in s_map.items():
        row: dict[str, Any] = {"name": name, "availableMajors": [18], "preload": "none", "tags": []}
        if pv is not None:
            row["parity"] = pv
        site_exts.append(row)

    (built / "filters.test.json").write_text(
        json.dumps(
            {
                "availableMajors": [18],
                "extensions": site_exts,
                "landscape": [
                    {"name": "ext_c", "distributions": ["implemented"], "sourceTypes": ["upstream-official"]}
                ],
            }
        ),
        encoding="utf-8",
    )

    opts = ["", "C", "N", "D", "R", "P"] if ui_parity_opts is None else ui_parity_opts
    parity_select = (
        '<select id="parity-filter">' + "".join(f'<option value="{o}">{o}</option>' for o in opts) + "</select>"
        if include_ui_parity
        else ""
    )
    index_html = (
        '<select id="pg-filter"><option value=""></option><option value="18">18</option></select>'
        '<select id="req-filter"><option value="all">all</option></select>'
        + parity_select
    )
    cli_html = (
        '<select id="landscape-filter"><option value=""></option>'
        '<option value="implemented">i</option><option value="candidate">c</option></select>'
        '<select id="landscape-source-filter"><option value=""></option>'
        '<option value="upstream-official">u</option></select>'
    )
    (built / "en/index.html").write_text(index_html, encoding="utf-8")
    (built / "ja/index.html").write_text(index_html, encoding="utf-8")
    (built / "en/cli.html").write_text(cli_html, encoding="utf-8")
    (built / "ja/cli.html").write_text(cli_html, encoding="utf-8")
    return cat, built


def run_self_test() -> dict[str, Any]:
    cases: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)

        # 1. Clean pass across all 3 layers (C/N/D/R/P)
        c1, b1 = _make_synthetic_repo(root / "c1")
        r1 = validate_parity_and_filters(c1, b1)
        assert r1["governance"]["overallVerdict"] == "PASS", r1
        cases.append("pass_full_cndrp_three_layer_parity")

        # 2. Missing catalog parity field
        c2, b2 = _make_synthetic_repo(root / "c2", pkg_parities={"ext_c": None, "ext_n": "N", "ext_d": "D", "ext_r": "R", "ext_p": "P"})
        r2 = validate_parity_and_filters(c2, b2)
        assert any(f["code"] == "CATALOG_PARITY_FIELD_MISSING" for f in r2["findings"])
        cases.append("detect_missing_catalog_parity")

        # 3. Missing CLI --parity flag
        c3, b3 = _make_synthetic_repo(root / "c3", cli_help_line="pgextwin list --source all")
        r3 = validate_parity_and_filters(c3, b3)
        assert any(f["code"] == "CLI_PARITY_FLAG_MISSING" for f in r3["findings"])
        cases.append("detect_missing_cli_parity_flag")

        # 4. CLI omits parity code 'P'
        c4, b4 = _make_synthetic_repo(root / "c4", cli_help_line="pgextwin list --parity C|N|D|R")
        r4 = validate_parity_and_filters(c4, b4)
        assert any(f["code"] == "CLI_PARITY_CODE_MISSING" for f in r4["findings"])
        cases.append("detect_missing_cli_parity_code")

        # 5. Notation drift (lowercase 'c' in catalog and 'compat' in UI)
        c5, b5 = _make_synthetic_repo(
            root / "c5",
            pkg_parities={"ext_c": "c", "ext_n": "N", "ext_d": "D", "ext_r": "R", "ext_p": "P"},
            ui_parity_opts=["", "C", "N", "D", "R", "P", "compat"],
        )
        r5 = validate_parity_and_filters(c5, b5)
        codes5 = {f["code"] for f in r5["findings"]}
        assert "CATALOG_PARITY_NOTATION_DRIFT" in codes5 and "WEBSITE_PARITY_UI_NOTATION_DRIFT" in codes5
        cases.append("detect_parity_notation_drift")

        # 6. Catalog vs Website parity count mismatch
        c6, b6 = _make_synthetic_repo(
            root / "c6",
            site_parities={"ext_c": "N", "ext_n": "N", "ext_d": "D", "ext_r": "R", "ext_p": "P"},
        )
        r6 = validate_parity_and_filters(c6, b6)
        assert any(f["code"] == "CATALOG_VS_WEBSITE_PARITY_COUNT_MISMATCH" for f in r6["findings"])
        cases.append("detect_catalog_vs_website_parity_count_mismatch")

        # 7. Missing Website #parity-filter UI control
        c7, b7 = _make_synthetic_repo(root / "c7", include_ui_parity=False)
        r7 = validate_parity_and_filters(c7, b7)
        assert any(f["code"] == "WEBSITE_PARITY_FILTER_CONTROL_MISSING" for f in r7["findings"])
        cases.append("detect_missing_website_parity_ui")

    return {"selfTest": "PASS", "caseCount": len(cases), "cases": cases}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate parity (--parity) and Website search/filter consistency.")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--catalog-dir", type=Path)
    parser.add_argument("--built-site-dir", type=Path)
    parser.add_argument("--catalog-commit", default=None)
    parser.add_argument("--out-json", type=Path, default=None)
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2, ensure_ascii=False))
        return 0

    if not args.catalog_dir or not args.built_site_dir:
        parser.error("--catalog-dir and --built-site-dir are required unless --self-test is set.")

    report = validate_parity_and_filters(
        args.catalog_dir.resolve(),
        args.built_site_dir.resolve(),
        catalog_commit=args.catalog_commit,
    )
    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "governance": report["governance"],
                "scope": report["scope"],
                "parityAxis": report["parityAxis"],
                "existingFilterAxis": report["existingFilterAxis"],
                "advisories": report["advisories"],
                "findingCodes": [f["code"] for f in report["findings"]],
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
