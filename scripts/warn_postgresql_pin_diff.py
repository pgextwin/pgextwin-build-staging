#!/usr/bin/env python3
"""Non-blocking build-start CI warning when resolved PostgreSQL minor differs from metadata/postgresql.json.

Owner decision (2026-12-29 13:30 JST):
- No monthly or pre-batch manual update checks.
- At build start, compare the versions.json-resolved latest minor against the fixed pin in metadata/postgresql.json.
- On diff, emit only a GitHub Actions ::warning and append to GITHUB_STEP_SUMMARY.
- Never auto-update pins and never fail the build (even on read/parse errors).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path


def _parse_major_minor(raw: str) -> tuple[int, int] | None:
    m = re.match(r"^(\d+)\.(\d+)", str(raw).strip())
    if not m:
        return None
    return int(m.group(1)), int(m.group(2))


def _append_summary(summary_path: str | None, markdown: str) -> None:
    if not summary_path:
        return
    with open(summary_path, "a", encoding="utf-8") as fh:
        fh.write(markdown)
        if not markdown.endswith("\n"):
            fh.write("\n")


def run_check(major: str, metadata_path: Path, receipt_path: Path, summary_path: str | None) -> int:
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))

        pinned_entry = None
        for entry in metadata.get("postgresql", []):
            if str(entry.get("major")) == str(major):
                pinned_entry = entry
                break
        if pinned_entry is None:
            msg = f"PG{major} not found in {metadata_path.as_posix()}; skipping pin diff warning."
            print(f"::warning title=PostgreSQL pin check skipped (PG{major})::{msg}")
            _append_summary(summary_path, f"### PostgreSQL Pin Check (PG{major})\n\n- Warning: {msg}\n")
            return 0

        pinned_raw = pinned_entry.get("minor") or pinned_entry.get("chocolateyVersion") or ""
        pinned_mm = _parse_major_minor(pinned_raw)
        if pinned_mm is None:
            msg = f"Unparseable pinned minor {pinned_raw!r} for PG{major} in {metadata_path.as_posix()}."
            print(f"::warning title=PostgreSQL pin check skipped (PG{major})::{msg}")
            _append_summary(summary_path, f"### PostgreSQL Pin Check (PG{major})\n\n- Warning: {msg}\n")
            return 0

        resolved_rows = receipt.get("resolved") or []
        resolved_entry = None
        for row in resolved_rows:
            if str(row.get("major")) == str(major):
                resolved_entry = row
                break
        if resolved_entry is None:
            msg = f"PG{major} not present in resolution receipt {receipt_path.name}."
            print(f"::warning title=PostgreSQL pin check skipped (PG{major})::{msg}")
            _append_summary(summary_path, f"### PostgreSQL Pin Check (PG{major})\n\n- Warning: {msg}\n")
            return 0

        res_major = int(resolved_entry["major"])
        res_minor = int(resolved_entry["minor"])
        res_version = str(resolved_entry.get("version") or f"{res_major}.{res_minor}")
        res_source = str(resolved_entry.get("source") or "versions.json")
        res_sha = str(resolved_entry.get("sha256") or "")

        pinned_str = f"{pinned_mm[0]}.{pinned_mm[1]}"
        resolved_str = f"{res_major}.{res_minor}"

        if (res_major, res_minor) != pinned_mm:
            msg = (
                f"PostgreSQL PG{major} resolved minor {resolved_str} ({res_version}, source={res_source}) "
                f"differs from fixed pin {pinned_str} in metadata/postgresql.json "
                f"(warning only; no auto-update, build continues)."
            )
            print(f"::warning title=PostgreSQL minor diff (PG{major})::{msg}")
            summary_md = (
                f"### PostgreSQL Pin Diff Warning (PG{major})\n\n"
                "| Major | Pinned Minor (`metadata/postgresql.json`) | Resolved Latest | Full Version | Source | Policy |\n"
                "|---:|---|---|---|---|---|\n"
                f"| {major} | `{pinned_str}` | `{resolved_str}` | `{res_version}` | `{res_source}` | Warning only (no auto-update; build not blocked) |\n"
            )
            if res_sha:
                summary_md += f"\nResolved ZIP SHA-256: `{res_sha}`\n"
            _append_summary(summary_path, summary_md)
        else:
            print(
                f"INFO: PostgreSQL PG{major} resolved minor {resolved_str} ({res_version}) "
                f"matches metadata/postgresql.json pin {pinned_str}."
            )
    except Exception as exc:  # noqa: BLE001 — non-blocking warning contract
        msg = f"PostgreSQL pin diff check failed ({type(exc).__name__}: {exc}); build continues."
        print(f"::warning title=PostgreSQL pin check error (PG{major})::{msg}")
        try:
            _append_summary(summary_path, f"### PostgreSQL Pin Check Warning (PG{major})\n\n- {msg}\n")
        except Exception:
            pass
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Emit non-blocking CI warning on PostgreSQL minor pin diff.")
    parser.add_argument("--major", required=True, help="PostgreSQL major version (e.g., 18)")
    parser.add_argument("--metadata", required=True, help="Path to metadata/postgresql.json")
    parser.add_argument("--receipt", required=True, help="Path to resolve-postgresql receipt JSON")
    parser.add_argument(
        "--step-summary",
        default=os.environ.get("GITHUB_STEP_SUMMARY"),
        help="Optional path to GITHUB_STEP_SUMMARY",
    )
    args = parser.parse_args(argv)
    return run_check(args.major, Path(args.metadata), Path(args.receipt), args.step_summary)


if __name__ == "__main__":
    sys.exit(main())
