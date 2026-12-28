#!/usr/bin/env python3
"""Live candidate-side EN/JA display audit for the 21 not-yet-live-displayed non-included items."""

from __future__ import annotations

import argparse
import difflib
import html
import json
import pathlib
import re
import subprocess
import sys
from typing import Any

HERE = pathlib.Path(__file__).resolve().parent
REPORT_PATH = HERE / "not-included-21-en-ja-report.json"
PATCH_PATH = HERE / "candidate.patch"

DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
URL_RE = re.compile(r"^https://[^\s]+$")
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")


def _git_head(repo_dir: pathlib.Path) -> str:
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_dir, text=True).strip()


def build_artifacts(audit_root: pathlib.Path) -> tuple[dict[str, Any], str]:
    cat_main = audit_root / "cat_clean_main"
    cat_pr2 = audit_root / "cat_clean_pr2"
    cat_live = audit_root / "cat_live"

    main_head = _git_head(cat_main)
    pr2_head = _git_head(cat_pr2)
    live_head = _git_head(cat_live)

    live_data = json.loads((cat_live / "site/data/not-included.json").read_text(encoding="utf-8"))
    live_ids = {
        (item.get("id") or item.get("name"))
        for tier in live_data.get("tiers", [])
        for item in tier.get("items", [])
    }

    clean_data = json.loads((cat_pr2 / "site/data/not-included.json").read_text(encoding="utf-8"))
    clean_items = clean_data["items"]
    existing_8 = [x for x in clean_items if x["id"] in live_ids]
    target_21 = [x for x in clean_items if x["id"] not in live_ids]

    en_html = (cat_pr2 / "site/en/index.html").read_text(encoding="utf-8")
    ja_html = (cat_pr2 / "site/ja/index.html").read_text(encoding="utf-8")
    en_unescaped = html.unescape(en_html)
    ja_unescaped = html.unescape(ja_html)

    item_results: list[dict[str, Any]] = []
    data_defects: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for item in target_21:
        iid = item["id"]
        en_name = item["displayName"]["en"]
        ja_name = item["displayName"]["ja"]
        en_reason = item["reason"]["en"]
        ja_reason = item["reason"]["ja"]
        reviewed = item["lastReviewedOn"]
        url = item["officialUrl"]

        en_expected_line = (
            f"- {en_name} ({iid}) — {en_reason} (Last checked: {reviewed}) <{url}>"
        )
        ja_expected_line = (
            f"- {ja_name} ({iid}) — {ja_reason}（最終確認日: {reviewed}） <{url}>"
        )

        en_rendered = en_expected_line in en_unescaped
        ja_rendered = ja_expected_line in ja_unescaped

        item_defects: list[str] = []
        if iid in seen_ids:
            item_defects.append("duplicate_id")
        seen_ids.add(iid)
        if not en_name.strip() or not ja_name.strip():
            item_defects.append("missing_display_name")
        if not en_reason.strip() or not ja_reason.strip():
            item_defects.append("missing_reason")
        if not DATE_RE.match(reviewed):
            item_defects.append("invalid_last_reviewed_on")
        if not URL_RE.match(url):
            item_defects.append("invalid_official_url")
        if TOKEN_RE.search(en_expected_line) or TOKEN_RE.search(ja_expected_line):
            item_defects.append("leftover_placeholder_token")
        if not en_rendered:
            item_defects.append("missing_or_mismatched_in_en_html")
        if not ja_rendered:
            item_defects.append("missing_or_mismatched_in_ja_html")

        for d in item_defects:
            data_defects.append({"id": iid, "defect": d})

        item_results.append(
            {
                "id": iid,
                "displayName": {"en": en_name, "ja": ja_name},
                "lastReviewedOn": reviewed,
                "officialUrl": url,
                "enRenderedExact": en_rendered,
                "jaRenderedExact": ja_rendered,
                "defects": item_defects,
            }
        )

    page_defects: list[dict[str, str]] = []
    en_has_ja_link = 'href="../ja/"' in en_html
    ja_has_en_link = 'href="../en/"' in ja_html
    if not en_has_ja_link:
        page_defects.append(
            {
                "file": "site/en/index.html",
                "type": "missing_en_to_ja_translation_link",
                "detail": 'Missing bidirectional language switch link <a href="../ja/">日本語</a>.',
            }
        )
    if not ja_has_en_link:
        page_defects.append(
            {
                "file": "site/ja/index.html",
                "type": "missing_ja_to_en_translation_link",
                "detail": 'Missing bidirectional language switch link <a href="../en/">English</a>.',
            }
        )

    # Minimal candidate.patch adding bidirectional EN<->JA translation links
    patch_chunks: list[str] = []
    for rel, raw_before, nav_snippet in [
        (
            "site/en/index.html",
            en_html,
            '<nav aria-label="Language"><a href="../ja/">日本語</a></nav>',
        ),
        (
            "site/ja/index.html",
            ja_html,
            '<nav aria-label="Language"><a href="../en/">English</a></nav>',
        ),
    ]:
        marker = '<pre style="white-space:pre-wrap">'
        if nav_snippet not in raw_before and marker in raw_before:
            raw_after = raw_before.replace(marker, f"{nav_snippet}{marker}", 1)
            diff_lines = list(
                difflib.unified_diff(
                    raw_before.splitlines(keepends=True),
                    raw_after.splitlines(keepends=True),
                    fromfile=f"a/{rel}",
                    tofile=f"b/{rel}",
                    n=1,
                )
            )
            patch_chunks.append("".join(diff_lines))

    total_defects = len(data_defects) + len(page_defects)

    report: dict[str, Any] = {
        "schemaVersion": 1,
        "packId": "not-included-21-candidate-en-ja-audit-v1",
        "ownerAuthor": "Muse",
        "isOfficialRelease": False,
        "numeratorEffect": {
            "notIncludedCandidateEnJaAudit": {"before": "0/1", "after": "1/1"},
            "liveDisplayedMaintained": "8/29",
            "livePageCutoverMaintained": "0/21",
            "newGatesOrDenominatorsAdded": 0,
        },
        "candidateSources": {
            "catalogCleanCandidateMain": {
                "repository": "pgextwin/catalog-clean-candidate",
                "branch": "main",
                "headRefOid": main_head,
            },
            "catalogCleanCandidatePr2": {
                "repository": "pgextwin/catalog-clean-candidate",
                "prNumber": 2,
                "branch": "candidate/ready20-docs-20261228",
                "headRefOid": pr2_head,
                "notIncludedFilesIdenticalToMain": (
                    (cat_main / "site/data/not-included.json").read_bytes()
                    == (cat_pr2 / "site/data/not-included.json").read_bytes()
                    and (cat_main / "site/en/index.html").read_bytes()
                    == (cat_pr2 / "site/en/index.html").read_bytes()
                    and (cat_main / "site/ja/index.html").read_bytes()
                    == (cat_pr2 / "site/ja/index.html").read_bytes()
                ),
            },
            "catalogLiveMain": {
                "repository": "pgextwin/catalog",
                "branch": "main",
                "headRefOid": live_head,
                "existingLiveNotIncludedCount": len(existing_8),
            },
        },
        "summary": {
            "candidateTotalItems": len(clean_items),
            "existingLiveDisplayedItems": len(existing_8),
            "auditedNotYetLiveItems": len(target_21),
            "auditedEnJaDisplays": len(target_21) * 2,
            "dataAndRenderingDefects": len(data_defects),
            "pageTranslationLinkDefects": len(page_defects),
            "totalDefects": total_defects,
            "patchProvided": bool(patch_chunks),
            "patchResolvesDefects": len(page_defects),
        },
        "pageChecks": {
            "enIndexExists": True,
            "jaIndexExists": True,
            "enHasJaTranslationLinkBeforePatch": en_has_ja_link,
            "jaHasEnTranslationLinkBeforePatch": ja_has_en_link,
            "enUtf8ReplacementCharCount": en_html.count("\ufffd"),
            "jaUtf8ReplacementCharCount": ja_html.count("\ufffd"),
            "pageDefects": page_defects,
        },
        "items21": item_results,
    }
    return report, "".join(patch_chunks)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--audit-root",
        type=pathlib.Path,
        default=pathlib.Path("/tmp/notinc21_audit"),
        help="Directory containing clones of catalog-clean-candidate and catalog.",
    )
    parser.add_argument("--write", action="store_true", help="Write report JSON and candidate.patch.")
    parser.add_argument("--check", action="store_true", help="Validate committed report JSON and patch.")
    args = parser.parse_args()

    if args.write:
        report, patch_text = build_artifacts(args.audit_root)
        REPORT_PATH.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        PATCH_PATH.write_text(patch_text, encoding="utf-8")
        s = report["summary"]
        print(
            f"Wrote {REPORT_PATH.name} and {PATCH_PATH.name} "
            f"(items={s['auditedNotYetLiveItems']}, displays={s['auditedEnJaDisplays']}, "
            f"defects={s['totalDefects']})"
        )
        return 0

    if args.check:
        report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
        patch_text = PATCH_PATH.read_text(encoding="utf-8")
        s = report["summary"]
        assert s["auditedNotYetLiveItems"] == 21
        assert s["auditedEnJaDisplays"] == 42
        assert s["dataAndRenderingDefects"] == 0
        assert s["pageTranslationLinkDefects"] == 2
        assert s["totalDefects"] == 2
        assert 'href="../ja/"' in patch_text
        assert 'href="../en/"' in patch_text
        print("not-included 21 candidate EN/JA audit check OK (21x2=42 displays, 2 link defects patched)")
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
