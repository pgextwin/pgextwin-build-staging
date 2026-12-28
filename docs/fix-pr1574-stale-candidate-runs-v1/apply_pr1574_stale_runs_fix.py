#!/usr/bin/env python3
"""Direct-apply fix reconciling stale candidate HEAD/Run IDs/SHA-256 in PR #1574 with PR #1630.

Target file (on PR #1574 HEAD 4c9bbda21dd853bfce0099b7a7ffbf3fdb2bbf2f):
  docs/phase-b-owner-cutover-approval-summary-and-4docs-audit-v1/OWNER-PHASE-B-CUTOVER-APPROVAL-SUMMARY-JA.md
"""

from __future__ import annotations

import argparse
import difflib
import sys
from pathlib import Path

DIR = Path(__file__).resolve().parent
PATCH_PATH = DIR / "fix-pr1574-stale-candidate-runs.patch"
TARGET_REL = (
    "docs/phase-b-owner-cutover-approval-summary-and-4docs-audit-v1/"
    "OWNER-PHASE-B-CUTOVER-APPROVAL-SUMMARY-JA.md"
)

REPLACEMENTS: list[tuple[str, str]] = [
    ("9db2ef3", "cb69dec7"),
    ("52164260529", "52199960358"),
    ("52164295745", "52199992931"),
    ("52164260518", "52199960324"),
    (
        "ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863",
        "bd376f116abc50f1ca5e64b1904fb5bbc5002fb13a1dc687a4674fea2c255230",
    ),
    ("ff25d23ee9c5...", "bd376f116abc..."),
]


def transform_pr1574_summary(text: str) -> str:
    out = text
    for old, new in REPLACEMENTS:
        if old not in out:
            raise ValueError(f"Expected stale token not found in source: {old}")
        out = out.replace(old, new)
    for old, _ in REPLACEMENTS:
        if old in out:
            raise ValueError(f"Stale token survived replacement: {old}")
    return out


def build_patch(source_text: str) -> str:
    updated_text = transform_pr1574_summary(source_text)
    diff_lines = list(
        difflib.unified_diff(
            source_text.splitlines(keepends=True),
            updated_text.splitlines(keepends=True),
            fromfile=f"a/{TARGET_REL}",
            tofile=f"b/{TARGET_REL}",
            n=3,
        )
    )
    return "".join(diff_lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write fix-pr1574-stale-candidate-runs.patch from --source")
    parser.add_argument("--source", type=Path, help="Path to PR #1574 OWNER-PHASE-B-CUTOVER-APPROVAL-SUMMARY-JA.md")
    parser.add_argument("--apply", type=Path, help="Apply fix in place to target markdown file")
    parser.add_argument("--check", action="store_true", help="Verify committed patch contains all required replacements")
    args = parser.parse_args(argv)

    if args.write:
        if not args.source:
            print("ERROR: --source is required with --write", file=sys.stderr)
            return 1
        patch_text = build_patch(args.source.read_text(encoding="utf-8"))
        PATCH_PATH.write_text(patch_text, encoding="utf-8")
        print(f"Wrote {PATCH_PATH.name}")
        return 0

    if args.apply:
        src = args.apply.read_text(encoding="utf-8")
        args.apply.write_text(transform_pr1574_summary(src), encoding="utf-8")
        print(f"Applied fix to {args.apply}")
        return 0

    if args.check:
        if not PATCH_PATH.exists():
            print(f"ERROR: Missing {PATCH_PATH}", file=sys.stderr)
            return 1
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        if f"--- a/{TARGET_REL}" not in patch_text or f"+++ b/{TARGET_REL}" not in patch_text:
            print("ERROR: Unexpected patch header", file=sys.stderr)
            return 1
        for old, new in REPLACEMENTS:
            if old not in patch_text or new not in patch_text:
                print(f"ERROR: Missing replacement {old} -> {new} in patch", file=sys.stderr)
                return 1
        print("OK: patch verified for all 6 stale tokens -> latest cb69dec7 values.")
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
