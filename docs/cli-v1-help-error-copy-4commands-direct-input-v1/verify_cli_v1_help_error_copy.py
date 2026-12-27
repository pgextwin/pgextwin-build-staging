#!/usr/bin/env python3
"""Offline verifier for the CLI 1.0 4-command EN/JA help & error copy direct-input bundle."""

from __future__ import annotations

import json
import pathlib
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "cli-v1-help-error-copy-manifest.json"

EXPECTED_COMMANDS = ["list", "download", "verify", "install"]
REQUIRED_NULL_KEYS = [
    "CLI_EXE_URL",
    "CLI_RELEASE_DOWNLOAD_URL",
    "CLI_RELEASE_TAG",
    "CLI_RELEASE_VERSION",
    "CLI_SHA256",
    "CLI_VERSION",
    "SIGNED_FEED_ENDPOINT_URL",
    "EXIT_CODE_SPEC_URL",
    "JSON_SCHEMA_URL",
    "catalogRepositoryId",
    "buildRepositoryId",
    "offlineTrustRootSha256",
    "cliLocaleSelectionMechanism",
]
FORBIDDEN_FABRICATED_OPTIONS = ("--lang", "--locale", "--force", "--overwrite", "--yes")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "cli-v1-help-error-copy-manifest.json")

    if m.get("schema") != "pgextwin.cli-v1-help-error-copy-4commands-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    cnum = num["cliHelpErrorCopyDirectInputCommands"]
    if (cnum["before"], cnum["after"], cnum["denominator"]) != (0, 4, 4):
        errors.append("cliHelpErrorCopyDirectInputCommands must be 0->4/4")
    if num["cliCandidateCompleteActual"]["actual"] != 0:
        errors.append("cliCandidateCompleteActual must stay 0/1")
    if num["cleanProductionAppliedDocs"]["actual"] != 0:
        errors.append("cleanProductionAppliedDocs must stay 0/68")

    refs = m["authoritativeRefs"]
    if refs.get("cliProductionResidualPR") != 1498 or refs.get("cliMechanicalInputPR") != 1441:
        errors.append("authoritativeRefs must reference #1498 and #1441")
    if refs.get("publicDocs68IntegratedPR") != 1493 or refs.get("websiteErrorDocsPR") != 1347:
        errors.append("authoritativeRefs must reference #1493 and #1347 for non-duplication")

    # Commands: exact 4, zero duplicates, zero missing, EN/JA parity, no fabricated options
    cmds = m["commands"]
    seen_cmds: list[str] = []
    for entry in cmds:
        cname = entry["command"]
        if cname in seen_cmds:
            errors.append(f"duplicate command: {cname}")
        seen_cmds.append(cname)
        hc = entry["helpCopy"]
        if not hc.get("en") or not hc.get("ja"):
            errors.append(f"command {cname}: missing EN or JA helpCopy")
        for opt in entry.get("realOptions", []):
            for bad in FORBIDDEN_FABRICATED_OPTIONS:
                if bad in opt:
                    errors.append(f"command {cname}: fabricated option {bad!r} found in realOptions")
        for bad in FORBIDDEN_FABRICATED_OPTIONS:
            if bad in hc.get("en", "") or bad in hc.get("ja", ""):
                errors.append(f"command {cname}: fabricated option {bad!r} found in helpCopy")
        errs = entry.get("representativeErrors", [])
        if len(errs) < 4:
            errors.append(f"command {cname}: expected >=4 representativeErrors, got {len(errs)}")
        for e in errs:
            if not e.get("humanCopyEn") or not e.get("humanCopyJa"):
                errors.append(f"command {cname} error {e.get('code')}: missing EN/JA humanCopy")

    if seen_cmds != EXPECTED_COMMANDS:
        errors.append(f"commands mismatch: got {seen_cmds}, want {EXPECTED_COMMANDS}")

    # Exit codes and error codes consistency
    exit_table = m["exitCodeTable"]
    known_codes = {code for row in exit_table for code in row["codes"]}
    if len(exit_table) != 8 or len(known_codes) != 19:
        errors.append(f"exitCodeTable counts mismatch: exitCodes={len(exit_table)}, errorCodes={len(known_codes)}")
    for entry in cmds:
        for e in entry["representativeErrors"]:
            if e["code"] not in known_codes:
                errors.append(f"command {entry['command']}: unknown error code {e['code']!r}")

    # Unconfirmed values strictly null
    null_reg = m["unconfirmedValuesNullRegistry"]
    for key in REQUIRED_NULL_KEYS:
        if key not in null_reg:
            errors.append(f"missing required null registry key: {key}")
        else:
            if null_reg[key].get("value") is not None:
                errors.append(f"unconfirmedValuesNullRegistry.{key}.value must remain null, got {null_reg[key].get('value')!r}")
            if not null_reg[key].get("resolutionCondition"):
                errors.append(f"unconfirmedValuesNullRegistry.{key} missing resolutionCondition")

    # Coverage summary
    cov = m["coverageSummary"]
    if cov["duplicateCommandCount"] != 0 or cov["missingCommandCount"] != 0 or cov["commandCount"] != 4:
        errors.append("coverageSummary command/duplicate/missing counts invalid")
    if cov["unconfirmedNullFieldsCount"] != len(null_reg):
        errors.append("coverageSummary.unconfirmedNullFieldsCount mismatch")

    # Governance
    gov = m["governance"]
    true_keys = (
        "draftOnly",
        "realContractOnlyNoFabricatedOptions",
        "noDuplicationOfPr1493OrPr1347",
        "allUnconfirmedValuesStrictlyNull",
    )
    for k in true_keys:
        if gov.get(k) is not True:
            errors.append(f"governance.{k} must be true")
    for k, v in gov.items():
        if k in true_keys:
            continue
        if v is not False:
            errors.append(f"governance.{k} must be false, got {v!r}")

    # Companion doc check
    doc_path = bundle_dir / "CLI-V1-HELP-ERROR-COPY-EN-JA.md"
    if not doc_path.is_file():
        errors.append("missing CLI-V1-HELP-ERROR-COPY-EN-JA.md")
    else:
        txt = doc_path.read_text(encoding="utf-8")
        for needle in ("list", "download", "verify", "install", "#1498", "#1441", "#1493", "#1347", "pgextwin.cli.result/v1"):
            if needle not in txt:
                errors.append(f"CLI-V1-HELP-ERROR-COPY-EN-JA.md missing {needle}")

    return errors


def main() -> int:
    errors = verify_bundle()
    if errors:
        for e in errors:
            print(f"FAIL: {e}", file=sys.stderr)
        return 1
    print("PASS: CLI 1.0 4-command EN/JA help & error copy verified (4/4 commands, 0 duplicates, 0 missing, 13 null fields preserved).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
