#!/usr/bin/env python3
"""Fail-closed direct-apply engine for the remaining 8 public docs (10 placements)."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
INPUT_PATH = HERE / "direct-apply-input.json"
TOKEN_PATTERN = re.compile(r"\{\{[A-Z0-9_]+\}\}")
FORBIDDEN_FRAGMENTS = ("TBD", "TODO", "FIXME", "PLACEHOLDER", "XXXX", "{{", "}}")


def load_direct_input(path: pathlib.Path = INPUT_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_token_values(
    spec: dict[str, Any], supplied_values: dict[str, str | None]
) -> dict[str, str]:
    """Return validated non-null token -> genuine value map; raise on malformed values."""
    validated: dict[str, str] = {}
    pending_tokens = spec["pendingTokens"]
    for token, meta in pending_tokens.items():
        val = supplied_values.get(token)
        if val is None:
            continue
        if not isinstance(val, str) or not val.strip():
            raise ValueError(f"Empty or non-string value for {token}")
        upper = val.upper()
        for bad in FORBIDDEN_FRAGMENTS:
            if bad in upper:
                raise ValueError(f"Forbidden placeholder fragment '{bad}' in {token}={val!r}")
        if not re.fullmatch(meta["formatRegex"], val):
            raise ValueError(
                f"Value {val!r} for {token} does not match required format {meta['formatRegex']}"
            )
        validated[token] = val
    return validated


def compute_ready_documents(
    spec: dict[str, Any], validated_values: dict[str, str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Partition the 8 documents into (ready_to_apply, still_blocked)."""
    ready: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []
    for doc in spec["documents"]:
        missing = [t for t in doc["requiredTokens"] if t not in validated_values]
        if not missing:
            ready.append(doc)
        else:
            blocked.append({"docId": doc["docId"], "missingTokens": missing, "wave": doc["wave"]})
    return ready, blocked


def _fixed_template_path(doc: dict[str, Any], placement: dict[str, Any], template_dir: pathlib.Path) -> pathlib.Path:
    relative = placement.get("templateRelativePath")
    if relative is None:
        if len(doc["placements"]) != 1:
            raise ValueError(f"Placement-specific template required for {doc['docId']}")
        return template_dir / f"{doc['docId']}.md"
    expected = placement["targetRepo"].replace("/", "__") + "/" + placement["targetPath"]
    if relative != expected or "templateSha256" not in placement:
        raise ValueError(f"Template placement binding differs for {doc['docId']}")
    path = pathlib.PurePosixPath(relative)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid template relative path")
    return template_dir.joinpath(*path.parts)


def read_placement_template(doc: dict[str, Any], placement: dict[str, Any], template_dir: pathlib.Path) -> str:
    """Select the exact pre-token source bytes for this repository placement."""
    path = _fixed_template_path(doc, placement, template_dir)
    raw = path.read_bytes()
    pin = placement.get("templateSha256")
    if pin is not None and hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError(f"Template SHA-256 differs for {doc['docId']} / {placement['targetRepo']}")
    return raw.decode("utf-8")


def extract_created_template(patch: bytes, path: str) -> bytes:
    """Extract one new-file postimage from an already pinned existing patch."""
    line = f"diff --git a/{path} b/{path}\n".encode("utf-8")
    parts = patch.splitlines(keepends=True)
    starts = [i for i, x in enumerate(parts) if x == line]
    if len(starts) != 1:
        raise ValueError(f"Missing or duplicate creation hunk for {path}")
    start = starts[0]
    end = next((i for i in range(start + 1, len(parts)) if parts[i].startswith(b"diff --git ")), len(parts))
    section = parts[start:end]
    if b"--- /dev/null\n" not in section or f"+++ b/{path}\n".encode("utf-8") not in section:
        raise ValueError(f"Expected new-file patch for {path}")
    hunks = [i for i, x in enumerate(section) if x.startswith(b"@@ ")]
    if len(hunks) != 1:
        raise ValueError(f"Expected one creation hunk for {path}")
    h = hunks[0]
    m = re.fullmatch(rb"@@ -0,0 \+1,([0-9]+) @@\n", section[h])
    if not m:
        raise ValueError(f"Invalid creation hunk header for {path}")
    lines = []
    for x in section[h+1:]:
        if x.startswith(b"+"):
            lines.append(x[1:])
        elif x == b"\\ No newline at end of file\n" and lines:
            lines[-1] = lines[-1].removesuffix(b"\n")
        elif x.strip():
            raise ValueError(f"Unexpected line in creation hunk for {path}")
    if len(lines) != int(m.group(1)):
        raise ValueError(f"Creation hunk length differs for {path}")
    return b"".join(lines)


def prepare_wave_a_templates(
    spec: dict[str, Any], source_patches_dir: pathlib.Path, template_dir: pathlib.Path
) -> int:
    """Copy unchanged raw postimages from the existing #1489/#1491 patch bytes.

    Does not inject any owner values or touch a candidate repository.
    """
    prepared: list[tuple[pathlib.Path, bytes]] = []
    cache: dict[str, bytes] = {}
    for doc in spec["documents"]:
        if doc["wave"] != "wave_a_formal_cutover":
            continue
        for placement in doc["placements"]:
            source = placement["templateSource"]
            name = source["patchFile"]
            if pathlib.Path(name).name != name:
                raise ValueError("Invalid source patch filename")
            if name not in cache:
                cache[name] = (source_patches_dir / name).read_bytes()
            raw_patch = cache[name]
            if hashlib.sha256(raw_patch).hexdigest() != source["patchSha256"]:
                raise ValueError(f"Fixed source patch SHA-256 differs for {name}")
            raw = extract_created_template(raw_patch, placement["targetPath"])
            if hashlib.sha256(raw).hexdigest() != placement["templateSha256"]:
                raise ValueError(f"Fixed template SHA-256 differs for {placement['targetPath']}")
            if set(TOKEN_PATTERN.findall(raw.decode("utf-8"))) != set(doc["requiredTokens"]):
                raise ValueError(f"Fixed template token set differs for {doc['docId']}")
            prepared.append((_fixed_template_path(doc, placement, template_dir), raw))
    for dest, raw in prepared:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    return len(prepared)


def apply_ready_documents(
    spec: dict[str, Any],
    supplied_values: dict[str, str | None],
    template_dir: pathlib.Path,
    out_dir: pathlib.Path,
) -> dict[str, Any]:
    """Render ready documents per placement, preserving repository-specific source bytes."""
    validated = validate_token_values(spec, supplied_values)
    ready, blocked = compute_ready_documents(spec, validated)
    prepared: list[tuple[pathlib.Path, bytes, str]] = []

    for doc in ready:
        for placement in doc["placements"]:
            rendered = read_placement_template(doc, placement, template_dir)
            for token in doc["requiredTokens"]:
                if token not in rendered:
                    raise ValueError(f"Expected token {token} not found in {doc['docId']}")
                rendered = rendered.replace(token, validated[token])
            leftover = sorted(set(TOKEN_PATTERN.findall(rendered)))
            if leftover:
                raise ValueError(f"Unresolved tokens remain in {doc['docId']}: {leftover}")
            repo_slug = placement["targetRepo"].replace("/", "__")
            dest = out_dir / repo_slug / placement["targetPath"]
            prepared.append((dest, rendered.encode("utf-8"), f"{placement['targetRepo']}:{placement['targetPath']}"))

    written_files: list[str] = []
    for dest, raw, label in prepared:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        written_files.append(label)
    return {
        "appliedDocuments": len(ready),
        "appliedPlacements": len(written_files),
        "blockedDocuments": len(blocked),
        "blockedDetails": blocked,
        "writtenFiles": written_files,
    }


def check_spec(spec: dict[str, Any]) -> None:
    snap = spec["candidateStateSnapshot"]
    assert snap["buildCleanCandidate"]["changedFiles"] == 22
    assert snap["catalogCleanCandidateDocs"]["changedFiles"] == 52
    assert snap["alreadyAppliedPlacements"] == 74
    assert snap["alreadyAppliedDocuments"] == 60
    assert snap["currentlyApplicableDocuments"] == 0
    assert snap["currentlyApplicablePlacements"] == 0
    assert len(spec["documents"]) == 8
    assert sum(len(d["placements"]) for d in spec["documents"]) == 10
    wave_a_placements = [p for d in spec["documents"] if d["wave"] == "wave_a_formal_cutover" for p in d["placements"]]
    assert len(wave_a_placements) == 8
    assert len({p["templateRelativePath"] for p in wave_a_placements}) == 8
    for token, meta in spec["pendingTokens"].items():
        assert meta["value"] is None, f"Token {token} must remain null until genuine confirmation"
    ready, blocked = compute_ready_documents(
        spec, validate_token_values(spec, {k: v["value"] for k, v in spec["pendingTokens"].items()})
    )
    assert len(ready) == 0
    assert len(blocked) == 8


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate direct-apply-input.json.")
    parser.add_argument("--values", type=pathlib.Path, help="JSON file mapping tokens to genuine values.")
    parser.add_argument("--template-dir", type=pathlib.Path, help="Directory with <docId>.md templates.")
    parser.add_argument("--out-dir", type=pathlib.Path, help="Output directory for rendered placements.")
    parser.add_argument("--prepare-wave-a-templates", action="store_true", help="Extract unchanged Wave A templates from fixed source patches.")
    parser.add_argument("--source-patches-dir", type=pathlib.Path, help="Directory with existing pinned #1489/#1491 patch files.")
    args = parser.parse_args()

    spec = load_direct_input()
    if args.check:
        check_spec(spec)
        print("Direct-apply input check OK (0 currently applicable; 8 docs / 10 placements ready for Wave A/B)")
        return 0

    if args.prepare_wave_a_templates and args.source_patches_dir and args.template_dir:
        print(json.dumps({"preparedWaveAPlacements": prepare_wave_a_templates(spec, args.source_patches_dir, args.template_dir), "ownerValuesInjected": False}))
        return 0

    if args.values and args.template_dir and args.out_dir:
        supplied = json.loads(args.values.read_text(encoding="utf-8"))
        result = apply_ready_documents(spec, supplied, args.template_dir, args.out_dir)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
