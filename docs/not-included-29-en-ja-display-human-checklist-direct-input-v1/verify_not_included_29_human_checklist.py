#!/usr/bin/env python3
"""Offline verifier for the non-included 29 items EN/JA human-executable display checklist."""

from __future__ import annotations

import json
import pathlib
import re
import sys

BUNDLE_DIR = pathlib.Path(__file__).resolve().parent
MANIFEST_PATH = BUNDLE_DIR / "not-included-29-en-ja-display-human-checklist-manifest.json"
GROUP_RE = re.compile(r"^### - \[ \] `(NI-[1-6])`:", re.MULTILINE)
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def load_manifest(path: pathlib.Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def verify_bundle(bundle_dir: pathlib.Path = BUNDLE_DIR) -> list[str]:
    errors: list[str] = []
    m = load_manifest(bundle_dir / "not-included-29-en-ja-display-human-checklist-manifest.json")

    if m.get("schema") != "pgextwin.not-included-29-en-ja-display-human-checklist-direct-input/v1":
        errors.append(f"unexpected schema: {m.get('schema')}")

    num = m["numerator"]
    hc = num["notIncluded29EnJaDisplayHumanChecklistDirectInput"]
    if (hc["before"], hc["after"], hc["denominator"]) != (0, 1, 1):
        errors.append("checklist direct-input numerator must be 0->1/1")
    if (num["notIncludedLiveDisplayedActual"]["actual"], num["notIncludedLiveDisplayedActual"]["denominator"]) != (8, 29):
        errors.append("notIncludedLiveDisplayedActual must stay 8/29")
    if (num["notIncludedLivePageSwitchedActual"]["actual"], num["notIncludedLivePageSwitchedActual"]["denominator"]) != (0, 21):
        errors.append("notIncludedLivePageSwitchedActual must stay 0/21")

    refs = m["authoritativeRefs"]
    if refs.get("notIncluded21PatchPR") != 1500 or refs.get("applyDraftBundlePR") != 1433:
        errors.append("authoritativeRefs must anchor #1500 and #1433")

    c29 = m["canonical29Ids"]
    ex8 = c29["existingDisplayed8Ids"]
    rem21 = c29["remaining21Ids"]
    ow5 = c29["separateOfficialWatch5Ids"]
    all29 = ex8 + rem21
    if len(ex8) != 8 or len(rem21) != 21 or len(all29) != 29 or len(set(all29)) != 29:
        errors.append("canonical29Ids must have 8 unique existing + 21 unique remaining = 29 unique total")
    if set(all29) & set(ow5):
        errors.append("canonical29Ids must not overlap separateOfficialWatch5Ids")
    if "pg_stat_kcache" in all29:
        errors.append("pg_stat_kcache must not appear in canonical29Ids")

    null_tokens = m["unconfirmedNullTokens"]
    if len(null_tokens) != 8:
        errors.append(f"expected 8 null tokens, got {len(null_tokens)}")
    for tok, val in null_tokens.items():
        if val is not None:
            errors.append(f"null token {tok} must remain null, got {val!r}")

    expected_groups = m["checkGroupIds"]
    files = m["checklistFiles"]
    if [f["lang"] for f in files] != ["en", "ja"]:
        errors.append("checklistFiles must cover ['en', 'ja']")

    groups_by_lang: dict[str, list[str]] = {}
    tokens_by_lang: dict[str, set[str]] = {}
    for cf in files:
        fp = bundle_dir / cf["path"]
        if not fp.is_file():
            errors.append(f"missing checklist file: {cf['path']}")
            continue
        txt = fp.read_text(encoding="utf-8")
        found_groups = GROUP_RE.findall(txt)
        groups_by_lang[cf["lang"]] = found_groups
        if found_groups != expected_groups:
            errors.append(f"{cf['path']} check groups mismatch: got {found_groups}, want {expected_groups}")
        for item_id in all29:
            if f"`{item_id}`" not in txt:
                errors.append(f"{cf['path']} missing canonical ID `{item_id}`")
        for ow_id in ow5:
            if f"`{ow_id}`" not in txt:
                errors.append(f"{cf['path']} missing official-watch-5 exclusion reference `{ow_id}`")
        found_tokens = set(TOKEN_RE.findall(txt))
        tokens_by_lang[cf["lang"]] = found_tokens
        unknown = found_tokens - set(null_tokens.keys())
        missing = set(null_tokens.keys()) - found_tokens
        if unknown:
            errors.append(f"{cf['path']} has unregistered tokens: {sorted(unknown)}")
        if missing:
            errors.append(f"{cf['path']} missing registered null tokens: {sorted(missing)}")

    if groups_by_lang.get("en") != groups_by_lang.get("ja"):
        errors.append("EN and JA check group sequences do not match")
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
    print("PASS: non-included 29 EN/JA human display checklist verified (8+21=29 IDs, 6/6 EN/JA check groups, 8/8 null tokens preserved, 0 duplicates, 0 missing, live 8/29 & switch 0/21).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
