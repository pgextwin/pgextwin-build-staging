#!/usr/bin/env python3
"""Warn-only PostgreSQL update check for staging CI.

Owner decision 2026-12-29: the pre-batch PostgreSQL update check runs
in CI as a warning instead of a manual check. This reuses the existing
read-only diff (scripts/resolve_postgresql.py, versions.json +
versions.rss cross-check) against metadata/postgresql.json pins for
PG15-19. It never updates pins and never fails the build: differences
are emitted as GitHub Actions warnings plus a step-summary section,
and any check failure is also only a warning (exit 0).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import resolve_postgresql
except Exception:  # pragma: no cover - import failure must not fail CI
    resolve_postgresql = None

MAJORS = {15, 16, 17, 18, 19}
ACTIONABLE = {"new-minor-available", "new-edb-revision-available"}


def warning_lines(report: dict) -> list[str]:
    """Return 'pinned -> latest' lines for PG15-19 rows with updates."""
    lines = []
    for row in report.get("rows", []):
        try:
            major = int(row.get("major"))
        except (TypeError, ValueError):
            continue
        if major not in MAJORS or row.get("status") not in ACTIONABLE:
            continue
        lines.append(
            f"PostgreSQL {major}: pinned {row.get('pinned')} -> "
            f"latest {row.get('latest')} ({row['status']})"
        )
    return lines


def _write_summary(summary_path: str | None, heading: str, lines: list[str]) -> None:
    if not summary_path:
        return
    with open(summary_path, "a", encoding="utf-8") as fh:
        fh.write(f"\n### {heading}\n\n")
        for line in lines:
            fh.write(f"- {line}\n")


def main(argv=None, diff_fn=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--metadata", default="metadata/postgresql.json")
    parser.add_argument(
        "--summary", default=os.environ.get("GITHUB_STEP_SUMMARY") or None
    )
    args = parser.parse_args(argv)
    try:
        if diff_fn is not None:
            report = diff_fn()
        else:
            if resolve_postgresql is None:
                raise RuntimeError("resolve_postgresql module unavailable")
            metadata = json.loads(Path(args.metadata).read_text(encoding="utf-8"))
            report = resolve_postgresql.diff_report(
                resolve_postgresql.UrllibFetcher(), metadata
            )
        lines = warning_lines(report)
    except Exception as exc:  # warn-only: never fail the build
        message = f"PostgreSQL update check could not complete: {exc}"
        print(f"::warning title=PostgreSQL update check failed::{message}")
        _write_summary(args.summary, "PostgreSQL update check", [message])
        return 0
    if lines:
        for line in lines:
            print(f"::warning title=PostgreSQL update available::{line}")
        _write_summary(
            args.summary,
            "PostgreSQL update available (pinned -> latest)",
            lines,
        )
    else:
        print("PostgreSQL PG15-19 pins are up to date with the latest minors.")
        _write_summary(
            args.summary,
            "PostgreSQL update check",
            ["PG15-19 pins are up to date with the latest minors."],
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
