#!/usr/bin/env python3
"""Offline verifier for the SEO 6 external measures EN/JA human-executable checklist bundle."""

from __future__ import annotations

import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "seo-6-human-checklist-manifest.json"
STEP_RE = re.compile(r"^### - \[ \] `(SEO-[1-6])`:", re.MULTILINE)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "seo-6-human-checklist-manifest.json")

    if m.get("schema") != "pgextwin.seo-6-external-measures-human-checklist-en-ja-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    sc = num["seo6HumanChecklistEnJaDirectInput"]
    if (sc["before"], sc["after"], sc["denominator"]) != (0, 1, 1):
        errors.append("seo6HumanChecklistEnJaDirectInput must be 0->1/1")
    if (num["seo6ExternalMeasuresActualExecuted"]["actual"], num["seo6ExternalMeasuresActualExecuted"]["denominator"]) != (0, 6):
        errors.append("seo6ExternalMeasuresActualExecuted must stay 0/6")

    refs = m["authoritativeRefs"]
    if refs.get("seo6DirectInputPackPR") != 1419 or refs.get("recreatedPr1419") is not False:
        errors.append("authoritativeRefs must reference #1419 without recreation")

    measures = m["measures"]
    expected_steps = [x["stepId"] for x in measures]
    expected_slugs = [x["slug"] for x in measures]
    if expected_steps != [f"SEO-{i}" for i in range(1, 7)]:
        errors.append(f"unexpected measure stepIds: {expected_steps}")
    if expected_slugs != [
        "google-search-console",
        "bing-webmaster-tools",
        "analytics",
        "winget",
        "scoop",
        "awesome-postgres",
    ]:
        errors.append(f"unexpected measure slugs: {expected_slugs}")

    null_tokens = m["unconfirmedNullTokens"]
    if len(null_tokens) != 10:
        errors.append(f"expected 10 null tokens, got {len(null_tokens)}")
    for tok, val in null_tokens.items():
        if val is not None:
            errors.append(f"null token {tok} must remain null, got {val!r}")

    files = m["checklistFiles"]
    if [f["lang"] for f in files] != ["en", "ja"]:
        errors.append("checklistFiles must cover ['en', 'ja']")

    steps_by_lang: dict[str, list[str]] = {}
    tokens_by_lang: dict[str, set[str]] = {}
    for cf in files:
        fp = bundle_dir / cf["path"]
        if not fp.is_file():
            errors.append(f"missing checklist file: {cf['path']}")
            continue
        txt = fp.read_text(encoding="utf-8")
        found_steps = STEP_RE.findall(txt)
        steps_by_lang[cf["lang"]] = found_steps
        if len(found_steps) != len(set(found_steps)):
            errors.append(f"{cf['path']} contains duplicate SEO step IDs")
        if found_steps != expected_steps:
            errors.append(f"{cf['path']} step IDs mismatch: got {found_steps}, want {expected_steps}")
        for slug in expected_slugs:
            if slug not in txt:
                errors.append(f"{cf['path']} missing measure slug {slug!r}")
        for label in cf["requiredFieldLabels"]:
            count = txt.count(f"- **{label}**:")
            if count != 6:
                errors.append(f"{cf['path']}: expected 6 occurrences of '- **{label}**:', got {count}")
        found_tokens = set(TOKEN_RE.findall(txt))
        tokens_by_lang[cf["lang"]] = found_tokens
        unknown = found_tokens - set(null_tokens.keys())
        missing = set(null_tokens.keys()) - found_tokens
        if unknown:
            errors.append(f"{cf['path']} has unregistered tokens: {sorted(unknown)}")
        if missing:
            errors.append(f"{cf['path']} missing registered null tokens: {sorted(missing)}")

    if steps_by_lang.get("en") != steps_by_lang.get("ja"):
        errors.append("EN and JA step sequences do not match")
    if tokens_by_lang.get("en") != tokens_by_lang.get("ja"):
        errors.append("EN and JA null token sets do not match")

    gov = m["governance"]
    true_keys = ("draftOnly", "enJaParityVerified", "allUnconfirmedValuesStrictlyNull")
    for k in true_keys:
        if gov.get(k) is not True:
            errors.append(f"governance.{k} must be true")
    for k, v in gov.items():
        if k in true_keys:
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    return errors


def main() -> int:
    errors = verify_bundle()
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: SEO 6 external measures EN/JA human checklist verified (6/6 measures x 6 fields, 10/10 null tokens preserved, 0 duplicates, 0 missing, live SEO 0/6).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
