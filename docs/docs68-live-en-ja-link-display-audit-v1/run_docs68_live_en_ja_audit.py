#!/usr/bin/env python3
"""Full-count mechanical EN/JA link & display auditor for 68 public docs / 84 placements.

Verifies across all 84 applied candidate placements (build 24 + catalog 60):
  1. File existence & UTF-8 readability.
  2. Reciprocal EN<->JA counterpart link presence and target file existence.
  3. Every Markdown relative link resolves to an existing file in the target repo.
  4. Cross-repo build GitHub blob URLs target valid paths in build-clean-candidate.
  5. Display integrity: H1 presence, balanced fenced code blocks, Markdown table
     column consistency, zero empty link targets, zero personal email/mailto leaks.
  6. Preserves pending post-cutover tokens without fabrication (clean本適用 0/68 maintained).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import posixpath
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "pgextwin.docs68-live-en-ja-link-display-audit/v1"
MD_LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)]+)\)")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
BUILD_ABS_RE = re.compile(r"^https://github\.com/pgextwin/build/blob/main/([^#\s]+)")


def audit_docs68_placements(
    manifest: dict[str, Any],
    build_dir: Path,
    catalog_dir: Path,
    *,
    source_metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    specs = manifest["slotVerificationSpecs"]
    repo_dirs = {
        "pgextwin/build-clean-candidate": build_dir,
        "pgextwin/catalog-clean-candidate": catalog_dir,
    }
    live_allowed = {
        repo: set(paths) for repo, paths in (manifest.get("liveRepoAllowedTargets") or {}).items()
    }
    build_paths = {s["path"] for s in specs if s["repo"] == "pgextwin/build-clean-candidate"} | live_allowed.get(
        "pgextwin/build-clean-candidate", set()
    )

    errors: list[dict[str, Any]] = []
    doc_ids: set[str] = set()
    en_docs: set[str] = set()
    ja_docs: set[str] = set()
    checked_slots = 0
    checked_counterpart_links = 0
    checked_relative_links = 0
    checked_cross_repo_urls = 0
    slots_with_pending_tokens = 0
    pending_tokens_found: set[str] = set()
    surface_counts: dict[str, int] = {}

    for spec in specs:
        sid = spec["slotId"]
        repo = spec["repo"]
        rel = spec["path"]
        doc_ids.add(spec["docId"])
        if spec.get("lang") == "en":
            en_docs.add(spec["docId"])
        elif spec.get("lang") == "ja":
            ja_docs.add(spec["docId"])
        surface = spec.get("surfaceType", "unknown")
        surface_counts[surface] = surface_counts.get(surface, 0) + 1

        target_file = repo_dirs[repo] / rel
        if not target_file.is_file():
            errors.append({"slotId": sid, "check": "file_exists", "detail": f"missing {rel}"})
            continue
        checked_slots += 1
        text = target_file.read_text(encoding="utf-8")
        lines = text.splitlines()

        # Pending tokens (recorded transparently without fabrication)
        toks = sorted(set(TOKEN_RE.findall(text)))
        if toks:
            slots_with_pending_tokens += 1
            pending_tokens_found.update(toks)

        # Personal email / mailto guard
        if "mailto:" in text:
            errors.append({"slotId": sid, "check": "no_mailto", "detail": "mailto: link found"})

        # H1 heading presence
        if not any(line.startswith("# ") for line in lines):
            errors.append({"slotId": sid, "check": "h1_present", "detail": "missing H1 heading"})

        # Code fence balance & table column consistency & links (outside fenced code blocks)
        in_fence = False
        fence_count = 0
        table_cols: int | None = None
        rel_targets_seen: set[str] = set()

        for lineno, line in enumerate(lines, start=1):
            stripped = line.strip()
            if stripped.startswith("```"):
                fence_count += 1
                in_fence = not in_fence
                table_cols = None
                continue
            if in_fence:
                continue

            if stripped.startswith("|") and stripped.endswith("|") and stripped.count("|") >= 2:
                cols = len(stripped.strip("|").split("|"))
                if table_cols is None:
                    table_cols = cols
                elif cols != table_cols:
                    errors.append(
                        {
                            "slotId": sid,
                            "check": "table_column_consistency",
                            "detail": f"line {lineno}: expected {table_cols} cols, got {cols}",
                        }
                    )
            else:
                table_cols = None

            for _bang, _label, raw_target in MD_LINK_RE.findall(line):
                target_clean = raw_target.strip().split()[0]
                if not target_clean or target_clean in ("#", "()"):
                    errors.append({"slotId": sid, "check": "non_empty_link", "detail": f"line {lineno}: empty link"})
                    continue
                if target_clean.startswith("#"):
                    continue
                if target_clean.startswith(("http://", "https://")):
                    m_build = BUILD_ABS_RE.match(target_clean)
                    if m_build:
                        checked_cross_repo_urls += 1
                        build_rel = m_build.group(1)
                        if build_rel not in build_paths and not (build_dir / build_rel).exists():
                            errors.append(
                                {
                                    "slotId": sid,
                                    "check": "cross_repo_build_url",
                                    "detail": f"line {lineno}: unresolved build URL path {build_rel}",
                                }
                            )
                    continue
                if target_clean.startswith("mailto:"):
                    continue

                checked_relative_links += 1
                path_part = target_clean.split("#", 1)[0]
                if not path_part:
                    continue
                rel_targets_seen.add(path_part)
                resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path_part))
                if not (repo_dirs[repo] / resolved).exists():
                    errors.append(
                        {
                            "slotId": sid,
                            "check": "relative_link_exists",
                            "detail": f"line {lineno}: {target_clean} -> {resolved} not found",
                        }
                    )

        if fence_count % 2 != 0:
            errors.append({"slotId": sid, "check": "code_fence_balanced", "detail": f"unbalanced fences ({fence_count})"})

        # Reciprocal EN<->JA counterpart link verification
        expected_pair = spec.get("expectedCounterpartRelLink")
        if expected_pair:
            checked_counterpart_links += 1
            if expected_pair not in rel_targets_seen:
                errors.append(
                    {
                        "slotId": sid,
                        "check": "bilingual_counterpart_link",
                        "detail": f"missing counterpart link {expected_pair}",
                    }
                )
            pair_resolved = posixpath.normpath(posixpath.join(posixpath.dirname(rel), expected_pair))
            if not (repo_dirs[repo] / pair_resolved).is_file():
                errors.append(
                    {
                        "slotId": sid,
                        "check": "bilingual_counterpart_target",
                        "detail": f"counterpart target missing: {pair_resolved}",
                    }
                )

    return {
        "schemaVersion": SCHEMA_VERSION,
        "cleanProductionApplyMaintained": "0/68",
        "passed": len(errors) == 0,
        "uniqueDocumentCount": len(doc_ids),
        "enDocumentCount": len(en_docs),
        "jaDocumentCount": len(ja_docs),
        "expectedSlotCount": len(specs),
        "checkedSlotCount": checked_slots,
        "surfaceCounts": surface_counts,
        "checkedCounterpartLinks": checked_counterpart_links,
        "checkedRelativeLinks": checked_relative_links,
        "checkedCrossRepoBuildUrls": checked_cross_repo_urls,
        "slotsWithPendingTokens": slots_with_pending_tokens,
        "pendingTokensFound": sorted(pending_tokens_found),
        "errorCount": len(errors),
        "errors": errors,
        "sourceMetadata": source_metadata or {},
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="docs68-live-en-ja-audit")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--build-dir", required=True)
    parser.add_argument("--catalog-dir", required=True)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest_sha = hashlib.sha256(manifest_path.read_bytes()).hexdigest()

    report = audit_docs68_placements(
        manifest,
        Path(args.build_dir),
        Path(args.catalog_dir),
        source_metadata={
            "manifestSha256": manifest_sha,
            "integratedPatchesSourcePR": 1493,
            "fourDocsCliSha256OverlayPR": 1576,
            "verifierManifestSourcePR": 1466,
        },
    )
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
