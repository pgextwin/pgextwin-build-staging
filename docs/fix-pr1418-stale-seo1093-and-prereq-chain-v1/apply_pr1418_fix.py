#!/usr/bin/env python3
"""Deterministic patcher & verifier for PR #1418 stale SEO #1093 ref & prerequisite chain fix (#4).

Updates PR #1418 (docs/upstream-79-owner-approval-presentation-pack-v1/UPSTREAM-79-OWNER-APPROVAL-SHEET.md)
so Global Send-Eligibility Prerequisites #1/#2 replace stale legacy #1093 with the current SEO 6/6
owner approval pack #1627 (plus #1419/#1508 and Wave B privacy docs) and anchor to the
2026-12-28 10:14 JST canonical post-approval sequence (G1 #1630).
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

TARGET_REL_PATH = (
    "docs/upstream-79-owner-approval-presentation-pack-v1/"
    "UPSTREAM-79-OWNER-APPROVAL-SHEET.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    (
        "1. Formal catalog publication completed and anonymous HTTP 200 readback verified for {{CATALOG_URL}} and {{RELEASE_URL}}",
        "1. Canonical post-approval sequence (2026-12-28 10:14 JST: G1 #1630 -> Phase B #1574/#1639 -> registry #1632 -> signed feed #1633 -> CLI 6/6 #1634 -> public docs Wave A #1636/#1641 -> non-included 29/29 #1637 -> external verification 1/1 #1629/#1642) completed and anonymous HTTP 200 readback verified for {{CATALOG_URL}} and {{RELEASE_URL}}",
    ),
    (
        "2. Post-publication SEO 6/6 completed (#1093, currently 0/6)",
        "2. Post-publication SEO 6/6 completed (owner approval pack #1627, runbook #1419, checklist #1508; supersedes legacy #1093; currently 0/6) and Wave B public docs privacy EN/JA (68/68 docs, 84/84 placements; #1614/#1636/#1641) applied",
    ),
    (
        "- **Supplementary frozen-63 prep PRs (`#1108` `pg_background`, `#1111` `pg_bulkload`)**: Recorded as reconciled references; they do not expand the canonical 79-row approval denominator.",
        "- **Supplementary frozen-63 prep PRs (`#1108` `pg_background`, `#1111` `pg_bulkload`)**: Recorded as reconciled references; they do not expand the canonical 79-row approval denominator.\n- **Canonical owner-approval pack chain (2026-12-28 10:14 JST)**: `#1630` (G1 final integrated, 17 unsupplied inputs: 16 batch decision / 1 runtime observed / 0 pre-measurable), `#1574`/`#1639` (Phase B), `#1632` (registry), `#1633` (signed feed), `#1634` (CLI 6/6), `#1636`/`#1641` (public docs 68/84), `#1637` (non-included 29/29), `#1629`/`#1642` (external verification 1/1), `#1627` (SEO 6/6).",
    ),
]


def transform_content(original: str) -> str:
    updated = original
    for idx, (old, new) in enumerate(REPLACEMENTS, start=1):
        count = updated.count(old)
        if count != 1:
            raise ValueError(
                f"Replacement #{idx} expected exactly 1 match, found {count}"
            )
        updated = updated.replace(old, new, 1)
    return updated


def build_unified_diff(original: str, updated: str) -> str:
    orig_lines = original.splitlines(keepends=True)
    upd_lines = updated.splitlines(keepends=True)
    diff_lines = list(
        difflib.unified_diff(
            orig_lines,
            upd_lines,
            fromfile=f"a/{TARGET_REL_PATH}",
            tofile=f"b/{TARGET_REL_PATH}",
            n=3,
        )
    )
    return "".join(diff_lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Apply, check, or emit unified diff for PR #1418 stale SEO #1093 & prereq chain fix."
    )
    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to original UPSTREAM-79-OWNER-APPROVAL-SHEET.md from PR #1418.",
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument(
        "--emit-patch",
        type=Path,
        help="Write unified diff patch to this path.",
    )
    mode.add_argument(
        "--check",
        type=Path,
        help="Verify that the existing patch file matches deterministic output.",
    )
    mode.add_argument(
        "--write-target",
        type=Path,
        help="Write transformed markdown directly to this output path.",
    )
    args = parser.parse_args(argv)

    original = args.source.read_text(encoding="utf-8")
    updated = transform_content(original)
    patch_text = build_unified_diff(original, updated)

    if args.emit_patch is not None:
        args.emit_patch.write_text(patch_text, encoding="utf-8")
        print(f"Wrote patch: {args.emit_patch} ({len(patch_text.splitlines())} lines)")
        return 0

    if args.check is not None:
        existing = args.check.read_text(encoding="utf-8")
        if existing != patch_text:
            print("ERROR: Patch file does not match deterministic output.", file=sys.stderr)
            return 1
        print(f"OK: {args.check} matches deterministic output ({len(REPLACEMENTS)} edits).")
        return 0

    if args.write_target is not None:
        args.write_target.write_text(updated, encoding="utf-8")
        print(f"Wrote updated markdown: {args.write_target}")
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
