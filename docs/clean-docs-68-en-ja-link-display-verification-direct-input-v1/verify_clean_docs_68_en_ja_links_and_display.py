#!/usr/bin/env python3
"""Offline mechanical verifier for 68 public docs / 84 write slots (EN/JA links, cross-repo URLs, display & token-zero)."""

import argparse
import json
import posixpath
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
BUILD_ABS_RE = re.compile(r"^https://github\.com/pgextwin/build/blob/main/(.+)$")


def verify_applied_dirs(manifest: dict, build_dir: Path, catalog_dir: Path, allow_null_tokens: bool = False) -> dict:
    errors = []
    checked_slots = 0
    checked_rel_links = 0
    checked_cross_repo_urls = 0
    remaining_tokens_found = set()

    specs = manifest["slotVerificationSpecs"]
    all_slot_repo_paths = {(s["repo"], s["path"]) for s in specs}
    live_allowed = {
        repo: set(paths) for repo, paths in manifest["liveRepoAllowedTargets"].items()
    }
    build_paths = {s["path"] for s in specs if s["repo"] == "pgextwin/build-clean-candidate"} | live_allowed["pgextwin/build-clean-candidate"]

    repo_dirs = {
        "pgextwin/build-clean-candidate": build_dir,
        "pgextwin/catalog-clean-candidate": catalog_dir,
    }

    for s in specs:
        sid = s["slotId"]
        repo = s["repo"]
        rel_path = s["path"]
        target_file = repo_dirs[repo] / rel_path
        if not target_file.is_file():
            errors.append({"slotId": sid, "check": "file_exists", "detail": f"Missing file: {target_file}"})
            continue
        checked_slots += 1
        text = target_file.read_text(encoding="utf-8")
        lines = text.splitlines()

        # 1. Token zero check (strict after cutover)
        toks = sorted(set(TOKEN_RE.findall(text)))
        remaining_tokens_found.update(toks)
        if not allow_null_tokens and toks:
            errors.append({"slotId": sid, "check": "null_token_zero", "detail": f"Unresolved tokens remain: {toks}"})
        if not allow_null_tokens and ("{{" in text or "}}" in text):
            errors.append({"slotId": sid, "check": "braces_zero", "detail": "Raw {{ or }} remains"})

        # 2. No personal email check
        if "mailto:" in text or "@" in text:
            errors.append({"slotId": sid, "check": "no_personal_email", "detail": "Personal email or mailto: detected"})

        # 3. Heading & code fence display check
        in_fence = False
        has_h1 = False
        for ln in lines:
            if ln.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if not in_fence:
                hm = HEADING_RE.match(ln)
                if hm and len(hm.group(1)) == 1:
                    has_h1 = True
        if in_fence:
            errors.append({"slotId": sid, "check": "code_fence_balance", "detail": "Unclosed ``` code block"})
        if not has_h1:
            errors.append({"slotId": sid, "check": "h1_present", "detail": "Missing H1 heading"})

        # 4. EN/JA counterpart link, relative links, and cross-repo build URLs
        cur_dir = posixpath.dirname(rel_path)
        expected_cp = s["expectedCounterpartRelLink"]
        cp_found = False

        for m in MD_LINK_RE.finditer(text):
            href = m.group(2).strip()
            if href == expected_cp:
                cp_found = True
            if href.startswith(("#", "{{", "mailto:")):
                continue
            bm = BUILD_ABS_RE.match(href)
            if bm:
                bpath = bm.group(1).split("#")[0]
                if bpath not in build_paths or not (build_dir / bpath).is_file():
                    errors.append({"slotId": sid, "check": "cross_repo_build_url", "detail": f"Missing build target: {bpath}"})
                checked_cross_repo_urls += 1
                continue
            if href.startswith(("http://", "https://")):
                continue
            href_clean = href.split("#")[0].split("?")[0]
            if not href_clean:
                continue
            resolved = posixpath.normpath(posixpath.join(cur_dir, href_clean))
            if (repo, resolved) not in all_slot_repo_paths and resolved not in live_allowed[repo]:
                errors.append({"slotId": sid, "check": "relative_link", "detail": f"Broken relative link: {href} -> {resolved}"})
            elif not (repo_dirs[repo] / resolved).is_file():
                errors.append({"slotId": sid, "check": "relative_link_file", "detail": f"Target file absent on disk: {resolved}"})
            checked_rel_links += 1

        if not cp_found:
            errors.append({"slotId": sid, "check": "en_ja_counterpart_link", "detail": f"Missing counterpart link: {expected_cp}"})

    return {
        "passed": len(errors) == 0,
        "checkedSlots": checked_slots,
        "expectedSlots": len(specs),
        "checkedRelativeLinks": checked_rel_links,
        "checkedCrossRepoBuildUrls": checked_cross_repo_urls,
        "remainingTokensFound": sorted(remaining_tokens_found),
        "errorCount": len(errors),
        "errors": errors,
    }


def main():
    ap = argparse.ArgumentParser(description="Verify applied clean build/catalog docs (68 docs / 84 slots).")
    ap.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parent / "en-ja-link-display-verification-manifest.json")
    ap.add_argument("--build-dir", type=Path, required=True)
    ap.add_argument("--catalog-dir", type=Path, required=True)
    ap.add_argument("--allow-uninjected-null-tokens", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
    result = verify_applied_dirs(manifest, args.build_dir, args.catalog_dir, allow_null_tokens=args.allow_uninjected_null_tokens)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    sys.exit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
