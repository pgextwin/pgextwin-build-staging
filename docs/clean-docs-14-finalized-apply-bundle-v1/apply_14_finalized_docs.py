#!/usr/bin/env python3
"""Fail-safe dry-run validator and verbatim applicator for the 14 finalized clean docs (16 write-slots)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-14-apply-manifest.json"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


def load_manifest(manifest_path: Path = MANIFEST_PATH) -> dict:
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def verify_bundle(manifest: dict, pack_dir: Path = PACK_DIR, destination: str = "all") -> list[dict]:
    """Validate all selected write-slots; fail safe on any placeholder, leak, path collision, or SHA mismatch."""
    seen_slots: set[tuple[str, str]] = set()
    selected: list[dict] = []

    for slot in manifest["write_slots"]:
        repo = slot["destination_repo"]
        dest_path = slot["destination_path"]
        bucket = slot["destination_bucket"]

        if destination == "build" and bucket != "build":
            continue
        if destination == "catalog" and bucket not in ("catalog_repo", "catalog_website"):
            continue

        key = (repo, dest_path)
        if key in seen_slots:
            raise ValueError(f"Path collision detected for {repo}:{dest_path}")
        seen_slots.add(key)

        bundle_file = pack_dir / slot["bundle_rel_path"]
        if not bundle_file.is_file():
            raise FileNotFoundError(f"Missing bundle file: {bundle_file}")

        raw_bytes = bundle_file.read_bytes()
        actual_sha = hashlib.sha256(raw_bytes).hexdigest()
        if actual_sha != slot["sha256"]:
            raise ValueError(
                f"SHA-256 mismatch for {slot['slot_id']}: expected {slot['sha256']}, got {actual_sha}"
            )

        text = raw_bytes.decode("utf-8")
        placeholders = PLACEHOLDER_RE.findall(text)
        if placeholders:
            raise ValueError(
                f"Unresolved placeholder(s) found in {slot['slot_id']}: {sorted(set(placeholders))}"
            )

        leaks = INTERNAL_LEAK_RE.findall(text)
        if leaks:
            raise ValueError(
                f"Internal leak found in {slot['slot_id']}: {sorted(set(leaks))}"
            )

        selected.append(slot)

    return selected


def apply_verified_slots(
    slots: list[dict],
    pack_dir: Path,
    build_out: Path | None,
    catalog_out: Path | None,
) -> dict[str, int]:
    counts = {"pgextwin/build-clean-candidate": 0, "pgextwin/catalog-clean-candidate": 0}
    roots = {
        "pgextwin/build-clean-candidate": build_out,
        "pgextwin/catalog-clean-candidate": catalog_out,
    }
    for slot in slots:
        repo = slot["destination_repo"]
        root = roots[repo]
        if root is None:
            raise ValueError(f"Output directory not provided for {repo}")
        src = pack_dir / slot["bundle_rel_path"]
        dst = root / slot["destination_path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(src.read_bytes())
        counts[repo] += 1
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate (dry-run/check-only) or apply the 14 finalized clean docs (16 write-slots)."
    )
    parser.add_argument(
        "--destination",
        choices=["all", "build", "catalog"],
        default="all",
        help="Destination bundle subset to validate or apply (default: all).",
    )
    parser.add_argument(
        "--check-only",
        "--dry-run",
        dest="check_only",
        action="store_true",
        help="Validate manifest, hashes, path uniqueness, and zero placeholders without writing files.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Write verified bundle files to --build-out and/or --catalog-out.",
    )
    parser.add_argument("--build-out", type=Path, help="Local checkout root for build clean repository.")
    parser.add_argument("--catalog-out", type=Path, help="Local checkout root for catalog clean repository.")
    args = parser.parse_args(argv)

    manifest = load_manifest()
    slots = verify_bundle(manifest, PACK_DIR, destination=args.destination)

    if args.check_only or not args.apply:
        print(
            f"OK (dry-run/check-only): verified {len(slots)} write-slots "
            f"(destination={args.destination}, 0 placeholders, 0 leaks, 0 hash mismatches, 0 collisions)."
        )
        return 0

    counts = apply_verified_slots(slots, PACK_DIR, args.build_out, args.catalog_out)
    print(
        f"OK (applied): wrote {sum(counts.values())} files "
        f"(build={counts['pgextwin/build-clean-candidate']}, "
        f"catalog={counts['pgextwin/catalog-clean-candidate']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
