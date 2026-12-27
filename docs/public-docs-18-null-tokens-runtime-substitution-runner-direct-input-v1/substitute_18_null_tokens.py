#!/usr/bin/env python3
"""Fail-closed runtime substitution & validation runner for the 18 public-docs null tokens."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "null-tokens-18-runtime-substitution-manifest.json"
UNRESOLVED_TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_manifest(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "null-tokens-18-runtime-substitution-manifest.json")

    if m.get("schema") != "pgextwin.public-docs-18-null-tokens-runtime-substitution-runner-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    piv = m["pivotFromDuplicateRequest"]
    if piv.get("duplicateConfirmed") is not True:
        errors.append("pivotFromDuplicateRequest.duplicateConfirmed must be true")
    ev_prs = {e["pr"] for e in piv.get("duplicateEvidence", [])}
    if not {1470, 1478, 1493}.issubset(ev_prs):
        errors.append("duplicateEvidence must cite #1470, #1478, and #1493")

    num = m["numerator"]
    rn = num["publicDocs18NullTokensRuntimeSubstitutionDirectInput"]
    if (rn["before"], rn["after"], rn["denominator"]) != (0, 1, 1):
        errors.append("runner direct-input numerator must be 0->1/1")
    if num["cleanProductionAppliedDocs"]["actual"] != 0:
        errors.append("cleanProductionAppliedDocs must stay 0/68")

    tokens = m["tokens"]
    if len(tokens) != 18:
        errors.append(f"expected 18 tokens, got {len(tokens)}")
    seen: set[str] = set()
    groups: set[str] = set()
    for t in tokens:
        name = t["token"]
        if name in seen:
            errors.append(f"duplicate token: {name}")
        seen.add(name)
        groups.add(t["conditionGroup"])
        if t.get("value") is not None:
            errors.append(f"token {name} value must remain null in manifest, got {t.get('value')!r}")
        try:
            re.compile(t["validationRegex"])
        except re.error as exc:
            errors.append(f"token {name} invalid validationRegex: {exc}")

    cov = m["coverageSummary"]
    if cov["tokenCount"] != 18 or cov["conditionGroupCount"] != len(groups) or cov["duplicateTokenCount"] != 0 or cov["missingTokenCount"] != 0:
        errors.append("coverageSummary token/group/duplicate/missing counts mismatch")
    if cov["readyZeroNullDocsCount"] + cov["blockedDocsCount"] != 68:
        errors.append("readyZeroNullDocsCount + blockedDocsCount must equal 68")
    if cov["readyZeroNullSlotsCount"] + cov["blockedSlotsCount"] != 84:
        errors.append("readyZeroNullSlotsCount + blockedSlotsCount must equal 84")

    gov = m["governance"]
    for tk in ("draftOnly", "duplicateAvoidedViaPivot", "all18TokensStrictlyNull"):
        if gov.get(tk) is not True:
            errors.append(f"governance.{tk} must be true")
    for k, v in gov.items():
        if k in ("draftOnly", "duplicateAvoidedViaPivot", "all18TokensStrictlyNull"):
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    return errors


def validate_runtime_values(values: dict[str, str | None], manifest: dict | None = None) -> list[str]:
    m = manifest or load_manifest()
    errors: list[str] = []
    token_specs = {t["token"]: t for t in m["tokens"]}
    forbidden = m["crossTokenInvariants"]["forbiddenValuePatterns"]

    for token_name, spec in token_specs.items():
        if token_name not in values:
            errors.append(f"missing runtime value for {token_name}")
            continue
        val = values[token_name]
        if val is None or not isinstance(val, str) or not val.strip():
            errors.append(f"runtime value for {token_name} is null or empty")
            continue
        for bad in forbidden:
            if bad in val:
                errors.append(f"runtime value for {token_name} contains forbidden pattern {bad!r}")
        if not re.match(spec["validationRegex"], val):
            errors.append(f"runtime value for {token_name}={val!r} failed regex {spec['validationRegex']!r}")

    extra_keys = set(values.keys()) - set(token_specs.keys())
    if extra_keys:
        errors.append(f"unknown runtime value keys: {sorted(extra_keys)}")

    # Unified cutover date invariant (placeholder 12 decision)
    date_keys = m["crossTokenInvariants"]["unifiedCutoverDateTokens"]
    date_vals = [values.get(k) for k in date_keys]
    if all(isinstance(v, str) for v in date_vals) and len(set(date_vals)) != 1:
        errors.append(f"unified cutover date mismatch across {date_keys}: {date_vals}")

    return errors


def run_substitution(
    target_dir: pathlib.Path,
    values: dict[str, str | None],
    apply_changes: bool = False,
    manifest: dict | None = None,
) -> tuple[list[str], dict[str, int]]:
    m = manifest or load_manifest()
    errors = validate_runtime_values(values, m)
    if errors:
        return errors, {}

    counts: dict[str, int] = {}
    for fp in sorted(target_dir.rglob("*")):
        if not fp.is_file() or fp.suffix.lower() not in (".md", ".html", ".json", ".txt", ".yml", ".yaml"):
            continue
        original = fp.read_text(encoding="utf-8")
        updated = original
        replaced = 0
        for tok, val in values.items():
            assert isinstance(val, str)
            n = updated.count(tok)
            if n:
                updated = updated.replace(tok, val)
                replaced += n
        leftover = UNRESOLVED_TOKEN_RE.findall(updated)
        if leftover:
            errors.append(f"{fp.relative_to(target_dir)}: unresolved tokens remain: {sorted(set(leftover))}")
            continue
        if replaced > 0:
            counts[str(fp.relative_to(target_dir))] = replaced
            if apply_changes:
                fp.write_text(updated, encoding="utf-8")

    return errors, counts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fail-closed 18 null-token runtime substitution & verification runner.")
    parser.add_argument("--verify-manifest", action="store_true", help="Verify manifest integrity and strict null preservation")
    parser.add_argument("--values-json", type=pathlib.Path, default=None, help="Path to runtime token values JSON")
    parser.add_argument("--target-dir", type=pathlib.Path, default=None, help="Directory of files to substitute")
    parser.add_argument("--apply", action="store_true", help="Write substituted files in place (default is dry-run)")
    args = parser.parse_args(argv)

    if args.verify_manifest or (args.values_json is None and args.target_dir is None):
        errs = verify_manifest()
        if errs:
            for e in errs:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        print("PASS (manifest): 18/18 null tokens, 6 groups, 0 duplicates, 0 missing, all strictly null, governance intact.")
        if args.values_json is None:
            return 0

    if args.values_json is None or args.target_dir is None:
        print("FAIL: --values-json and --target-dir are both required for substitution.", file=sys.stderr)
        return 2

    values = json.loads(args.values_json.read_text(encoding="utf-8"))
    errs, counts = run_substitution(args.target_dir, values, apply_changes=args.apply)
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    mode = "apply" if args.apply else "dry-run"
    print(f"PASS ({mode}): replaced {sum(counts.values())} occurrences across {len(counts)} files; 0 unresolved tokens.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
