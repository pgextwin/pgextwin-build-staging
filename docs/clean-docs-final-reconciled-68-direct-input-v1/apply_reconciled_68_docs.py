#!/usr/bin/env python3
"""Deterministic post-placeholder-resolution applicator for all 68 clean public docs (70 files / 84 write-slots)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-68-final-reconciled-manifest.json"
BUNDLE_PATH = PACK_DIR / "clean-docs-68-polished-content-bundle.json"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


def load_pack() -> tuple[dict, dict]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
    return manifest, bundle


def validate_values(manifest: dict, values: dict[str, object]) -> dict[str, str]:
    required_tokens = [p["token"] for p in manifest["placeholders"]]
    missing_or_null = []
    resolved: dict[str, str] = {}

    for tok in required_tokens:
        val = values.get(tok)
        if val is None or not isinstance(val, str) or not val.strip():
            missing_or_null.append(tok)
        elif PLACEHOLDER_RE.search(val):
            raise ValueError(f"Resolved value for {tok} still contains a placeholder token: {val!r}")
        else:
            resolved[tok] = val

    if missing_or_null:
        raise ValueError(
            f"Cannot apply while {len(missing_or_null)} placeholder(s) remain undetermined/null: "
            + ", ".join(missing_or_null)
        )

    for group_name, group_tokens in manifest["co_resolution_groups"].items():
        distinct = {resolved[t] for t in group_tokens}
        if len(distinct) != 1:
            raise ValueError(
                f"Co-resolution group {group_name} ({group_tokens}) must share one identical value; got {distinct}"
            )

    return resolved


def render_all_slots(
    manifest: dict,
    bundle: dict,
    resolved: dict[str, str],
) -> list[tuple[str, str, str]]:
    """Return list of (target_repo, destination_path, rendered_text) for all 84 write-slots."""
    rendered_by_file: dict[str, str] = {}
    for file_id, fentry in bundle["files"].items():
        raw = fentry["content"]
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        if digest != fentry["sha256"]:
            raise ValueError(f"Bundle SHA-256 mismatch for {file_id}")
        text = raw
        for tok in fentry["placeholders"]:
            text = text.replace(tok, resolved[tok])
        leftover = PLACEHOLDER_RE.findall(text)
        if leftover:
            raise ValueError(f"Unresolved placeholder(s) remain in {file_id}: {sorted(set(leftover))}")
        leaks = INTERNAL_LEAK_RE.findall(text)
        if leaks:
            raise ValueError(f"Internal staging/candidate string leaked into {file_id}: {sorted(set(leaks))}")
        rendered_by_file[file_id] = text

    outputs: list[tuple[str, str, str]] = []
    for slot in manifest["write_slots"]:
        outputs.append(
            (slot["target_repo"], slot["destination_path"], rendered_by_file[slot["file_id"]])
        )
    return outputs


def apply_slots(
    outputs: list[tuple[str, str, str]],
    build_out: Path,
    catalog_out: Path,
) -> dict[str, int]:
    counts = {"pgextwin/build-clean-candidate": 0, "pgextwin/catalog-clean-candidate": 0}
    repo_roots = {
        "pgextwin/build-clean-candidate": build_out,
        "pgextwin/catalog-clean-candidate": catalog_out,
    }
    for repo, dest_path, content in outputs:
        target = repo_roots[repo] / dest_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8", newline="\n")
        counts[repo] += 1
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate resolved placeholders and materialize all 84 clean-repo document slots."
    )
    parser.add_argument("--values", required=True, type=Path, help="Path to resolved placeholder JSON map.")
    parser.add_argument("--check-only", action="store_true", help="Validate and dry-run render without writing files.")
    parser.add_argument("--build-out", type=Path, help="Output root for build clean repository.")
    parser.add_argument("--catalog-out", type=Path, help="Output root for catalog clean repository.")
    args = parser.parse_args(argv)

    manifest, bundle = load_pack()
    values = json.loads(args.values.read_text(encoding="utf-8"))
    resolved = validate_values(manifest, values)
    outputs = render_all_slots(manifest, bundle, resolved)

    if args.check_only:
        print(f"OK (check-only): validated {len(resolved)} placeholders and {len(outputs)} write-slots.")
        return 0

    if not args.build_out or not args.catalog_out:
        parser.error("--build-out and --catalog-out are required unless --check-only is set.")

    counts = apply_slots(outputs, args.build_out, args.catalog_out)
    print(
        f"OK: wrote {sum(counts.values())} files "
        f"(build={counts['pgextwin/build-clean-candidate']}, "
        f"catalog={counts['pgextwin/catalog-clean-candidate']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
