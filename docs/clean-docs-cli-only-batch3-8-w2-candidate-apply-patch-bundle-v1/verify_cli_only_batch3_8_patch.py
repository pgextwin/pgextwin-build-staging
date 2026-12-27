#!/usr/bin/env python3
"""Offline & live-checkout verifier for cli_1_0_release-only batch 3 (8 docs / 8 slots) W2 patch bundle."""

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
MANIFEST_PATH = PACK_DIR / "cli-only-batch3-8-w2-candidate-apply-patch-manifest.json"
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
    if manifest.get("schema") != "pgextwin.clean_docs_cli_only_batch3_8_w2_candidate_apply_patch_bundle.v1":
        errors.append(f"unexpected schema: {manifest.get('schema')}")
    slots = manifest.get("writeSlots", [])
    if len(slots) != 8 or len({s["docId"] for s in slots}) != 8:
        errors.append(f"expected 8 slots / 8 docIds, got {len(slots)}")

    allowed = set(manifest.get("nullTokensPreservation", {}).get("batch3ExpectedNullTokens", []))
    for repo_name, pmeta in manifest.get("patches", {}).items():
        patch_path = PACK_DIR / pmeta["path"]
        raw = patch_path.read_bytes()
        if sha256_bytes(raw) != pmeta["sha256"] or len(raw) != pmeta["bytes"]:
            errors.append(f"patch hash/bytes mismatch for {repo_name}")
        added = "\n".join(
            line[1:] for line in raw.decode("utf-8").splitlines()
            if line.startswith("+") and not line.startswith("+++ ")
        )
        unexpected = sorted(set(TOKEN_RE.findall(added)) - allowed)
        if unexpected:
            errors.append(f"unexpected tokens in {repo_name}: {unexpected}")
        if MAILTO_RE.findall(added):
            errors.append(f"mailto leak in {repo_name}")

    ledger = manifest.get("nullTokensPreservation", {}).get("full68DocsNullTokensLedger", {})
    if not isinstance(ledger, dict) or len(ledger) != 18:
        errors.append("expected 18 null tokens in ledger")
    else:
        for tok, entry in ledger.items():
            if entry.get("value") is not None or entry.get("status") != "UNINJECTED_NULL":
                errors.append(f"null token fabricated: {tok}")
    return errors


def verify_preimages_and_dry_run(manifest: dict[str, Any], catalog_repo: Path) -> list[str]:
    errors: list[str] = []
    for s in manifest["writeSlots"]:
        if (catalog_repo / s["path"]).exists():
            errors.append(f"expected ABSENT preimage exists: {s['path']}")
    patch_path = (PACK_DIR / manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).resolve()
    proc = subprocess.run(["git", "-C", str(catalog_repo), "apply", "--check", str(patch_path)], capture_output=True, text=True)
    if proc.returncode != 0:
        errors.append(f"git apply --check failed: {proc.stderr.strip()}")
    return errors


def verify_post_apply(manifest: dict[str, Any], catalog_repo: Path) -> list[str]:
    errors: list[str] = []
    for s in manifest["writeSlots"]:
        target = catalog_repo / s["path"]
        if not target.is_file():
            errors.append(f"missing post-apply file: {s['path']}")
            continue
        data = target.read_bytes()
        if len(data) != s["postimage"]["bytes"] or sha256_bytes(data) != s["postimage"]["sha256"]:
            errors.append(f"post-apply hash/bytes mismatch: {s['path']}")
        text = data.decode("utf-8")
        ver = s["verification"]
        got_toks = sorted(set(TOKEN_RE.findall(text)))
        exp_toks = sorted(ver["expectedRemainingNullTokens"])
        if got_toks != exp_toks:
            errors.append(f"null token drift in {s['path']}: expected {exp_toks}, got {got_toks}")
        if MAILTO_RE.findall(text):
            errors.append(f"mailto leak in {s['path']}")
        m_h1 = H1_RE.search(text)
        if not m_h1 or m_h1.group(1).strip() != ver["h1Title"]:
            errors.append(f"H1 mismatch in {s['path']}")
        if ver["codeFenceBalanced"] and not check_code_fences_balanced(text):
            errors.append(f"unbalanced code fences in {s['path']}")
        exp_rel = ver.get("expectedCounterpartRelLink")
        if exp_rel and exp_rel not in text:
            errors.append(f"missing counterpart link {exp_rel!r} in {s['path']}")
    return errors


def self_test_apply_in_temp(manifest: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    with tempfile.TemporaryDirectory(prefix="cli-b3-patch-selftest-") as tmp:
        cdir = Path(tmp) / "catalog-clean-candidate"
        cdir.mkdir(parents=True)
        subprocess.check_call(["git", "-C", str(cdir), "init", "-q"])
        subprocess.check_call(["git", "-C", str(cdir), "config", "user.email", "test@example.invalid"])
        subprocess.check_call(["git", "-C", str(cdir), "config", "user.name", "Offline Test"])
        (cdir / ".keep").write_text("seed\n", encoding="utf-8")
        subprocess.check_call(["git", "-C", str(cdir), "add", "."])
        subprocess.check_call(["git", "-C", str(cdir), "commit", "-q", "-m", "seed"])
        errors.extend(verify_preimages_and_dry_run(manifest, cdir))
        if errors:
            return errors
        patch_path = (PACK_DIR / manifest["patches"]["pgextwin/catalog-clean-candidate"]["path"]).resolve()
        subprocess.check_call(["git", "-C", str(cdir), "apply", str(patch_path)])
        errors.extend(verify_post_apply(manifest, cdir))
        if errors:
            return errors
        subprocess.check_call(["git", "-C", str(cdir), "apply", "-R", "--check", str(patch_path)])
        subprocess.check_call(["git", "-C", str(cdir), "apply", "-R", str(patch_path)])
        if subprocess.check_output(["git", "-C", str(cdir), "status", "--porcelain"], text=True).strip():
            errors.append("dirty state after rollback")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog-repo", type=Path, default=None)
    parser.add_argument("--verify-post-apply", action="store_true")
    parser.add_argument("--self-test-apply-in-temp", action="store_true")
    args = parser.parse_args()
    manifest = load_manifest()
    errors = verify_static_bundle(manifest)
    if args.self_test_apply_in_temp:
        errors.extend(self_test_apply_in_temp(manifest))
    elif args.catalog_repo:
        errors.extend(verify_post_apply(manifest, args.catalog_repo) if args.verify_post_apply else verify_preimages_and_dry_run(manifest, args.catalog_repo))
    if errors:
        print(f"FAIL ({len(errors)}): {errors}")
        return 1
    print("PASS: cli_only batch 3 (8 docs / 8 slots) W2 candidate apply patch bundle")
    return 0


if __name__ == "__main__":
    sys.exit(main())
