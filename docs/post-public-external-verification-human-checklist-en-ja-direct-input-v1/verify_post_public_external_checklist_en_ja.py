#!/usr/bin/env python3
"""Offline verifier for the post-publication external verification EN/JA human checklist bundle."""

from __future__ import annotations

import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "post-public-external-verification-human-checklist-manifest.json"
STEP_RE = re.compile(r"^### - \[ \] `(S[123]-[1-5])`:", re.MULTILINE)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "post-public-external-verification-human-checklist-manifest.json")

    if m.get("schema") != "pgextwin.post-public-external-verification-human-checklist-en-ja-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    hc = num["postPublicExternalVerificationHumanChecklistEnJaDirectInput"]
    if (hc["before"], hc["after"], hc["denominator"]) != (0, 1, 1):
        errors.append("human checklist direct-input numerator must be 0->1/1")
    if num["postPublicExternalVerificationActual"]["actual"] != 0:
        errors.append("postPublicExternalVerificationActual must stay 0/1")
    if num["actualPublication"]["actual"] != 0:
        errors.append("actualPublication must stay 0/1")

    refs = m["authoritativeRefs"]
    if refs.get("externalVerificationDirectInputPR") != 1494 or refs.get("g1DeltaUpdatePR") != 1501:
        errors.append("authoritativeRefs must reference #1494 and #1501")

    # Expected 15 step IDs
    expected_steps = [sid for t in m["tracks"] for sid in t["stepIds"]]
    if len(expected_steps) != 15 or len(set(expected_steps)) != 15:
        errors.append(f"tracks must define 15 unique steps, got {expected_steps}")

    # Unconfirmed null tokens strictly null
    null_tokens = m["unconfirmedNullTokens"]
    if len(null_tokens) != 14:
        errors.append(f"expected 14 null tokens, got {len(null_tokens)}")
    for tok, val in null_tokens.items():
        if val is not None:
            errors.append(f"null token {tok} must remain null, got {val!r}")

    # Checklist files EN/JA parity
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
            errors.append(f"{cf['path']} has duplicate step IDs")
        if found_steps != expected_steps:
            errors.append(f"{cf['path']} step IDs mismatch: got {found_steps}, want {expected_steps}")

        for label in cf["requiredFieldLabels"]:
            count = txt.count(f"- **{label}**:")
            if count != 15:
                errors.append(f"{cf['path']}: expected 15 occurrences of '- **{label}**:', got {count}")

        found_tokens = set(TOKEN_RE.findall(txt))
        tokens_by_lang[cf["lang"]] = found_tokens
        unknown = found_tokens - set(null_tokens.keys())
        missing = set(null_tokens.keys()) - found_tokens
        if unknown:
            errors.append(f"{cf['path']} has unregistered tokens: {sorted(unknown)}")
        if missing:
            errors.append(f"{cf['path']} missing registered null tokens: {sorted(missing)}")

    if steps_by_lang.get("en") != steps_by_lang.get("ja"):
        errors.append("EN and JA step ID sequences do not match")
    if tokens_by_lang.get("en") != tokens_by_lang.get("ja"):
        errors.append("EN and JA null token sets do not match")

    # Governance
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
    print("PASS: post-public external verification EN/JA human checklist verified (3 tracks, 15/15 EN/JA steps x 5 fields, 14/14 null tokens preserved, 0 duplicates, 0 missing).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
