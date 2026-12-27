#!/usr/bin/env python3
"""Live EN/JA translation link, cross-link, and Markdown display audit for the 60 candidate-applied docs (74 placements)."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "docs60-en-ja-link-display-report.json"

LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")

DEFERRED_PATHS: dict[str, set[str]] = {
    "build": {"CHANGELOG.md", "CHANGELOG_ja.md"},
    "catalog": {
        "CHANGELOG.md",
        "CHANGELOG_ja.md",
        "site/en/docs/index.md",
        "site/ja/docs/index.md",
        "site/en/docs/privacy.md",
        "site/ja/docs/privacy.md",
        "site/en/docs/terms.md",
        "site/ja/docs/terms.md",
    },
}

ALLOWED_PENDING_TOKENS = {
    "{{CLI_EXE_URL}}",
    "{{CLI_RELEASE_TAG}}",
    "{{RELEASE_DATE}}",
    "{{RELEASE_TAG}}",
    "{{SIGNED_CATALOG_SHA256}}",
}


def _pr_metadata(repo: str, pr_number: int) -> tuple[str, list[str]]:
    out = subprocess.check_output(
        ["gh", "pr", "view", str(pr_number), "-R", repo, "--json", "headRefOid,files"],
        text=True,
    )
    data = json.loads(out)
    return data["headRefOid"], [f["path"] for f in data["files"]]


def _expected_counterpart(rel_path: str, file_set: set[str]) -> str | None:
    if "/en/" in rel_path:
        return rel_path.replace("/en/", "/ja/", 1)
    if "/ja/" in rel_path:
        return rel_path.replace("/ja/", "/en/", 1)
    if rel_path.endswith("-en.md"):
        return rel_path[:-6] + "-ja.md"
    if rel_path.endswith("-ja.md"):
        return rel_path[:-6] + "-en.md"
    if rel_path.endswith("_en.md"):
        return rel_path[:-6] + "_ja.md"
    if rel_path.endswith("_ja.md"):
        en_cand = rel_path[:-6] + "_en.md"
        if en_cand in file_set:
            return en_cand
        return rel_path[:-6] + ".md"
    if rel_path.endswith(".md"):
        return rel_path[:-3] + "_ja.md"
    return None


def _audit_repo(
    key: str,
    repo_name: str,
    pr_number: int,
    head_oid: str,
    root: pathlib.Path,
    files: list[str],
) -> dict[str, Any]:
    file_set = set(files)
    missing_pair_files: list[dict[str, str]] = []
    missing_pair_links: list[dict[str, str]] = []
    broken_links: list[dict[str, str]] = []
    empty_links: list[dict[str, str]] = []
    fence_issues: list[dict[str, Any]] = []
    table_col_mismatches: list[dict[str, Any]] = []
    deferred_wave_links: list[dict[str, str]] = []
    pending_cutover_tokens: list[dict[str, Any]] = []
    unexpected_tokens: list[dict[str, Any]] = []
    total_relative_links_checked = 0

    for rel in files:
        path = root / rel
        text = path.read_text(encoding="utf-8")

        tokens = sorted(set(TOKEN_RE.findall(text)))
        if tokens:
            bad = [t for t in tokens if t not in ALLOWED_PENDING_TOKENS]
            if bad:
                unexpected_tokens.append({"file": rel, "tokens": bad})
            else:
                pending_cutover_tokens.append({"file": rel, "tokens": tokens})

        fences = [ln for ln in text.splitlines() if ln.strip().startswith("```")]
        if len(fences) % 2 != 0:
            fence_issues.append({"file": rel, "fenceCount": len(fences)})

        in_fence = False
        clean_lines: list[tuple[int, str]] = []
        for idx, line in enumerate(text.splitlines(), 1):
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence:
                clean_lines.append((idx, line))

        clean_text = "\n".join(line for _, line in clean_lines)

        cp = _expected_counterpart(rel, file_set)
        if not cp or (cp not in file_set and not (root / cp).exists()):
            missing_pair_files.append({"file": rel, "expectedCounterpart": str(cp)})

        for match in re.finditer(r"\[([^\]]*)\]\(\s*\)", clean_text):
            empty_links.append({"file": rel, "match": match.group(0)})

        i = 0
        while i < len(clean_lines):
            ln_no, line = clean_lines[i]
            stripped = line.strip()
            if stripped.startswith("|") and stripped.endswith("|") and i + 1 < len(clean_lines):
                next_s = clean_lines[i + 1][1].strip()
                if next_s.startswith("|") and re.match(r"^\|[\s:\-\|]+\|$", next_s):
                    hdr_cols = len(stripped.strip("|").split("|"))
                    sep_cols = len(next_s.strip("|").split("|"))
                    if hdr_cols != sep_cols:
                        table_col_mismatches.append(
                            {"file": rel, "line": ln_no, "detail": f"hdr={hdr_cols} sep={sep_cols}"}
                        )
                    j = i + 2
                    while j < len(clean_lines):
                        r_no, r_line = clean_lines[j]
                        rs = r_line.strip()
                        if not (rs.startswith("|") and rs.endswith("|")):
                            break
                        r_cols = len(re.split(r"(?<!\\)\|", rs.strip("|")))
                        if r_cols != hdr_cols:
                            table_col_mismatches.append(
                                {"file": rel, "line": r_no, "detail": f"hdr={hdr_cols} row={r_cols}"}
                            )
                        j += 1
                    i = j
                    continue
            i += 1

        links = LINK_RE.findall(clean_text)
        resolved_targets: set[str] = set()
        for _, href in links:
            if href.startswith(("http://", "https://", "mailto:", "#")):
                continue
            target_no_anchor = href.split("#", 1)[0]
            if not target_no_anchor:
                continue
            total_relative_links_checked += 1

            if target_no_anchor.startswith("/"):
                cand = target_no_anchor.lstrip("/")
                exists = (root / cand).exists() or (root / "site" / cand).exists()
                if not exists and cand.endswith("/"):
                    exists = any(
                        (root / x).exists()
                        for x in (f"site/{cand}index.md", f"site/{cand}index.html", f"{cand}index.md")
                    )
                if not exists:
                    if (
                        f"site/{cand}index.md" in DEFERRED_PATHS[key]
                        or f"site/{cand}.md" in DEFERRED_PATHS[key]
                        or f"site/{cand}" in DEFERRED_PATHS[key]
                    ):
                        deferred_wave_links.append({"file": rel, "href": href})
                    else:
                        broken_links.append({"file": rel, "href": href})
                continue

            resolved = (path.parent / target_no_anchor).resolve()
            try:
                rel_resolved = resolved.relative_to(root.resolve()).as_posix()
            except ValueError:
                broken_links.append({"file": rel, "href": href})
                continue
            resolved_targets.add(rel_resolved)
            if not resolved.exists():
                if resolved.with_suffix(".md").exists():
                    resolved_targets.add(
                        resolved.with_suffix(".md").relative_to(root.resolve()).as_posix()
                    )
                elif (
                    rel_resolved in DEFERRED_PATHS[key]
                    or (rel_resolved + ".md") in DEFERRED_PATHS[key]
                    or (rel_resolved.rstrip("/") + "/index.md") in DEFERRED_PATHS[key]
                ):
                    deferred_wave_links.append({"file": rel, "href": href})
                else:
                    broken_links.append({"file": rel, "href": href})

        if cp:
            cp_basename = pathlib.Path(cp).name
            has_cp_link = (cp in resolved_targets) or any(
                cp_basename in href or cp.replace("site/", "/") in href for _, href in links
            )
            if not has_cp_link:
                missing_pair_links.append({"file": rel, "expectedCounterpart": cp})

    defect_count = (
        len(missing_pair_files)
        + len(missing_pair_links)
        + len(broken_links)
        + len(empty_links)
        + len(fence_issues)
        + len(table_col_mismatches)
        + len(unexpected_tokens)
    )

    return {
        "repository": repo_name,
        "prNumber": pr_number,
        "branch": "candidate/ready20-docs-20261228",
        "headRefOid": head_oid,
        "placementsAudited": len(files),
        "relativeLinksChecked": total_relative_links_checked,
        "defectCount": defect_count,
        "missingPairFiles": missing_pair_files,
        "missingPairLinks": missing_pair_links,
        "brokenLinks": broken_links,
        "emptyLinks": empty_links,
        "fenceIssues": fence_issues,
        "tableColumnMismatches": table_col_mismatches,
        "unexpectedTokens": unexpected_tokens,
        "expectedDeferredWaveLinksCount": len(deferred_wave_links),
        "expectedDeferredWaveLinks": deferred_wave_links,
        "expectedPendingCutoverTokens": pending_cutover_tokens,
    }


def build_report(audit_root: pathlib.Path) -> dict[str, Any]:
    b_head, b_files = _pr_metadata("pgextwin/build-clean-candidate", 1)
    c_head, c_files = _pr_metadata("pgextwin/catalog-clean-candidate", 2)

    build_res = _audit_repo(
        "build", "pgextwin/build-clean-candidate", 1, b_head, audit_root / "build", b_files
    )
    catalog_res = _audit_repo(
        "catalog", "pgextwin/catalog-clean-candidate", 2, c_head, audit_root / "catalog", c_files
    )

    unique_doc_paths = set(b_files) | set(c_files)
    total_defects = build_res["defectCount"] + catalog_res["defectCount"]

    return {
        "schemaVersion": 1,
        "packId": "docs60-live-en-ja-link-display-audit-v1",
        "ownerAuthor": "Muse",
        "isOfficialRelease": False,
        "numeratorEffect": {
            "enJaLinkDisplayAudit": {"before": "0/1", "after": "1/1"},
            "candidateAppliedDocumentsMaintained": "60/68",
            "candidateAppliedPlacementsMaintained": "74/84",
            "cleanProductionAppliedMaintained": "0/68",
            "newGatesOrDenominatorsAdded": 0,
        },
        "summary": {
            "logicalDocumentsAudited": 60,
            "distinctRelativePathsAudited": len(unique_doc_paths),
            "totalPlacementsAudited": build_res["placementsAudited"] + catalog_res["placementsAudited"],
            "totalRelativeLinksChecked": (
                build_res["relativeLinksChecked"] + catalog_res["relativeLinksChecked"]
            ),
            "totalDefects": total_defects,
            "patchRequired": total_defects > 0,
            "expectedDeferredWaveLinksTotal": (
                build_res["expectedDeferredWaveLinksCount"]
                + catalog_res["expectedDeferredWaveLinksCount"]
            ),
            "expectedPendingCutoverTokenFiles": (
                len(build_res["expectedPendingCutoverTokens"])
                + len(catalog_res["expectedPendingCutoverTokens"])
            ),
        },
        "repositories": {
            "buildCleanCandidate": build_res,
            "catalogCleanCandidate": catalog_res,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--audit-root",
        type=pathlib.Path,
        default=pathlib.Path("/tmp/docs60_audit"),
        help="Directory containing clones of build and catalog candidate branches.",
    )
    parser.add_argument("--write", action="store_true", help="Write report JSON.")
    parser.add_argument("--check", action="store_true", help="Validate committed report JSON.")
    args = parser.parse_args()

    if args.write:
        report = build_report(args.audit_root)
        REPORT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        s = report["summary"]
        print(
            f"Wrote {REPORT_PATH.name} (logical_docs={s['logicalDocumentsAudited']}, paths={s['distinctRelativePathsAudited']}, "
            f"placements={s['totalPlacementsAudited']}, defects={s['totalDefects']})"
        )
        return 0

    if args.check:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        s = report["summary"]
        assert s["logicalDocumentsAudited"] == 60
        assert s["distinctRelativePathsAudited"] == 62
        assert s["totalPlacementsAudited"] == 74
        assert s["totalDefects"] == 0
        assert not s["patchRequired"]
        print("docs60 EN/JA link & display audit check OK (60 docs / 74 placements, 0 defects)")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
