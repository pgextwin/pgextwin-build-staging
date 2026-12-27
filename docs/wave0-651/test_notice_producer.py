#!/usr/bin/env python3
"""Offline regression for the exact #651 plpgsql_check producer correction.

Uses only synthetic Git objects and ZIPs. Exercises the Python blob copier
embedded in the real PowerShell producer; Windows PowerShell/build/SBOM
and the five new real artifacts are deliberately not executed here.
"""
import hashlib
import io
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[2]
INVOKE = ROOT / "scripts/invoke-central-build.ps1"
WINDOWS_PACKAGE = ROOT / "scripts/windows-package.ps1"
OLD_BLOB = "01ddc14d89b9f075e4a063b18c46998d6cf6bab9"
PIN = "12c9e748218eac6c04a5dd57b4a6974826fbbf6d"


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def archive(members):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, path in members.items():
            z.write(path, name)
    with zipfile.ZipFile(io.BytesIO(stream.getvalue())) as z:
        assert z.testzip() is None
        return {name: z.read(name) for name in z.namelist()}


def run():
    source = INVOKE.read_bytes()
    text = source.decode("utf-8")
    body = re.search(r"(?ms)^    \$readmeScript = @'\n(.*?)^'@\n", text)
    assert body, "embedded producer copier not found"
    block = re.search(r"(?ms)^# #651 compares.*?^}\n", text)
    assert block and text.count("    $readmePlan[0]['source'] = $rawReadme") == 1
    original = source.replace(("\n" + block.group(0)).encode("utf-8"), b"", 1)
    assert hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest() == OLD_BLOB
    assert text.index("$plan = Resolve-WindowsPackage") < block.start() < text.index("Copy-PackageFiles $plan $env:PGROOT install")
    assert text.index("Write-WindowsPackageStage $plan") < text.index("Get-PackageFinalizerInputs $tokens")
    assert all(s in block.group(0) for s in (
        "$tokens.extensionName -ceq 'plpgsql_check'",
        "$tokens.upstreamRepository -ceq 'okbob/plpgsql_check'",
        f"$tokens.upstreamCommit -ceq '{PIN}'",
        "$_.destination -ceq 'UPSTREAM-README.md'",
    ))
    assert "[IO.File]::Copy($file.source, $destination, $true)" in WINDOWS_PACKAGE.read_text(encoding="utf-8")

    with tempfile.TemporaryDirectory(prefix="pgextwin-readme-producer-test-") as directory:
        root = Path(directory)
        repo = root / "upstream"
        repo.mkdir()
        git(repo, "init", "-q")
        git(repo, "config", "user.email", "test@example.invalid")
        git(repo, "config", "user.name", "Local fixture")
        git(repo, "config", "core.autocrlf", "false")
        raw = b"".join(f"fixture {i:04d} \u65e5\u672c\u8a9e\n".encode("utf-8") for i in range(1257))
        readme = repo / "README.md"
        readme.write_bytes(raw)
        git(repo, "add", "README.md")
        git(repo, "commit", "-qm", "fixture")
        commit = git(repo, "rev-parse", "HEAD").decode().strip()

        # Reproduce normal Git checkout text conversion, not Python normalization.
        git(repo, "config", "core.autocrlf", "true")
        readme.unlink()
        git(repo, "checkout", "--", "README.md")
        checkout = readme.read_bytes()
        assert checkout == raw.replace(b"\n", b"\r\n") and checkout != raw

        helper = root / "copy.py"
        helper.write_text(body.group(1), encoding="utf-8")
        copied = root / "readme.raw"
        subprocess.run([sys.executable, str(helper), str(repo), commit, str(copied)], check=True)
        assert copied.read_bytes() == raw
        assert readme.read_bytes() == checkout

        # Equivalent binary plan copy + ZIP projection; only README changes.
        license_path = root / "LICENSE"
        license_path.write_bytes(b"fixture license\n")
        old_stage = root / "old.md"
        new_stage = root / "new.md"
        shutil.copyfile(readme, old_stage)
        shutil.copyfile(copied, new_stage)
        old_zip = archive({"UPSTREAM-README.md": old_stage, "LICENSE": license_path})
        new_zip = archive({"UPSTREAM-README.md": new_stage, "LICENSE": license_path})
        assert old_zip["UPSTREAM-README.md"] == checkout
        assert new_zip["UPSTREAM-README.md"] == raw
        assert new_zip["LICENSE"] == old_zip["LICENSE"]
        assert len(old_zip["UPSTREAM-README.md"]) - len(new_zip["UPSTREAM-README.md"]) == 1257

        # Source object failure must not produce an empty or substituted member.
        missing = root / "missing.raw"
        failed = subprocess.run([sys.executable, str(helper), str(repo), "0" * 40, str(missing)],
                                capture_output=True)
        assert failed.returncode != 0 and not missing.exists()

        # Explicit commit argument, rather than the mutable working-tree bytes.
        readme.write_bytes(b"uncommitted change\n")
        subprocess.run([sys.executable, str(helper), str(repo), commit, str(copied)], check=True)
        assert copied.read_bytes() == raw
        assert readme.read_bytes() == b"uncommitted change\n"
    print("PASS: scoped producer insertion; Git CRLF reproduced; pinned raw blob copied; "
          "ZIP README corrected; other member unchanged; missing blob fails; checkout not modified")


if __name__ == "__main__":
    run()
