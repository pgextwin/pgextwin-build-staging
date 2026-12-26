#!/usr/bin/env python3
"""Fail-closed producer wiring installer for pgextwin/private-prep (candidate/final-296-v1).

Wires standard package={name, platform:'windows', architecture:'x64'} and
upstream={repository, ref, version, commit} identity into the diagnostic
PACKAGE-INFO.json emitted by build/scripts/invoke-final-private-diagnostic.ps1
for all 296 slots (including all 83 NOTICE slots across 17 extensions), updates
the exact diagnostic metadata checks in notice-61-inputs.py and
plpgsql-check-inputs.py (plus their offline tests), syncs
q3c-control-roster-candidate.json, and deterministically recomputes
metadata/final-private-prep/effective-recipes.json (296/296 slots,
formalBindingCount=0).

No network access, no workflow dispatch, no formal binding, no validator edits.
"""

from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import sys
from pathlib import Path
from typing import Any

EXPECTED_BASE_HEAD = "4dae85aa636583999014a3821fd9c487fb8fb0c6"

EFFECTIVE_RECIPE_OMIT = {
    "effective_recipe_sha256",
    "actual_final_runtime_recipe_sha256",
    "runtime_input_state",
    "upstream_commit",
    "upstream_ref",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def canon(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("utf-8")


PATCHES: list[dict[str, str]] = [
    {
        "path": "build/scripts/invoke-final-private-diagnostic.ps1",
        "expected_base_sha256": "d9f143cbe1d39d67eeb4f27eb76420399a22de8a82710ad673316ba92a352d71",
        "old": (
            "# Do not call the release/Chocolatey-provenance finalizer on an EDB diagnostic.\n"
            "@{schema='pgextwin.unsigned-diagnostic-package/v1'; extension=$ext; upstreamCommit=$upCommit;\n"
            "  postgresql=@{major=$major;version=$pg[0].minor;distribution='EDB binaries';archiveSha256=$i.sdkArchiveSha256};\n"
            "  candidateHead=$head;formalBindingCount=0;runtimeExecuted=$false} | ConvertTo-Json -Depth 6 |\n"
            "  Set-Content -LiteralPath (Join-Path $stage 'PACKAGE-INFO.json') -Encoding utf8NoBOM\n"
        ),
        "new": (
            "# Do not call the release/Chocolatey-provenance finalizer on an EDB diagnostic.\n"
            "# Emit standard package/upstream identity fields alongside diagnostic provenance\n"
            "# so unchanged #664 and validate-sbom.py sidecar verification succeed while\n"
            "# formalBindingCount remains 0.\n"
            "[ordered]@{\n"
            "  schema='pgextwin.unsigned-diagnostic-package/v1'\n"
            "  extension=$ext\n"
            "  upstreamCommit=$upCommit\n"
            "  package=[ordered]@{\n"
            "    name=$ext\n"
            "    platform='windows'\n"
            "    architecture='x64'\n"
            "  }\n"
            "  upstream=[ordered]@{\n"
            "    repository=[string]$tokens.upstreamRepository\n"
            "    ref=[string]$tokens.upstreamRef\n"
            "    version=[string]$tokens.version\n"
            "    commit=$upCommit\n"
            "  }\n"
            "  postgresql=[ordered]@{\n"
            "    major=$major\n"
            "    version=$pg[0].minor\n"
            "    distribution='EDB binaries'\n"
            "    archiveSha256=$i.sdkArchiveSha256\n"
            "  }\n"
            "  candidateHead=$head\n"
            "  formalBindingCount=0\n"
            "  runtimeExecuted=$false\n"
            "} | ConvertTo-Json -Depth 6 |\n"
            "  Set-Content -LiteralPath (Join-Path $stage 'PACKAGE-INFO.json') -Encoding utf8NoBOM\n"
        ),
    },
    {
        "path": "scripts/final-private-prep/notice-61-inputs.py",
        "expected_base_sha256": "03a93dc7810925f4edb12c9b055694d60c991ebbc95ef905029ce8f688d911ca",
        "old": (
            "        need(\n"
            "            info == {\n"
            '                "schema": "pgextwin.unsigned-diagnostic-package/v1",\n'
            '                "extension": x["extension"],\n'
            '                "upstreamCommit": em["sourceCommit"],\n'
            '                "postgresql": {\n'
            '                    "major": x["pg_major"],\n'
            '                    "version": x["pg_version"],\n'
            '                    "distribution": "EDB binaries",\n'
            '                    "archiveSha256": s["sdkSha256"],\n'
            "                },\n"
            '                "candidateHead": readback["commit"],\n'
            '                "formalBindingCount": 0,\n'
            '                "runtimeExecuted": False,\n'
            "            },\n"
            '            "ACTUAL_NOTICE_61_DIAGNOSTIC_METADATA_IDENTITY",\n'
            "        )\n"
        ),
        "new": (
            "        need(\n"
            "            info == {\n"
            '                "schema": "pgextwin.unsigned-diagnostic-package/v1",\n'
            '                "extension": x["extension"],\n'
            '                "upstreamCommit": em["sourceCommit"],\n'
            '                "package": {\n'
            '                    "name": x["extension"],\n'
            '                    "platform": "windows",\n'
            '                    "architecture": "x64",\n'
            "                },\n"
            '                "upstream": {\n'
            '                    "repository": em["repository"],\n'
            '                    "ref": em["ref"],\n'
            '                    "version": str(em["version"]),\n'
            '                    "commit": em["sourceCommit"],\n'
            "                },\n"
            '                "postgresql": {\n'
            '                    "major": x["pg_major"],\n'
            '                    "version": x["pg_version"],\n'
            '                    "distribution": "EDB binaries",\n'
            '                    "archiveSha256": s["sdkSha256"],\n'
            "                },\n"
            '                "candidateHead": readback["commit"],\n'
            '                "formalBindingCount": 0,\n'
            '                "runtimeExecuted": False,\n'
            "            }\n"
            '            and type(info["upstream"]["version"]) is str,\n'
            '            "ACTUAL_NOTICE_61_DIAGNOSTIC_METADATA_IDENTITY",\n'
            "        )\n"
        ),
    },
    {
        "path": "scripts/final-private-prep/test-notice-61-eligibility.py",
        "expected_base_sha256": "8dbcc701ef0f32d90641a01fb57c08d960ea953653617625c669f922e3fbb1c0",
        "old": (
            '                "schema": "pgextwin.unsigned-diagnostic-package/v1",\n'
            '                "extension": route["extension"],\n'
            '                "upstreamCommit": route["source_commit"],\n'
            '                "postgresql": {\n'
        ),
        "new": (
            '                "schema": "pgextwin.unsigned-diagnostic-package/v1",\n'
            '                "extension": route["extension"],\n'
            '                "upstreamCommit": route["source_commit"],\n'
            '                "package": {\n'
            '                    "name": route["extension"],\n'
            '                    "platform": "windows",\n'
            '                    "architecture": "x64",\n'
            "                },\n"
            '                "upstream": {\n'
            '                    "repository": em["repository"],\n'
            '                    "ref": em["ref"],\n'
            '                    "version": str(em["version"]),\n'
            '                    "commit": route["source_commit"],\n'
            "                },\n"
            '                "postgresql": {\n'
        ),
    },
    {
        "path": "scripts/final-private-prep/plpgsql-check-inputs.py",
        "expected_base_sha256": "2709105a842d8f79a5b87b4c9e12df31ddadba73cb052e8faeb963848179e263",
        "old": (
            '        need(info=={"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":COMMIT,"postgresql":{"major":c["major"],"version":old["pgVersion"],"distribution":"EDB binaries","archiveSha256":s["sdkSha256"]},"candidateHead":readback["commit"],"formalBindingCount":0,"runtimeExecuted":False},"ACTUAL_PLPGSQL_CHECK_DIAGNOSTIC_METADATA_IDENTITY")\n'
        ),
        "new": (
            '        need(info=={"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":COMMIT,"package":{"name":"plpgsql_check","platform":"windows","architecture":"x64"},"upstream":{"repository":"okbob/plpgsql_check","ref":"v2.12.1","version":"2.12.1","commit":COMMIT},"postgresql":{"major":c["major"],"version":old["pgVersion"],"distribution":"EDB binaries","archiveSha256":s["sdkSha256"]},"candidateHead":readback["commit"],"formalBindingCount":0,"runtimeExecuted":False} and type(info["upstream"]["version"]) is str,"ACTUAL_PLPGSQL_CHECK_DIAGNOSTIC_METADATA_IDENTITY")\n'
        ),
    },
    {
        "path": "scripts/final-private-prep/test-plpgsql-check-inputs.py",
        "expected_base_sha256": "35d1b401fa58dd49b87faf789a678d01e9d403d1104170bc27eb3e37eecea977",
        "old": (
            '    files["PACKAGE-INFO.json"]=packet({"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":p.COMMIT,"postgresql":{"major":major,"version":row["pg_version"],"distribution":"EDB binaries","archiveSha256":row["sdk_expected"]["sha256"]},"candidateHead":"f"*40,"formalBindingCount":0,"runtimeExecuted":False})\n'
        ),
        "new": (
            '    files["PACKAGE-INFO.json"]=packet({"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"plpgsql_check","upstreamCommit":p.COMMIT,"package":{"name":"plpgsql_check","platform":"windows","architecture":"x64"},"upstream":{"repository":"okbob/plpgsql_check","ref":"v2.12.1","version":"2.12.1","commit":p.COMMIT},"postgresql":{"major":major,"version":row["pg_version"],"distribution":"EDB binaries","archiveSha256":row["sdk_expected"]["sha256"]},"candidateHead":"f"*40,"formalBindingCount":0,"runtimeExecuted":False})\n'
        ),
    },
]


def _render_file(text: str, spec: dict[str, str]) -> tuple[str, str]:
    old = spec["old"]
    new = spec["new"]
    old_count = text.count(old)
    new_count = text.count(new)
    if old_count == 1 and new_count == 0:
        return "PATCH_READY", text.replace(old, new, 1)
    if old_count == 0 and new_count == 1:
        return "ALREADY_APPLIED", text
    raise ValueError(
        f"{spec['path']}: ambiguous or drifted patch target (old_count={old_count}, new_count={new_count})"
    )


def plan_updates(
    repo: Path,
    *,
    allow_drifted_base: bool = False,
) -> dict[str, Any]:
    repo = repo.resolve()
    if not (repo / "build/scripts/invoke-final-private-diagnostic.ps1").is_file():
        raise ValueError(f"Not a pgextwin/private-prep checkout: {repo}")

    file_plans: dict[str, dict[str, Any]] = {}
    statuses: set[str] = set()
    for spec in PATCHES:
        rel = spec["path"]
        p = repo / rel
        if not p.is_file() or p.is_symlink():
            raise ValueError(f"Missing or symlinked target file: {rel}")
        raw = p.read_bytes()
        before_sha = sha256_bytes(raw)
        text = raw.decode("utf-8")
        status, updated_text = _render_file(text, spec)
        if status == "PATCH_READY" and not allow_drifted_base:
            if before_sha != spec["expected_base_sha256"]:
                raise ValueError(
                    f"{rel}: base SHA-256 drift (expected {spec['expected_base_sha256']}, "
                    f"found {before_sha}); re-verify or pass --allow-drifted-base"
                )
        updated_bytes = updated_text.encode("utf-8")
        statuses.add(status)
        file_plans[rel] = {
            "status": status,
            "before_bytes": len(raw),
            "before_sha256": before_sha,
            "after_bytes": len(updated_bytes),
            "after_sha256": sha256_bytes(updated_bytes),
            "before_text": text,
            "after_text": updated_text,
            "after_raw": updated_bytes,
        }

    if len(statuses) != 1:
        raise ValueError(f"Mixed patch state across candidate files: {sorted(statuses)}")
    overall_status = next(iter(statuses))

    # 1. Sync q3c-control-roster-candidate.json
    roster_rel = "metadata/final-private-prep/q3c-control-roster-candidate.json"
    roster_path = repo / roster_rel
    roster_raw = roster_path.read_bytes()
    roster_obj = json.loads(roster_raw.decode("utf-8"))
    diag_after_sha = file_plans["build/scripts/invoke-final-private-diagnostic.ps1"]["after_sha256"]
    roster_obj["buildFilesSHA256"]["scripts/invoke-final-private-diagnostic.ps1"] = diag_after_sha
    roster_after_text = json.dumps(roster_obj, indent=2, ensure_ascii=False) + "\n"
    roster_after_raw = roster_after_text.encode("utf-8")

    # 2. Recompute effective-recipes.json deterministically
    er_rel = "metadata/final-private-prep/effective-recipes.json"
    er_path = repo / er_rel
    er_raw = er_path.read_bytes()
    er_obj = json.loads(er_raw.decode("utf-8"))
    if er_obj.get("schema") != "pgextwin.private-prep-candidate-effective-recipe/v1":
        raise ValueError("Unexpected effective-recipes.json schema")
    if er_obj.get("formalBindingCount") != 0 or len(er_obj.get("slots", [])) != 296:
        raise ValueError("effective-recipes.json must have 296 slots and formalBindingCount=0")

    sfs = er_obj["sourceFilesShared"]
    # Verify every shared file matches either the planned updated bytes or disk bytes
    for rel, info in sfs.items():
        if rel in file_plans:
            fp = file_plans[rel]
            sfs[rel] = {"bytes": fp["after_bytes"], "sha256": fp["after_sha256"]}
        else:
            p = repo / rel
            if not p.is_file() or p.is_symlink():
                raise ValueError(f"Missing sourceFilesShared entry on disk: {rel}")
            disk_raw = p.read_bytes()
            if len(disk_raw) != info["bytes"] or sha256_bytes(disk_raw) != info["sha256"]:
                if not allow_drifted_base:
                    raise ValueError(
                        f"sourceFilesShared disk mismatch for unmodified file {rel}: "
                        f"manifest={info['sha256']}, disk={sha256_bytes(disk_raw)}"
                    )
                sfs[rel] = {"bytes": len(disk_raw), "sha256": sha256_bytes(disk_raw)}

    new_common = sha256_bytes(canon(sfs))
    for slot_entry in er_obj["slots"]:
        slot_entry["common_candidate_files_sha256"] = new_common
        payload = {k: v for k, v in slot_entry.items() if k not in EFFECTIVE_RECIPE_OMIT}
        slot_entry["effective_recipe_sha256"] = sha256_bytes(canon(payload))

    er_after_text = json.dumps(er_obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n"
    er_after_raw = er_after_text.encode("utf-8")

    # Verify already-applied metadata consistency if overall_status == ALREADY_APPLIED
    if overall_status == "ALREADY_APPLIED":
        current_roster = json.loads(roster_raw.decode("utf-8"))
        if current_roster["buildFilesSHA256"]["scripts/invoke-final-private-diagnostic.ps1"] != diag_after_sha:
            overall_status = "METADATA_SYNC_NEEDED"
        current_er = json.loads(er_raw.decode("utf-8"))
        if current_er["slots"][0]["common_candidate_files_sha256"] != new_common:
            overall_status = "METADATA_SYNC_NEEDED"

    return {
        "status": overall_status,
        "repo": str(repo),
        "formalBindingCount": 0,
        "files": file_plans,
        "roster": {
            "path": roster_rel,
            "before_sha256": sha256_bytes(roster_raw),
            "after_sha256": sha256_bytes(roster_after_raw),
            "after_raw": roster_after_raw,
        },
        "effectiveRecipes": {
            "path": er_rel,
            "before_sha256": sha256_bytes(er_raw),
            "after_sha256": sha256_bytes(er_after_raw),
            "before_common_sha256": json.loads(er_raw.decode("utf-8"))["slots"][0]["common_candidate_files_sha256"],
            "after_common_sha256": new_common,
            "slotsRecomputed": len(er_obj["slots"]),
            "after_raw": er_after_raw,
        },
    }


def apply_plan(repo: Path, plan: dict[str, Any]) -> None:
    repo = repo.resolve()
    for rel, fp in plan["files"].items():
        (repo / rel).write_bytes(fp["after_raw"])
    (repo / plan["roster"]["path"]).write_bytes(plan["roster"]["after_raw"])
    (repo / plan["effectiveRecipes"]["path"]).write_bytes(plan["effectiveRecipes"]["after_raw"])


def summary_of(plan: dict[str, Any], applied: bool) -> dict[str, Any]:
    return {
        "schema": "pgextwin.notice-83-producer-installer-result/v1",
        "status": "APPLIED" if applied else plan["status"],
        "applied": applied,
        "formalBindingCount": 0,
        "expectedBaseHead": EXPECTED_BASE_HEAD,
        "files": {
            rel: {
                "status": fp["status"],
                "beforeBytes": fp["before_bytes"],
                "beforeSha256": fp["before_sha256"],
                "afterBytes": fp["after_bytes"],
                "afterSha256": fp["after_sha256"],
            }
            for rel, fp in plan["files"].items()
        },
        "q3cControlRoster": {
            "path": plan["roster"]["path"],
            "beforeSha256": plan["roster"]["before_sha256"],
            "afterSha256": plan["roster"]["after_sha256"],
        },
        "effectiveRecipes": {
            "path": plan["effectiveRecipes"]["path"],
            "beforeSha256": plan["effectiveRecipes"]["before_sha256"],
            "afterSha256": plan["effectiveRecipes"]["after_sha256"],
            "beforeCommonSha256": plan["effectiveRecipes"]["before_common_sha256"],
            "afterCommonSha256": plan["effectiveRecipes"]["after_common_sha256"],
            "slotsRecomputed": plan["effectiveRecipes"]["slotsRecomputed"],
        },
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("candidate_repo", type=Path, help="Local checkout of pgextwin/private-prep (candidate/final-296-v1)")
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="Dry-run verification without modifying files")
    mode.add_argument("--apply", action="store_true", help="Apply producer wiring and recompute metadata")
    mode.add_argument("--print-diff", action="store_true", help="Print unified diff of the 5 source files without modifying files")
    ap.add_argument("--allow-drifted-base", action="store_true", help="Allow applying over a newer base commit if exact target snippets match uniquely")
    args = ap.parse_args(argv)

    plan = plan_updates(args.candidate_repo, allow_drifted_base=args.allow_drifted_base)
    if args.print_diff:
        for rel, fp in plan["files"].items():
            diff = difflib.unified_diff(
                fp["before_text"].splitlines(keepends=True),
                fp["after_text"].splitlines(keepends=True),
                fromfile=f"a/{rel}",
                tofile=f"b/{rel}",
            )
            sys.stdout.writelines(diff)
        return 0
    if args.apply:
        apply_plan(args.candidate_repo, plan)
        print(json.dumps(summary_of(plan, applied=True), indent=2))
        return 0
    print(json.dumps(summary_of(plan, applied=False), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
