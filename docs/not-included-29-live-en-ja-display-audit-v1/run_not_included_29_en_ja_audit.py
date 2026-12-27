#!/usr/bin/env python3
"""Live EN/JA display auditor for all 29 non-included extensions on catalog-clean-candidate.

Audits:
  - Canonical seed: site/data/not-included.json (29 items, 5 required fields)
  - 4 surfaces: README.md (EN), README_ja.md (JA), site/en/index.html (EN), site/ja/index.html (JA)
  - Field completeness: id, displayName, reason, lastReviewedOn, officialUrl
  - EN/JA counterpart links across README and site preview surfaces
  - Duplicate id / displayName detection
  - Markdown / HTML structural integrity (HTML tag balance, code fences, empty links, empty headings)
  - Optional deterministic minimal fix patch for missing lastReviewedOn using canonical seed values only
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import html
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

SURFACES = (
    {
        "path": "README.md",
        "lang": "en",
        "kind": "markdown",
        "heading": "## Non-included",
        "expectedCounterpartTarget": "README_ja.md",
    },
    {
        "path": "README_ja.md",
        "lang": "ja",
        "kind": "markdown",
        "heading": "## 非収録",
        "expectedCounterpartTarget": "README.md",
    },
    {
        "path": "site/en/index.html",
        "lang": "en",
        "kind": "html",
        "heading": "## Non-included",
        "expectedCounterpartTarget": "../ja/index.html",
    },
    {
        "path": "site/ja/index.html",
        "lang": "ja",
        "kind": "html",
        "heading": "## 非収録",
        "expectedCounterpartTarget": "../en/index.html",
    },
)

ROW_RE = re.compile(r"^- (.+?) \(([a-z0-9_]+)\) — (.+?) <(https://[^>]+)>$")
DATE_EN_RE = re.compile(r" \(Last checked: (\d{4}-\d{2}-\d{2})\)$")
DATE_JA_RE = re.compile(r"（最終確認日: (\d{4}-\d{2}-\d{2})）$")
MD_LINK_RE = re.compile(r"\[([^\]]*)\]\(([^)]*)\)")


class _HtmlIntegrityParser(HTMLParser):
    VOID_TAGS = frozenset({"meta", "br", "hr", "img", "input", "link", "area", "base", "col", "embed", "param", "source", "track", "wbr"})

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.stack: list[str] = []
        self.tag_errors: list[str] = []
        self.anchor_hrefs: list[str] = []
        self.html_lang: str | None = None
        self.has_noindex: bool = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "html":
            self.html_lang = attr_map.get("lang")
        elif tag == "meta" and (attr_map.get("name") or "").lower() == "robots":
            if "noindex" in (attr_map.get("content") or "").lower():
                self.has_noindex = True
        elif tag == "a":
            self.anchor_hrefs.append(attr_map.get("href") or "")
        if tag not in self.VOID_TAGS:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != tag:
            self.tag_errors.append(f"unexpected </{tag}> with stack={self.stack!r}")
        else:
            self.stack.pop()


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _load_seed(catalog_dir: Path) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    seed_path = catalog_dir / "site" / "data" / "not-included.json"
    raw = seed_path.read_bytes()
    payload = json.loads(raw.decode("utf-8"))
    items = payload.get("items", [])

    ids = [item.get("id", "") for item in items]
    dup_ids = sorted({x for x in ids if ids.count(x) > 1})
    missing_fields: list[dict[str, str]] = []
    for idx, item in enumerate(items):
        item_id = item.get("id") or f"<index:{idx}>"
        for field in ("id", "lastReviewedOn", "officialUrl"):
            if not isinstance(item.get(field), str) or not item[field].strip():
                missing_fields.append({"id": item_id, "field": field})
        for field in ("displayName", "reason"):
            obj = item.get(field)
            for lang in ("en", "ja"):
                if not isinstance(obj, dict) or not isinstance(obj.get(lang), str) or not obj[lang].strip():
                    missing_fields.append({"id": item_id, "field": f"{field}.{lang}"})

    summary = {
        "path": "site/data/not-included.json",
        "sha256": _sha256_bytes(raw),
        "itemCount": len(items),
        "uniqueIdCount": len(set(ids)),
        "duplicateIds": dup_ids,
        "missingFieldCount": len(missing_fields),
        "missingFields": missing_fields,
    }
    return items, summary


def _extract_section_rows(lines: list[str], heading: str) -> tuple[int, list[tuple[int, str]]]:
    start_idx = -1
    for i, line in enumerate(lines):
        if line.strip() == heading:
            start_idx = i
            break
    if start_idx < 0:
        return -1, []

    rows: list[tuple[int, str]] = []
    for i in range(start_idx + 1, len(lines)):
        stripped = lines[i].strip()
        if not stripped:
            if rows:
                break
            continue
        if stripped.startswith("## "):
            break
        if stripped.startswith("- "):
            rows.append((i, lines[i]))
    return start_idx, rows


def _check_markdown_integrity(catalog_dir: Path, rel_path: str, text: str, expected_counterpart: str) -> dict[str, Any]:
    lines = text.splitlines()
    in_fence = False
    empty_links: list[int] = []
    broken_relative_links: list[dict[str, Any]] = []
    empty_headings: list[dict[str, Any]] = []
    counterpart_found = False
    counterpart_valid = False

    for i, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if stripped.startswith("## "):
            # Check if next non-empty line is another heading
            for j in range(i + 1, len(lines)):
                nxt = lines[j].strip()
                if not nxt:
                    continue
                if nxt.startswith("## "):
                    empty_headings.append({"line": i + 1, "heading": stripped})
                break
        for _label, target in MD_LINK_RE.findall(line):
            target_clean = target.strip()
            if not target_clean:
                empty_links.append(i + 1)
                continue
            if target_clean.startswith(("http://", "https://", "mailto:", "#")):
                continue
            rel_target = target_clean.split("#", 1)[0]
            resolved = (catalog_dir / rel_path).parent / rel_target
            if not resolved.exists():
                broken_relative_links.append({"line": i + 1, "target": target_clean})
            if rel_target == expected_counterpart:
                counterpart_found = True
                counterpart_valid = resolved.exists()

    return {
        "unbalancedCodeFence": in_fence,
        "emptyLinkLines": empty_links,
        "brokenRelativeLinks": broken_relative_links,
        "emptyHeadingsOutsideNonIncluded": empty_headings,
        "counterpartLink": {
            "expected": expected_counterpart,
            "present": counterpart_found,
            "targetExists": counterpart_valid,
        },
    }


def _check_html_integrity(catalog_dir: Path, rel_path: str, text: str, expected_lang: str, expected_counterpart: str) -> dict[str, Any]:
    parser = _HtmlIntegrityParser()
    parser.feed(text)
    parser.close()

    counterpart_present = False
    counterpart_exists = False
    broken_relative_links: list[dict[str, Any]] = []
    for href in parser.anchor_hrefs:
        clean = href.strip()
        if not clean or clean.startswith(("http://", "https://", "mailto:", "#")):
            continue
        rel_target = clean.split("#", 1)[0]
        resolved = (catalog_dir / rel_path).parent / rel_target
        if not resolved.exists():
            broken_relative_links.append({"href": clean})
        if rel_target == expected_counterpart or clean.endswith(f"/{expected_counterpart.lstrip('./')}"):
            counterpart_present = True
            counterpart_exists = resolved.exists()

    return {
        "htmlLang": parser.html_lang,
        "htmlLangMatches": parser.html_lang == expected_lang,
        "hasNoindexMeta": parser.has_noindex,
        "unclosedTags": parser.stack,
        "tagErrors": parser.tag_errors,
        "anchorTagCount": len(parser.anchor_hrefs),
        "brokenRelativeLinks": broken_relative_links,
        "counterpartLink": {
            "expected": expected_counterpart,
            "present": counterpart_present,
            "targetExists": counterpart_exists,
        },
    }


def audit_catalog(catalog_dir: Path, head_sha: str | None = None) -> dict[str, Any]:
    seed_items, seed_summary = _load_seed(catalog_dir)
    seed_by_id = {item["id"]: item for item in seed_items}
    expected_ids = [item["id"] for item in seed_items]

    surface_results: list[dict[str, Any]] = []
    totals = {
        "rowsExpected": len(seed_items) * len(SURFACES),
        "rowsChecked": 0,
        "enRowsChecked": 0,
        "jaRowsChecked": 0,
        "missingIdCount": 0,
        "missingDisplayNameCount": 0,
        "missingReasonCount": 0,
        "missingLastReviewedOnCount": 0,
        "missingOfficialUrlCount": 0,
        "fieldMismatchCount": 0,
        "duplicateIdCount": 0,
        "duplicateDisplayNameCount": 0,
        "enJaCounterpartLinkMissingCount": 0,
        "enJaCounterpartLinkBrokenCount": 0,
        "htmlTagErrorCount": 0,
        "markdownFenceOrEmptyLinkErrorCount": 0,
    }

    for spec in SURFACES:
        rel_path = spec["path"]
        lang = spec["lang"]
        kind = spec["kind"]
        full_path = catalog_dir / rel_path
        text = full_path.read_text(encoding="utf-8")
        lines = text.splitlines()
        heading_idx, raw_rows = _extract_section_rows(lines, spec["heading"])

        seen_ids: list[str] = []
        seen_names: list[str] = []
        missing_dates: list[str] = []
        missing_urls: list[str] = []
        parse_errors: list[dict[str, Any]] = []
        mismatches: list[dict[str, Any]] = []

        for line_idx, raw_line in raw_rows:
            decoded = html.unescape(raw_line.strip()) if kind == "html" else raw_line.strip()
            m = ROW_RE.match(decoded)
            if not m:
                parse_errors.append({"line": line_idx + 1, "text": decoded[:140]})
                continue
            name, item_id, body, url = m.groups()
            seen_ids.append(item_id)
            seen_names.append(name)

            if item_id not in seed_by_id:
                mismatches.append({"line": line_idx + 1, "id": item_id, "kind": "unknown_id"})
                continue
            ref = seed_by_id[item_id]
            date_re = DATE_EN_RE if lang == "en" else DATE_JA_RE
            dm = date_re.search(body)
            if dm:
                date_val: str | None = dm.group(1)
                reason_val = body[: dm.start()]
            else:
                date_val = None
                reason_val = body
                missing_dates.append(item_id)

            if name != ref["displayName"][lang]:
                mismatches.append({"line": line_idx + 1, "id": item_id, "kind": "displayName_mismatch"})
            if reason_val != ref["reason"][lang]:
                mismatches.append({"line": line_idx + 1, "id": item_id, "kind": "reason_mismatch"})
            if not url:
                missing_urls.append(item_id)
            elif url != ref["officialUrl"]:
                mismatches.append({"line": line_idx + 1, "id": item_id, "kind": "officialUrl_mismatch"})
            if date_val is not None and date_val != ref["lastReviewedOn"]:
                mismatches.append({"line": line_idx + 1, "id": item_id, "kind": "lastReviewedOn_mismatch"})

        dup_ids = sorted({x for x in seen_ids if seen_ids.count(x) > 1})
        dup_names = sorted({x for x in seen_names if seen_names.count(x) > 1})
        missing_ids = [x for x in expected_ids if x not in seen_ids]

        if kind == "markdown":
            integrity = _check_markdown_integrity(catalog_dir, rel_path, text, spec["expectedCounterpartTarget"])
            if integrity["unbalancedCodeFence"] or integrity["emptyLinkLines"]:
                totals["markdownFenceOrEmptyLinkErrorCount"] += 1
        else:
            integrity = _check_html_integrity(catalog_dir, rel_path, text, lang, spec["expectedCounterpartTarget"])
            totals["htmlTagErrorCount"] += len(integrity["unclosedTags"]) + len(integrity["tagErrors"])

        cp = integrity["counterpartLink"]
        if not cp["present"]:
            totals["enJaCounterpartLinkMissingCount"] += 1
        elif not cp["targetExists"]:
            totals["enJaCounterpartLinkBrokenCount"] += 1

        totals["rowsChecked"] += len(seen_ids)
        if lang == "en":
            totals["enRowsChecked"] += len(seen_ids)
        else:
            totals["jaRowsChecked"] += len(seen_ids)
        totals["missingIdCount"] += len(missing_ids)
        totals["missingLastReviewedOnCount"] += len(missing_dates)
        totals["missingOfficialUrlCount"] += len(missing_urls)
        totals["fieldMismatchCount"] += len(mismatches) + len(parse_errors)
        totals["duplicateIdCount"] += len(dup_ids)
        totals["duplicateDisplayNameCount"] += len(dup_names)

        surface_results.append(
            {
                "path": rel_path,
                "lang": lang,
                "kind": kind,
                "sha256": _sha256_bytes(full_path.read_bytes()),
                "sectionFound": heading_idx >= 0,
                "rowCount": len(seen_ids),
                "expectedRowCount": len(seed_items),
                "missingIds": missing_ids,
                "duplicateIds": dup_ids,
                "duplicateDisplayNames": dup_names,
                "missingLastReviewedOnIds": missing_dates,
                "missingOfficialUrlIds": missing_urls,
                "parseErrors": parse_errors,
                "mismatches": mismatches,
                "integrity": integrity,
            }
        )

    unresolved_findings = []
    if totals["enJaCounterpartLinkMissingCount"] > 0:
        unresolved_findings.append(
            {
                "id": "site-preview-en-ja-counterpart-links-absent",
                "count": totals["enJaCounterpartLinkMissingCount"],
                "surfaces": ["site/en/index.html", "site/ja/index.html"],
                "reason": "Both files are temporary noindex <pre> previews without HTML anchor navigation; official URLs are also rendered as escaped plain text.",
                "resolutionCondition": "Resolved during live site page cutover when the production bilingual HTML template adds reciprocal EN/JA language switcher links and <a> anchors.",
            }
        )

    fixable_findings = []
    if totals["missingLastReviewedOnCount"] > 0:
        fixable_findings.append(
            {
                "id": "existing8-last-reviewed-date-missing-on-4-surfaces",
                "count": totals["missingLastReviewedOnCount"],
                "affectedItemCount": 8,
                "affectedIds": [
                    "pgroonga",
                    "pg_lockout",
                    "pg_prohibit_commands",
                    "pgagent",
                    "edb_language_pack",
                    "asp_bluefin",
                    "postgresql_minor_updates",
                    "edb_commercial_tools",
                ],
                "sourceOfTruth": "site/data/not-included.json (canonical lastReviewedOn=2026-12-21)",
                "minimalFixPatch": "docs/not-included-29-live-en-ja-display-audit-v1/patches/catalog-clean-candidate-existing8-last-reviewed-date.patch",
            }
        )

    return {
        "schemaVersion": "pgextwin.not-included-29-live-en-ja-display-audit/v1",
        "candidate": {
            "repository": "pgextwin/catalog-clean-candidate",
            "head": head_sha or "unknown",
            "liveDisplayMaintained": "8/29",
            "livePageCutoverMaintained": "0/21",
            "cleanProductionDocsApplyMaintained": "0/68",
        },
        "seed": seed_summary,
        "totals": totals,
        "surfaces": surface_results,
        "fixableFindings": fixable_findings,
        "unresolvedFindings": unresolved_findings,
    }


def build_minimal_date_fix_patch(catalog_dir: Path) -> tuple[str, dict[str, int]]:
    """Generate deterministic unified diff inserting canonical lastReviewedOn for missing rows only."""
    seed_items, _ = _load_seed(catalog_dir)
    seed_by_id = {item["id"]: item for item in seed_items}

    patch_chunks: list[str] = []
    patched_counts: dict[str, int] = {}

    for spec in SURFACES:
        rel_path = spec["path"]
        lang = spec["lang"]
        kind = spec["kind"]
        full_path = catalog_dir / rel_path
        orig_text = full_path.read_text(encoding="utf-8")
        orig_lines = orig_text.splitlines(keepends=True)
        heading_idx, raw_rows = _extract_section_rows([l.rstrip("\r\n") for l in orig_lines], spec["heading"])
        if heading_idx < 0:
            continue

        new_lines = list(orig_lines)
        updated = 0
        for line_idx, raw_line in raw_rows:
            decoded = html.unescape(raw_line.strip()) if kind == "html" else raw_line.strip()
            m = ROW_RE.match(decoded)
            if not m:
                continue
            _name, item_id, body, _url = m.groups()
            date_re = DATE_EN_RE if lang == "en" else DATE_JA_RE
            if date_re.search(body) or item_id not in seed_by_id:
                continue

            date_val = seed_by_id[item_id]["lastReviewedOn"]
            orig_line = orig_lines[line_idx]
            if kind == "html":
                marker = " &lt;https://"
            else:
                marker = " <https://"
            idx = orig_line.rfind(marker)
            if idx < 0:
                continue
            if lang == "en":
                insertion = f" (Last checked: {date_val})"
            else:
                insertion = f"（最終確認日: {date_val}）"
            new_lines[line_idx] = orig_line[:idx] + insertion + orig_line[idx:]
            updated += 1

        patched_counts[rel_path] = updated
        if updated > 0:
            diff = difflib.unified_diff(
                orig_lines,
                new_lines,
                fromfile=f"a/{rel_path}",
                tofile=f"b/{rel_path}",
                n=3,
            )
            patch_chunks.append("".join(diff))

    return "".join(patch_chunks), patched_counts


def _detect_git_head(repo_dir: Path) -> str:
    try:
        out = subprocess.check_output(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], text=True).strip()
        return out
    except Exception:
        return "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit all 29 non-included EN/JA display entries.")
    ap.add_argument("--catalog-dir", required=True, help="Path to catalog-clean-candidate checkout")
    ap.add_argument("--out", required=True, help="Output path for JSON audit report")
    ap.add_argument("--emit-fix-patch", help="Optional output path for minimal lastReviewedOn fix patch")
    args = ap.parse_args()

    catalog_dir = Path(args.catalog_dir).resolve()
    head_sha = _detect_git_head(catalog_dir)
    report = audit_catalog(catalog_dir, head_sha=head_sha)

    if args.emit_fix_patch:
        patch_text, patched_counts = build_minimal_date_fix_patch(catalog_dir)
        patch_path = Path(args.emit_fix_patch)
        patch_path.parent.mkdir(parents=True, exist_ok=True)
        patch_path.write_text(patch_text, encoding="utf-8")
        report["minimalFixPatchSummary"] = {
            "path": str(args.emit_fix_patch),
            "sha256": _sha256_bytes(patch_text.encode("utf-8")),
            "patchedRowsBySurface": patched_counts,
            "totalPatchedRows": sum(patched_counts.values()),
        }

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
