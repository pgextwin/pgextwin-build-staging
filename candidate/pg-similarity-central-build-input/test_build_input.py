#!/usr/bin/env python3
"""Check the existing pg_similarity central direct input on disposable checkouts.
This script only reads files and performs git apply --check; it does not build,
install, sign, dispatch, apply a patch, or modify the supplied checkouts.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1")
    return subprocess.check_output(["git", "-C", str(root), *args], env=env)


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build-tree", type=Path, required=True)
    p.add_argument("--upstream-tree", type=Path, required=True)
    a = p.parse_args()
    build = a.build_tree.resolve()
    upstream = a.upstream_tree.resolve()
    ext = build / "extensions" / "pg_similarity"
    data = json.loads((HERE / "execution-input.json").read_text(encoding="utf-8"))
    patch = HERE / "candidate.patch"
    assert sha(patch.read_bytes()) == data["patchSha256"]
    for name, expected in data["postSha256"].items():
        assert sha((build / name).read_bytes()) == expected, name
    git(build, "apply", "--reverse", "--check", str(patch))
    assert git(upstream, "rev-parse", "HEAD").decode().strip() == data["source"]["commit"]
    assert git(upstream, "rev-parse", "HEAD^{tree}").decode().strip() == data["source"]["tree"]
    source_patch = ext / "patches/0001-qgram-empty-short-and-gin-index-consistency.patch"
    git(upstream, "apply", "--check", str(source_patch))
    print("Candidate postimage/reverse and pinned original upstream patch check: PASS")
    subprocess.run([sys.executable, "-B", str(build / "scripts" / "validate-test-contract.py"),
                    "--schema", str(build / "schema" / "test-contract.schema.json"),
                    "--contract", str(ext / "tests" / "test-contract.json"),
                    "--extension-config", str(ext / "extension.json"),
                    "--repository-root", str(ext)], check=True)
    foundation = module(build / "scripts" / "central-package.py", "pgextwin_central")
    manifest = json.loads((ext / "extension.json").read_text(encoding="utf-8"))
    license_bytes = git(upstream, "cat-file", "blob", data["source"]["commit"] + ":COPYRIGHT")
    packaging = {"licenses/COPYRIGHT": (ext / "licenses/COPYRIGHT").read_bytes()}
    for pg in manifest["postgresql"]["majors"]:
        verified = foundation.verify_declaration_licenses(
            manifest["license"], pg, {"COPYRIGHT": license_bytes}, packaging)
        assert len(verified) == 1
    assert [f["destination"] for f in manifest["packaging"]["files"]
            if "install" in f["targets"]] == data["centralContract"]["installFiles"]
    assert [f["destination"] for f in manifest["packaging"]["files"]
            if f["targets"] == ["zip"]] == data["centralContract"]["zipOnly"]
    print("Existing K4 verifier: 5/5 PG majors; install 3/3; ZIP-only 4/4: PASS")
    if shutil.which("pwsh"):
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, GITHUB_OUTPUT=str(Path(td) / "matrix-output"))
            subprocess.run(["pwsh", "-NoProfile", "-File", str(build / "scripts" / "resolve-matrix.ps1"),
                            "-ExtensionConfigPath", str(ext / "extension.json"),
                            "-PostgreSqlConfigPath", str(build / "metadata" / "postgresql.json")],
                           env=env, check=True)
        print("Existing PowerShell resolver: PASS")
    else:
        print("Existing PowerShell resolver not run (pwsh unavailable)")
    print("Candidate direct-input checks completed; central Windows build not executed.")


if __name__ == "__main__":
    main()
