#!/usr/bin/env python3
"""Offline & live-checkout verifier for ready14 (16 write slots) W2 candidate apply patch bundle.

Supports:
  1. Static bundle integrity & manifest check (default, offline).
  2. Preimage & read-only `git apply --check` against local checkouts of
     `pgextwin/build-clean-candidate` and `pgextwin/catalog-clean-candidate`.
  3. Post-apply verification (`--verify-post-apply`) against applied checkouts
     checking SHA-256, bytes, H1, balanced code fences, EN/JA counterpart links,
     zero `{{...}}` tokens, and zero `mailto:` leaks.
  4. Offline temporary-repo roundtrip (`--self-test-apply-in-temp`): reconstructs
     exact preimage repos from patch metadata, runs `git apply --check`,
     `git apply`, full post-apply checks, `git apply -R --check`, `git apply -R`,
     and verifies exact preimage restoration.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "ready-14-w2-candidate-apply-patch-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:[^\s)\"'>]+", re.IGNORECASE)
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_code_fences_balanced(text: str) -> bool:
    count = 0
    for line in text.splitlines():
        if line.lstrip().startswith("```"):
            count += 1
    return (count % 2) == 0


def verify_static_bundle(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("schema") != "pgextwin.clean_docs_ready_14_w2_candidate_apply_patch_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    slots = manifest.get("writeSlots", [])
    if len(slots) != 16:
        errors.append(f"expected 16 writeSlots, got {len(slots)}")

    doc_ids = {s["docId"] for s in slots}
    if len(doc_ids) != 14:
        errors.append(f"expected 14 unique docIds, got {len(doc_ids)}")

    orders = [s["applyOrder"] for s in slots]
    if orders != list(range(1, 17)):
        errors.append(f"applyOrder must be 1..16, got {orders}")

    for repo_name, pmeta in manifest.get("patches", {}).items():
        patch_path = PACK_DIR / pmeta["path"]
        if not patch_path.is_file():
            errors.append(f"missing patch file: {patch_path}")
            continue
        raw = patch_path.read_bytes()
        if sha256_bytes(raw) != pmeta["sha256"]:
            errors.append(f"patch sha256 mismatch for {repo_name}")
        if len(raw) != pmeta["bytes"]:
            errors.append(f"patch byte length mismatch for {repo_name}")
        added_lines = [
            line[1:]
            for line in raw.decode("utf-8").splitlines()
            if line.startswith("+") and not line.startswith("+++ ")
        ]
        added_text = "\n".join(added_lines)
        toks = sorted(set(TOKEN_RE.findall(added_text)))
        if toks:
            errors.append(f"unresolved tokens in patch {repo_name}: {toks}")
        mailtos = MAILTO_RE.findall(added_text)
        if mailtos:
            errors.append(f"mailto leak in patch {repo_name}: {mailtos}")

    null_pres = manifest.get("nullTokensPreservation", {})
    if null_pres.get("ready14SlotsNullTokens") != []:
        errors.append("ready14SlotsNullTokens must be empty")
    ledger = null_pres.get("full68DocsNullTokensLedger", {})
    if not isinstance(ledger, dict) or len(ledger) != 18:
        errors.append(f"expected 18 preserved null tokens in full68DocsNullTokensLedger, got {len(ledger)}")
    else:
        for tok, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"null token fabricated or non-null: {tok}")

    return errors


def verify_preimages_and_dry_run(
    manifest: dict[str, Any],
    build_repo: Path | None,
    catalog_repo: Path | None,
) -> list[str]:
    errors: list[str] = []
    repo_map = {
        "pgextwin/build-clean-candidate": build_repo,
        "pgextwin/catalog-clean-candidate": catalog_repo,
    }
    for repo_name, repo_dir in repo_map.items():
        if repo_dir is None:
            continue
        if not repo_dir.is_dir():
            errors.append(f"repo directory not found: {repo_dir}")
            continue
        repo_slots = [s for s in manifest["writeSlots"] if s["repo"] == repo_name]
        for s in repo_slots:
            target = repo_dir / s["path"]
            pre = s["preimage"]
            if pre["exists"]:
                if not target.is_file():
                    errors.append(f"expected preimage file missing: {repo_name}:{s['path']}")
                else:
                    data = target.read_bytes()
                    if len(data) != pre["bytes"]:
                        errors.append(
                            f"preimage bytes mismatch {repo_name}:{s['path']}: "
                            f"expected {pre['bytes']}, got {len(data)}"
                        )
                    if sha256_bytes(data) != pre["sha256"]:
                        errors.append(f"preimage sha256 mismatch {repo_name}:{s['path']}")
            else:
                if target.exists():
                    errors.append(f"expected ABSENT preimage already exists: {repo_name}:{s['path']}")

        patch_path = (PACK_DIR / manifest["patches"][repo_name]["path"]).resolve()
        proc = subprocess.run(
            ["git", "-C", str(repo_dir), "apply", "--check", str(patch_path)],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            errors.append(f"git apply --check failed for {repo_name}: {proc.stderr.strip()}")
    return errors


def verify_post_apply(
    manifest: dict[str, Any],
    build_repo: Path | None,
    catalog_repo: Path | None,
) -> list[str]:
    errors: list[str] = []
    repo_map = {
        "pgextwin/build-clean-candidate": build_repo,
        "pgextwin/catalog-clean-candidate": catalog_repo,
    }
    for repo_name, repo_dir in repo_map.items():
        if repo_dir is None:
            continue
        repo_slots = [s for s in manifest["writeSlots"] if s["repo"] == repo_name]
        for s in repo_slots:
            target = repo_dir / s["path"]
            if not target.is_file():
                errors.append(f"post-apply file missing: {repo_name}:{s['path']}")
                continue
            data = target.read_bytes()
            post = s["postimage"]
            if len(data) != post["bytes"]:
                errors.append(f"post-apply bytes mismatch {repo_name}:{s['path']}")
            if sha256_bytes(data) != post["sha256"]:
                errors.append(f"post-apply sha256 mismatch {repo_name}:{s['path']}")
            text = data.decode("utf-8")
            toks = sorted(set(TOKEN_RE.findall(text)))
            if toks:
                errors.append(f"post-apply unresolved tokens in {repo_name}:{s['path']}: {toks}")
            mailtos = MAILTO_RE.findall(text)
            if mailtos:
                errors.append(f"post-apply mailto leak in {repo_name}:{s['path']}: {mailtos}")
            ver = s["verification"]
            m_h1 = H1_RE.search(text)
            if not m_h1 or m_h1.group(1).strip() != ver["h1Title"]:
                errors.append(
                    f"post-apply H1 mismatch in {repo_name}:{s['path']}: "
                    f"expected {ver['h1Title']!r}, got {m_h1.group(1).strip() if m_h1 else None!r}"
                )
            if ver["codeFenceBalanced"] and not check_code_fences_balanced(text):
                errors.append(f"unbalanced code fences in {repo_name}:{s['path']}")
            exp_rel = ver.get("expectedCounterpartRelLink")
            if exp_rel and exp_rel not in text:
                errors.append(f"missing EN/JA counterpart link {exp_rel!r} in {repo_name}:{s['path']}")
    return errors


def reconstruct_preimages_from_patch(patch_path: Path) -> dict[str, bytes]:
    """Reconstruct full preimage file bytes for overwrite files from unified diff hunks."""
    preimages: dict[str, list[str]] = {}
    cur_file: str | None = None
    in_hunk = False
    is_new_file = False
    for raw_line in patch_path.read_text(encoding="utf-8").splitlines(keepends=True):
        if raw_line.startswith("diff --git "):
            cur_file = None
            in_hunk = False
            is_new_file = False
        elif raw_line.startswith("new file mode "):
            is_new_file = True
        elif raw_line.startswith("--- a/"):
            if not is_new_file:
                cur_file = raw_line[len("--- a/") :].strip()
                preimages[cur_file] = []
        elif raw_line.startswith("@@ "):
            in_hunk = True
        elif in_hunk and cur_file is not None:
            if raw_line.startswith(" ") or raw_line.startswith("-"):
                preimages[cur_file].append(raw_line[1:])
            elif raw_line.startswith("+"):
                continue
    return {k: "".join(v).encode("utf-8") for k, v in preimages.items()}


def self_test_apply_in_temp(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="ready14-patch-selftest-") as tmp:
        tmp_path = Path(tmp)
        repo_dirs: dict[str, Path] = {}
        for repo_name, pmeta in manifest["patches"].items():
            short = repo_name.split("/")[1]
            rdir = tmp_path / short
            rdir.mkdir(parents=True, exist_ok=True)
            subprocess.check_call(["git", "-C", str(rdir), "init", "-q"])
            subprocess.check_call(["git", "-C", str(rdir), "config", "user.email", "test@example.invalid"])
            subprocess.check_call(["git", "-C", str(rdir), "config", "user.name", "Offline Test"])
            patch_path = PACK_DIR / pmeta["path"]
            reconstructed = reconstruct_preimages_from_patch(patch_path)
            for rel, content in reconstructed.items():
                dst = rdir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(content)
            # Ensure initial commit exists even when all files are new
            (rdir / ".keep").write_text("seed\n", encoding="utf-8")
            subprocess.check_call(["git", "-C", str(rdir), "add", "."])
            subprocess.check_call(["git", "-C", str(rdir), "commit", "-q", "-m", "preimage seed"])
            repo_dirs[repo_name] = rdir

        build_dir = repo_dirs["pgextwin/build-clean-candidate"]
        catalog_dir = repo_dirs["pgextwin/catalog-clean-candidate"]

        # 1. Preimage + git apply --check
        errors.extend(verify_preimages_and_dry_run(manifest, build_dir, catalog_dir))
        if errors:
            return errors

        # 2. Apply patches
        for repo_name, rdir in repo_dirs.items():
            patch_path = (PACK_DIR / manifest["patches"][repo_name]["path"]).resolve()
            subprocess.check_call(["git", "-C", str(rdir), "apply", str(patch_path)])

        # 3. Verify post-apply (all 16 slots)
        errors.extend(verify_post_apply(manifest, build_dir, catalog_dir))
        if errors:
            return errors

        # 4. Reverse apply check & restore
        for repo_name, rdir in repo_dirs.items():
            patch_path = (PACK_DIR / manifest["patches"][repo_name]["path"]).resolve()
            subprocess.check_call(["git", "-C", str(rdir), "apply", "-R", "--check", str(patch_path)])
            subprocess.check_call(["git", "-C", str(rdir), "apply", "-R", str(patch_path)])
            st = subprocess.check_output(["git", "-C", str(rdir), "status", "--porcelain"], text=True).strip()
            if st:
                errors.append(f"rollback left dirty state in {repo_name}: {st}")

        # 5. Re-verify preimages after rollback
        errors.extend(verify_preimages_and_dry_run(manifest, build_dir, catalog_dir))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify ready14 (16 slots) W2 candidate apply patch bundle.")
    parser.add_argument("--build-repo", type=Path, default=None, help="Path to local build-clean-candidate checkout")
    parser.add_argument("--catalog-repo", type=Path, default=None, help="Path to local catalog-clean-candidate checkout")
    parser.add_argument("--verify-post-apply", action="store_true", help="Verify applied files instead of preimage/dry-run")
    parser.add_argument("--self-test-apply-in-temp", action="store_true", help="Run full offline apply+verify+rollback roundtrip in temp dir")
    args = parser.parse_args()

    manifest = load_manifest()
    errors = verify_static_bundle(manifest)

    if args.self_test_apply_in_temp:
        errors.extend(self_test_apply_in_temp(manifest))
    elif args.build_repo or args.catalog_repo:
        if args.verify_post_apply:
            errors.extend(verify_post_apply(manifest, args.build_repo, args.catalog_repo))
        else:
            errors.extend(verify_preimages_and_dry_run(manifest, args.build_repo, args.catalog_repo))

    if errors:
        print(f"FAIL ({len(errors)} error(s)):")
        for e in errors:
            print(f"  - {e}")
        return 1

    mode = "self-test-roundtrip" if args.self_test_apply_in_temp else (
        "post-apply" if args.verify_post_apply else (
            "preimage-and-git-apply-check" if (args.build_repo or args.catalog_repo) else "static-manifest"
        )
    )
    print(f"PASS: ready14 (14 docs / 16 slots) W2 candidate apply patch bundle [{mode}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
