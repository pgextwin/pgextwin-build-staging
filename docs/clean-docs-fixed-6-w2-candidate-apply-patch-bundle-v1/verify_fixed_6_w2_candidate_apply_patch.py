#!/usr/bin/env python3
"""Offline & live-checkout verifier for fixed6 (6 docs / 10 write slots) W2 candidate apply patch bundle."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "fixed-6-w2-candidate-apply-patch-manifest.json"
TOKEN_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
MAILTO_RE = re.compile(r"mailto:[^\s)\"'>]+", re.IGNORECASE)
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def check_code_fences_balanced(text: str) -> bool:
    return sum(1 for line in text.splitlines() if line.lstrip().startswith("```")) % 2 == 0


def verify_static_bundle(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if manifest.get("schema") != "pgextwin.clean_docs_fixed_6_w2_candidate_apply_patch_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")

    slots = manifest.get("writeSlots", [])
    if len(slots) != 10:
        errors.append(f"expected 10 writeSlots, got {len(slots)}")
    if len({s["docId"] for s in slots}) != 6:
        errors.append(f"expected 6 unique docIds, got {len({s['docId'] for s in slots})}")
    orders = [s["applyOrder"] for s in slots]
    if orders != list(range(17, 27)):
        errors.append(f"applyOrder must be 17..26, got {orders}")

    for repo_name, pmeta in manifest.get("patches", {}).items():
        patch_path = PACK_DIR / pmeta["path"]
        if not patch_path.is_file():
            errors.append(f"missing patch file: {patch_path}")
            continue
        raw = patch_path.read_bytes()
        if sha256_bytes(raw) != pmeta["sha256"]:
            errors.append(f"patch sha256 mismatch for {repo_name}")
        if len(raw) != pmeta["bytes"]:
            errors.append(f"patch bytes mismatch for {repo_name}")
        added = "\n".join(
            line[1:]
            for line in raw.decode("utf-8").splitlines()
            if line.startswith("+") and not line.startswith("+++ ")
        )
        toks = sorted(set(TOKEN_RE.findall(added)))
        if toks:
            errors.append(f"unresolved tokens in patch {repo_name}: {toks}")
        mailtos = MAILTO_RE.findall(added)
        if mailtos:
            errors.append(f"mailto leak in patch {repo_name}: {mailtos}")

    null_pres = manifest.get("nullTokensPreservation", {})
    if null_pres.get("fixed6SlotsNullTokens") != []:
        errors.append("fixed6SlotsNullTokens must be empty")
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
    for repo_name, repo_dir in (
        ("pgextwin/build-clean-candidate", build_repo),
        ("pgextwin/catalog-clean-candidate", catalog_repo),
    ):
        if repo_dir is None:
            continue
        if not repo_dir.is_dir():
            errors.append(f"repo directory not found: {repo_dir}")
            continue
        for s in manifest["writeSlots"]:
            if s["repo"] != repo_name:
                continue
            target = repo_dir / s["path"]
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
    for repo_name, repo_dir in (
        ("pgextwin/build-clean-candidate", build_repo),
        ("pgextwin/catalog-clean-candidate", catalog_repo),
    ):
        if repo_dir is None:
            continue
        for s in manifest["writeSlots"]:
            if s["repo"] != repo_name:
                continue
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
                errors.append(f"post-apply H1 mismatch in {repo_name}:{s['path']}")
            if ver["codeFenceBalanced"] and not check_code_fences_balanced(text):
                errors.append(f"unbalanced code fences in {repo_name}:{s['path']}")
            exp_rel = ver.get("expectedCounterpartRelLink")
            if exp_rel and exp_rel not in text:
                errors.append(f"missing EN/JA counterpart link {exp_rel!r} in {repo_name}:{s['path']}")
            for abs_entry in ver.get("crossRepoAbsoluteUrls", []):
                abs_url = abs_entry.get("url") or abs_entry.get("newUrl") or abs_entry.get("targetUrl") if isinstance(abs_entry, dict) else abs_entry
                if abs_url and abs_url not in text:
                    errors.append(f"missing cross-repo absolute URL {abs_url!r} in {repo_name}:{s['path']}")
    return errors


def self_test_apply_in_temp(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="fixed6-patch-selftest-") as tmp:
        tmp_path = Path(tmp)
        repo_dirs: dict[str, Path] = {}
        for repo_name in manifest["patches"]:
            rdir = tmp_path / repo_name.split("/")[1]
            rdir.mkdir(parents=True)
            subprocess.check_call(["git", "-C", str(rdir), "init", "-q"])
            subprocess.check_call(["git", "-C", str(rdir), "config", "user.email", "test@example.invalid"])
            subprocess.check_call(["git", "-C", str(rdir), "config", "user.name", "Offline Test"])
            (rdir / ".keep").write_text("seed\n", encoding="utf-8")
            subprocess.check_call(["git", "-C", str(rdir), "add", "."])
            subprocess.check_call(["git", "-C", str(rdir), "commit", "-q", "-m", "seed"])
            repo_dirs[repo_name] = rdir

        bdir = repo_dirs["pgextwin/build-clean-candidate"]
        cdir = repo_dirs["pgextwin/catalog-clean-candidate"]
        errors.extend(verify_preimages_and_dry_run(manifest, bdir, cdir))
        if errors:
            return errors
        for repo_name, rdir in repo_dirs.items():
            patch_path = (PACK_DIR / manifest["patches"][repo_name]["path"]).resolve()
            subprocess.check_call(["git", "-C", str(rdir), "apply", str(patch_path)])
        errors.extend(verify_post_apply(manifest, bdir, cdir))
        if errors:
            return errors
        for repo_name, rdir in repo_dirs.items():
            patch_path = (PACK_DIR / manifest["patches"][repo_name]["path"]).resolve()
            subprocess.check_call(["git", "-C", str(rdir), "apply", "-R", "--check", str(patch_path)])
            subprocess.check_call(["git", "-C", str(rdir), "apply", "-R", str(patch_path)])
            st = subprocess.check_output(["git", "-C", str(rdir), "status", "--porcelain"], text=True).strip()
            if st:
                errors.append(f"rollback left dirty state in {repo_name}: {st}")
        errors.extend(verify_preimages_and_dry_run(manifest, bdir, cdir))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify fixed6 (10 slots) W2 candidate apply patch bundle.")
    parser.add_argument("--build-repo", type=Path, default=None)
    parser.add_argument("--catalog-repo", type=Path, default=None)
    parser.add_argument("--verify-post-apply", action="store_true")
    parser.add_argument("--self-test-apply-in-temp", action="store_true")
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
    print(f"PASS: fixed6 (6 docs / 10 slots) W2 candidate apply patch bundle [{mode}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
