#!/usr/bin/env python3
"""Read-only Phase B 2-repo verification script (pre-cutover or post-cutover).

Strictly read-only: only invokes `gh api` GET endpoints. Performs zero mutations.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

MANIFEST_PATH = Path(__file__).resolve().parent / "phase-b-post-verify-and-rollback.json"


def gh_api_get(endpoint: str):
    res = subprocess.run(["gh", "api", endpoint], capture_output=True, text=True)
    if res.returncode != 0:
        return None, res.stderr.strip()
    return json.loads(res.stdout), None


def verify(mode: str) -> dict:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    repos = manifest["repositories"]
    checks = []
    all_ok = True

    for key, spec in repos.items():
        target_name = spec["pre_name"] if mode == "pre-cutover" else spec["post_name"]
        expected_vis = spec["pre_visibility"] if mode == "pre-cutover" else spec["post_visibility"]
        expected_priv = spec["pre_private"] if mode == "pre-cutover" else spec["post_private"]

        info, err = gh_api_get(f"repos/{target_name}")
        if err or info is None:
            checks.append({"repo_key": key, "target_name": target_name, "ok": False, "error": err})
            all_ok = False
            continue

        br, br_err = gh_api_get(f"repos/{target_name}/branches/{info['default_branch']}")
        head_sha = br["commit"]["sha"] if (br and not br_err) else None

        ok = (
            info.get("id") == spec["id"]
            and info.get("full_name") == target_name
            and info.get("visibility") == expected_vis
            and info.get("private") is expected_priv
            and head_sha is not None
        )
        if not ok:
            all_ok = False

        checks.append({
            "repo_key": key,
            "target_name": target_name,
            "expected_id": spec["id"],
            "actual_id": info.get("id"),
            "expected_visibility": expected_vis,
            "actual_visibility": info.get("visibility"),
            "archived": info.get("archived"),
            "has_pages": info.get("has_pages"),
            "head_sha": head_sha,
            "ok": ok,
        })

    if mode == "pre-cutover":
        for dev_name in ("pgextwin/build-dev", "pgextwin/catalog-dev"):
            info, _ = gh_api_get(f"repos/{dev_name}")
            absent = info is None
            if not absent:
                all_ok = False
            checks.append({
                "repo_key": f"collision_{dev_name}",
                "target_name": dev_name,
                "expected_absent": True,
                "actual_absent": absent,
                "ok": absent,
            })

    return {
        "mode": mode,
        "read_only": True,
        "all_ok": all_ok,
        "checks": checks,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only Phase B 2-repo verifier")
    parser.add_argument("--mode", choices=("pre-cutover", "post-cutover"), default="pre-cutover")
    args = parser.parse_args()
    report = verify(args.mode)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["all_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
