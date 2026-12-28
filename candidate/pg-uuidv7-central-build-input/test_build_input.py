#!/usr/bin/env python3
"""Exercise this direct-input patch using existing validators and a pinned source checkout.
Run on a disposable checkout of pgextwin/build after applying candidate.patch;
this script never applies the patch, builds a release, or signs anything.
"""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build-tree", type=Path, required=True)
    p.add_argument("--upstream-tree", type=Path, required=True)
    a = p.parse_args()
    build = a.build_tree.resolve()
    upstream = a.upstream_tree.resolve()
    ext = build / "extensions" / "pg_uuidv7"
    data = json.loads((HERE / "execution-input.json").read_text(encoding="utf-8"))
    assert hashlib.sha256((HERE / "candidate.patch").read_bytes()).hexdigest() == data["patchSha256"]
    for name, expected in data["postSha256"].items():
        assert hashlib.sha256((build / name).read_bytes()).hexdigest() == expected, name
    subprocess.run(["git", "-C", str(build), "apply", "--reverse", "--check",
                    str(HERE / "candidate.patch")], check=True)
    print(f"Postimage and reverse check: {len(data['postSha256'])}/{len(data['postSha256'])}")
    subprocess.run(["python", "-B", str(build / "scripts" / "validate-test-contract.py"),
                    "--schema", str(build / "schema" / "test-contract.schema.json"),
                    "--contract", str(ext / "tests" / "test-contract.json"),
                    "--extension-config", str(ext / "extension.json"),
                    "--repository-root", str(ext)], check=True)
    foundation = module(build / "scripts" / "central-package.py", "pgextwin_central")
    source = module(ext / "build-source-bundle.py", "pg_uuidv7_source")
    declaration = json.loads((ext / "extension.json").read_text(encoding="utf-8"))
    entries = source.upstream_entries(upstream)
    pinned_source = {name: contents for name, (_, contents) in entries.items()}
    packaging = {e["repositoryPath"]: (ext / e["repositoryPath"]).read_bytes()
                 for e in declaration["license"]["files"]}
    for pg in declaration["postgresql"]["majors"]:
        verified = foundation.verify_declaration_licenses(
            declaration["license"], pg, pinned_source, packaging)
        assert len(verified) == len(packaging)
    print(f"Existing central K4 verifier: {len(packaging)} license entries across 5 declared majors")
    additions = {name: (ext / name).read_bytes() for name in source.ADDITIONS}
    one, two = io.BytesIO(), io.BytesIO()
    count = source.write_bundle(one, entries, additions)
    assert source.write_bundle(two, entries, additions) == count
    assert one.getvalue() == two.getvalue()
    with zipfile.ZipFile(one) as z:
        assert z.testzip() is None
        assert len(z.namelist()) == count == len(entries) + len(additions)
        for path, contents in pinned_source.items():
            assert z.read(source.ROOT + path) == contents
        for path, contents in additions.items():
            assert z.read(source.ROOT + "pgextwin/" + path.removeprefix("licenses/")) == contents
    print(f"Corresponding source: {len(entries)} upstream + {len(additions)} actual build recipe files, CRC, exact bytes and repeat equality")
    assert declaration["packaging"]["sqlVersion"] == "1.8"
    assert [f["destination"] for f in declaration["packaging"]["files"] if "install" in f["targets"]] == [
        "lib/pg_uuidv7.dll", "share/extension/pg_uuidv7.control", "share/extension/pg_uuidv7--1.8.sql"
    ]
    assert any(f["destination"] == "SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip"
               and f["targets"] == ["zip"] for f in declaration["packaging"]["files"])
    if shutil.which("pwsh"):
        with tempfile.TemporaryDirectory() as td:
            env = dict(os.environ, GITHUB_OUTPUT=str(Path(td) / "matrix-output"))
            subprocess.run(["pwsh", "-NoProfile", "-File", str(build / "scripts" / "resolve-matrix.ps1"),
                            "-ExtensionConfigPath", str(ext / "extension.json"),
                            "-PostgreSqlConfigPath", str(build / "metadata" / "postgresql.json")],
                           env=env, check=True)
        print("Existing resolver: PASS")
    else:
        print("Existing PowerShell resolver not run (pwsh unavailable)")
    print("Candidate direct input validation completed; central Windows compile not executed.")


if __name__ == "__main__":
    main()
