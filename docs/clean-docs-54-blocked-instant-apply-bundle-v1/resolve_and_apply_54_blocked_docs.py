#!/usr/bin/env python3
"""Parameterized resolver, dry-run validator, and fail-safe applicator for the 54 remaining blocked clean docs (68 write-slots)."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "clean-docs-54-instant-apply-manifest.json"
BUNDLE_PATH = PACK_DIR / "blocked-54-templates-bundle.json"

PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
INTERNAL_LEAK_RE = re.compile(
    r"build-clean-candidate|catalog-clean-candidate|tools/registry-v1/README\.md|pgextwin-build-staging|#[0-9]{4}\b"
)


def load_pack(
    manifest_path: Path = MANIFEST_PATH,
    bundle_path: Path = BUNDLE_PATH,
) -> tuple[dict, dict]:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    return manifest, bundle


def verify_templates_and_manifest(manifest: dict, bundle: dict) -> None:
    """Verify template hashes, path uniqueness, disjointness from #1415, and zero internal leaks."""
    disjoint_1415 = set(manifest["conflict_avoidance"]["disjoint_from_1415_slot_ids"])
    seen_slots: set[str] = set()
    orders: list[int] = []

    for slot in manifest["write_slots"]:
        sid = slot["slot_id"]
        if sid in disjoint_1415:
            raise ValueError(f"Slot collision with #1415 ready bundle: {sid}")
        if sid in seen_slots:
            raise ValueError(f"Duplicate write-slot detected: {sid}")
        seen_slots.add(sid)
        orders.append(slot["apply_order"])

        fentry = bundle["files"][slot["file_id"]]
        content = fentry["content"]
        actual_sha = hashlib.sha256(content.encode("utf-8")).hexdigest()
        if actual_sha != slot["template_sha256"] or actual_sha != fentry["template_sha256"]:
            raise ValueError(f"Template SHA-256 mismatch for {sid}")
        leaks = INTERNAL_LEAK_RE.findall(content)
        if leaks:
            raise ValueError(f"Internal leak in template {sid}: {sorted(set(leaks))}")

    if orders != list(range(1, len(manifest["write_slots"]) + 1)):
        raise ValueError("apply_order must be contiguous 1..N")


def validate_supplied_values(
    manifest: dict,
    values: dict[str, object],
    allow_partial: bool = False,
) -> dict[str, str]:
    """Validate supplied placeholder values; enforce co-resolution groups and fail safe on null unless allow_partial."""
    undetermined_keys = set(manifest["undetermined_placeholders"].keys())
    resolved: dict[str, str] = {}
    still_null: list[str] = []

    for tok in sorted(undetermined_keys):
        val = values.get(tok)
        if val is None:
            still_null.append(tok)
            continue
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Invalid non-string or empty value for {tok}: {val!r}")
        if PLACEHOLDER_RE.search(val):
            raise ValueError(f"Resolved value for {tok} still contains a placeholder token: {val!r}")
        resolved[tok] = val

    if not allow_partial and still_null:
        raise ValueError(
            f"Fail-safe stop: {len(still_null)} placeholder(s) remain null/undetermined: "
            + ", ".join(still_null)
        )

    for gname, gtokens in manifest["co_resolution_groups"].items():
        present = [t for t in gtokens if t in resolved]
        if present:
            if len(present) != len(gtokens):
                raise ValueError(
                    f"Partial co-resolution group {gname}: all of {gtokens} must be supplied together"
                )
            if len({resolved[t] for t in gtokens}) != 1:
                raise ValueError(
                    f"Conflicting values in co-resolution group {gname}: {[resolved[t] for t in gtokens]}"
                )

    return resolved


def resolve_slots(
    manifest: dict,
    bundle: dict,
    resolved_values: dict[str, str],
    destination: str = "all",
    allow_partial: bool = False,
) -> tuple[list[dict], list[str]]:
    """
    Resolve eligible write-slots in deterministic apply_order.
    Returns (rendered_slots, still_blocked_doc_ids).
    In strict mode (allow_partial=False), raises ValueError if any selected slot remains blocked.
    """
    verify_templates_and_manifest(manifest, bundle)

    rendered_slots: list[dict] = []
    still_blocked_docs: set[str] = set()

    for slot in sorted(manifest["write_slots"], key=lambda s: s["apply_order"]):
        bucket = slot["destination_bucket"]
        if destination == "build" and bucket != "build":
            continue
        if destination == "catalog" and bucket not in ("catalog_repo", "catalog_website"):
            continue

        # Gate on WHOLE logical document blockers (so multi-file docs like issue-templates stay atomic)
        missing_for_doc = [t for t in slot["doc_remaining_blocking_tokens"] if t not in resolved_values]
        if missing_for_doc:
            if not allow_partial:
                raise ValueError(
                    f"Fail-safe stop: {slot['doc_id']} ({slot['slot_id']}) still blocked by {missing_for_doc}"
                )
            still_blocked_docs.add(slot["doc_id"])
            continue

        content = bundle["files"][slot["file_id"]]["content"]
        for tok in slot["file_remaining_tokens"]:
            content = content.replace(tok, resolved_values[tok])

        leftover = PLACEHOLDER_RE.findall(content)
        if leftover:
            raise ValueError(f"Unresolved placeholder(s) remain in {slot['slot_id']}: {sorted(set(leftover))}")
        leaks = INTERNAL_LEAK_RE.findall(content)
        if leaks:
            raise ValueError(f"Internal leak after substitution in {slot['slot_id']}: {sorted(set(leaks))}")

        out_bytes = content.encode("utf-8")
        rendered_slots.append({
            "apply_order": slot["apply_order"],
            "slot_id": slot["slot_id"],
            "doc_id": slot["doc_id"],
            "destination_repo": slot["destination_repo"],
            "destination_path": slot["destination_path"],
            "destination_bucket": bucket,
            "apply_action": slot["apply_action"],
            "output_sha256": hashlib.sha256(out_bytes).hexdigest(),
            "content": content,
        })

    return rendered_slots, sorted(still_blocked_docs)


def write_rendered_slots(
    rendered_slots: list[dict],
    build_out: Path | None,
    catalog_out: Path | None,
) -> dict[str, int]:
    counts = {"pgextwin/build-clean-candidate": 0, "pgextwin/catalog-clean-candidate": 0}
    roots = {
        "pgextwin/build-clean-candidate": build_out,
        "pgextwin/catalog-clean-candidate": catalog_out,
    }
    for rs in rendered_slots:
        repo = rs["destination_repo"]
        root = roots[repo]
        if root is None:
            raise ValueError(f"Output directory required for {repo}")
        dst = root / rs["destination_path"]
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(rs["content"], encoding="utf-8", newline="\n")
        counts[repo] += 1
    return counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate templates, dry-run resolve, or apply the 54 remaining blocked clean docs (68 write-slots)."
    )
    parser.add_argument("--check-templates", action="store_true", help="Verify manifest & template hashes without values.")
    parser.add_argument("--values", type=Path, help="Path to JSON mapping unresolved tokens to resolved values.")
    parser.add_argument("--destination", choices=["all", "build", "catalog"], default="all")
    parser.add_argument("--allow-partial", action="store_true", help="Resolve only unlocked whole documents when partial values are given.")
    parser.add_argument("--dry-run", "--check-only", dest="dry_run", action="store_true", help="Validate resolution without writing files.")
    parser.add_argument("--apply", action="store_true", help="Write resolved unlocked files to output directories.")
    parser.add_argument("--build-out", type=Path)
    parser.add_argument("--catalog-out", type=Path)
    args = parser.parse_args(argv)

    manifest, bundle = load_pack()
    if args.check_templates:
        verify_templates_and_manifest(manifest, bundle)
        print(
            f"OK (check-templates): verified {len(manifest['write_slots'])} write-slots "
            f"across {bundle['file_count']} templates (0 hash mismatches, 0 leaks, 0 collisions with #1415)."
        )
        return 0

    if not args.values:
        parser.error("--values is required unless --check-templates is specified.")

    raw_values = json.loads(args.values.read_text(encoding="utf-8"))
    resolved = validate_supplied_values(manifest, raw_values, allow_partial=args.allow_partial)
    rendered, still_blocked = resolve_slots(
        manifest, bundle, resolved, destination=args.destination, allow_partial=args.allow_partial
    )

    if args.dry_run or not args.apply:
        unlocked_docs = len({r["doc_id"] for r in rendered})
        print(
            f"OK (dry-run): unlocked {unlocked_docs} docs / {len(rendered)} write-slots "
            f"(still_blocked={len(still_blocked)} docs, 0 placeholders, 0 leaks)."
        )
        return 0

    counts = write_rendered_slots(rendered, args.build_out, args.catalog_out)
    print(
        f"OK (applied): wrote {sum(counts.values())} files "
        f"(build={counts['pgextwin/build-clean-candidate']}, "
        f"catalog={counts['pgextwin/catalog-clean-candidate']})."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
