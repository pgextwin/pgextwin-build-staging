#!/usr/bin/env python3
"""Offline verifier for the CLI 1.0 EN/JA Release Notes direct-input bundle."""

from __future__ import annotations

import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "cli-v1-release-notes-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
FORBIDDEN_TEXT = ("mailto:", "--lang", "--force", "--overwrite")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "cli-v1-release-notes-manifest.json")

    if m.get("schema") != "pgextwin.cli-v1-release-notes-en-ja-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    rn = num["cliV1ReleaseNotesDirectInput"]
    if (rn["before"], rn["after"], rn["denominator"]) != (0, 1, 1):
        errors.append("cliV1ReleaseNotesDirectInput must be 0->1/1")
    if num["cliCandidateCompleteActual"]["actual"] != 0:
        errors.append("cliCandidateCompleteActual must stay 0/1")
    if num["cleanProductionAppliedDocs"]["actual"] != 0:
        errors.append("cleanProductionAppliedDocs must stay 0/68")
    if num["actualGithubReleaseCreated"]["actual"] != 0:
        errors.append("actualGithubReleaseCreated must stay 0/1")

    refs = m["authoritativeRefs"]
    if refs.get("cliHelpErrorCopy4CommandsPR") != 1503 or refs.get("cliProductionResidualPR") != 1498 or refs.get("cliMechanicalInputPR") != 1441:
        errors.append("authoritativeRefs must reference #1503, #1498, and #1441")

    # Unconfirmed null tokens strictly null
    null_tokens = m["unconfirmedNullTokens"]
    if len(null_tokens) != 10:
        errors.append(f"expected 10 unconfirmed null tokens, got {len(null_tokens)}")
    for tok, info in null_tokens.items():
        if info.get("value") is not None:
            errors.append(f"null token {tok} must remain null, got {info.get('value')!r}")
        if not info.get("resolutionCondition"):
            errors.append(f"null token {tok} missing resolutionCondition")

    # Draft files EN/JA parity
    drafts = m["draftFiles"]
    langs = [d["lang"] for d in drafts]
    if langs != ["en", "ja"] or len(set(langs)) != 2:
        errors.append(f"draftFiles languages must be ['en', 'ja'], got {langs}")

    token_sets: dict[str, set[str]] = {}
    heading_counts: dict[str, int] = {}
    for d in drafts:
        fp = bundle_dir / d["path"]
        if not fp.is_file():
            errors.append(f"missing draft file: {d['path']}")
            continue
        txt = fp.read_text(encoding="utf-8")
        for bad in FORBIDDEN_TEXT:
            if bad in txt:
                errors.append(f"{d['path']} contains forbidden text {bad!r}")
        headings = [line for line in txt.splitlines() if line.startswith("## ")]
        heading_counts[d["lang"]] = len(headings)
        if len(headings) != d["sectionCount"]:
            errors.append(f"{d['path']} sectionCount={len(headings)} != {d['sectionCount']}")

        # Required grounded facts in both EN and JA
        for needle in (
            "63",
            "296",
            "15–19",
            "83/83",
            "29",
            "list",
            "download",
            "verify",
            "install",
            "install_apply_not_available",
            "pgextwin.cli.result/v1",
            "pgextwin.download.receipt/v1",
            "90",
            "7",
        ):
            if needle not in txt:
                errors.append(f"{d['path']} missing required grounded fact {needle!r}")

        found_tokens = set(TOKEN_RE.findall(txt))
        token_sets[d["lang"]] = found_tokens
        unknown = found_tokens - set(null_tokens.keys())
        missing_toks = set(null_tokens.keys()) - found_tokens
        if unknown:
            errors.append(f"{d['path']} contains unregistered tokens: {sorted(unknown)}")
        if missing_toks:
            errors.append(f"{d['path']} missing registered null tokens: {sorted(missing_toks)}")

    if "en" in token_sets and "ja" in token_sets and token_sets["en"] != token_sets["ja"]:
        errors.append("EN and JA draft token sets do not match")
    if "en" in heading_counts and "ja" in heading_counts and heading_counts["en"] != heading_counts["ja"]:
        errors.append("EN and JA section counts do not match")

    # Governance
    gov = m["governance"]
    true_keys = ("draftOnly", "realContractOnlyNoOverpromising", "allUnconfirmedValuesStrictlyNull")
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
    print("PASS: CLI 1.0 EN/JA Release Notes verified (EN/JA 7-section parity, 10/10 null tokens matched & preserved, 0 duplicates, 0 missing).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
