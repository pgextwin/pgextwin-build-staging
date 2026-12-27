#!/usr/bin/env python3
"""Fail-closed direct-apply engine for the remaining 8 public docs (10 placements)."""

from __future__ import annotations

import argparse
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


def apply_ready_documents(
    spec: dict[str, Any],
    supplied_values: dict[str, str | None],
    template_dir: pathlib.Path,
    out_dir: pathlib.Path,
) -> dict[str, Any]:
    """Render all ready documents into out_dir/<repo_slug>/<targetPath>, failing closed on leaks."""
    validated = validate_token_values(spec, supplied_values)
    ready, blocked = compute_ready_documents(spec, validated)
    written_files: list[str] = []

    for doc in ready:
        tpl_path = template_dir / f"{doc['docId']}.md"
        if not tpl_path.exists():
            raise FileNotFoundError(f"Missing template file: {tpl_path}")
        rendered = tpl_path.read_text(encoding="utf-8")
        for token in doc["requiredTokens"]:
            if token not in rendered:
                raise ValueError(f"Expected token {token} not found in {tpl_path.name}")
            rendered = rendered.replace(token, validated[token])
        leftover = sorted(set(TOKEN_PATTERN.findall(rendered)))
        if leftover:
            raise ValueError(f"Unresolved tokens remain in {doc['docId']}: {leftover}")

        for placement in doc["placements"]:
            repo_slug = placement["targetRepo"].replace("/", "__")
            dest = out_dir / repo_slug / placement["targetPath"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rendered, encoding="utf-8")
            written_files.append(f"{placement['targetRepo']}:{placement['targetPath']}")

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
    args = parser.parse_args()

    spec = load_direct_input()
    if args.check:
        check_spec(spec)
        print("Direct-apply input check OK (0 currently applicable; 8 docs / 10 placements ready for Wave A/B)")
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
