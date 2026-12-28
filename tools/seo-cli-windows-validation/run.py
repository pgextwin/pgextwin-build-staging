#!/usr/bin/env python3
"""Manual Windows-2022 validation of the exact #1685 distribution manifests.
Only public tool/checksum GETs; never install or execute pgextwin.exe.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
import zipfile


REPOSITORY = "pgextwin/pgextwin-build-staging"
REPOSITORY_ID = "1504524330"
REF = "refs/heads/rehearsal/seo-cli-windows-manifest-validation-v1"
MANIFEST_ROOT = "docs/seo-cli-distribution-manifests-v1"
WINGET_DIR = "winget/manifests/p/pgextwin/pgextwin/1.0.0"
SCOOP_FILE = "scoop/bucket/pgextwin.json"
MANIFESTS = {
    WINGET_DIR + "/pgextwin.pgextwin.yaml": "996a6013bbcd222f873fd1d9ca4fb58b566fc3ae485510930f1e9d65bda67706",
    WINGET_DIR + "/pgextwin.pgextwin.installer.yaml": "c5aea3761a705f48646a002231f9c8171485e7e277876c166212ca105f7dc05b",
    WINGET_DIR + "/pgextwin.pgextwin.locale.en-US.yaml": "a86eb2fd484b1dfe32ee2a876268d8a54e4443251354f4e371fb0cd469277827",
    SCOOP_FILE: "6d962f97cab57328971013ce2f3aa99f98846939692a1a78771626bf0e5aa197",
}
EXE_URL = "https://github.com/pgextwin/catalog/releases/download/cli-v1.0.0/pgextwin.exe"
EXE_SHA = "a86f8fc14f0ca887b039afe87c82d57ea523be8a0730d2d2a002eb36c878fbbe"
SUMS_URL = EXE_URL.rsplit("/", 1)[0] + "/SHA256SUMS.txt"
SUMS_SIZE = 368
SUMS_SHA = "07d112b2b56b0b114af1272d800332268360be039c07c488ddf5fefd75131d64"
WINGET_VERSION = "v1.30.320"
WINGET_URL = ("https://github.com/microsoft/winget-cli/releases/download/v1.30.320/"
              "Microsoft.DesktopAppInstaller_8wekyb3d8bbwe.msixbundle")
WINGET_SIZE = 219133260
WINGET_SHA = "b2e5161a4e767b18965712a709ddb1b9c01e277a315deb0e125637fa2e627a3c"
SCOOP_REPO = "https://github.com/ScoopInstaller/Scoop.git"
SCOOP_COMMIT = "e6aa3b366bdee8ed138c1e0f7b85192ebdd35d0f"
SCOOP_BLOBS = {
    "bin/checkver.ps1": "36fe4a58d6af1ebb52b2319939ed1bf207285ca6",
    "lib/autoupdate.ps1": "6caa30efa6406423cf1107e42e361fb5c9beec3d",
    "lib/core.ps1": "7ca74cebf15f6e01b66c8a1f501ad4b7f3b9b591",
    "lib/manifest.ps1": "b0c00421f1587022daa4136bc1c96eb062967a14",
    "lib/buckets.ps1": "4b29feae5293e5e7b0de95a0bbc266909cd91241",
    "lib/json.ps1": "d82dbb9b73361ed24b04e51039e477f40a561478",
    "lib/versions.ps1": "54783b3cba0f9459214f6cbbd62633f629fa62b6",
    "lib/download.ps1": "326d9d815c1195b75dcc50e84bb66f625a676725",
    "supporting/validator/bin/Newtonsoft.Json.dll": "3f6541a5d482332c19507902beaa4a14cbb12c88",
}
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")


class Hold(RuntimeError):
    """Fixed reason, never serialize a raw exception or path."""


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise Hold(reason)


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return hashlib.file_digest(source, "sha256").hexdigest()


def git_blob_bytes(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def git_blob(path: Path) -> str:
    return git_blob_bytes(path.read_bytes())


class ReleaseRedirect(urllib.request.HTTPRedirectHandler):
    def __init__(self):
        self.hops = 0

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        parsed = urllib.parse.urlsplit(newurl)
        require(parsed.scheme == "https" and parsed.hostname in {
            "github.com", "release-assets.githubusercontent.com",
            "objects.githubusercontent.com", "github-releases.githubusercontent.com",
        } and parsed.port in (None, 443) and not parsed.username
                and not parsed.password and self.hops < 4, "UNEXPECTED_PUBLIC_REDIRECT")
        self.hops += 1
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download_pinned(url: str, dst: Path, size: int, expected_sha: str) -> dict:
    require(urllib.parse.urlsplit(url).hostname == "github.com"
            and url.startswith("https://github.com/"), "UNEXPECTED_PUBLIC_ORIGIN")
    # Anonymous HTTPS, no inherited repository token, no executable launch.
    opener = urllib.request.build_opener(ReleaseRedirect())
    request = urllib.request.Request(url, headers={
        "User-Agent": "pgextwin-manifest-validation/1.0",
        "Accept": "application/octet-stream", "Accept-Encoding": "identity",
    })
    count, digest = 0, hashlib.sha256()
    with opener.open(request, timeout=90) as response, dst.open("xb") as output:
        require(response.status == 200, "PUBLIC_GET_NOT_200")
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            require(count <= size, "PUBLIC_ASSET_SIZE_MISMATCH")
            output.write(chunk)
            digest.update(chunk)
    require(count == size and digest.hexdigest() == expected_sha
            and sha256(dst) == expected_sha, "PUBLIC_ASSET_PIN_MISMATCH")
    return {"httpStatus": 200, "bytes": count, "sha256": digest.hexdigest()}


def safe_parts(member: str) -> tuple[str, ...]:
    # Extraction only into a newly allocated fixture directory.
    require(not member.startswith(("/", "\\")) and "\\" not in member
            and ":" not in member, "UNSAFE_ARCHIVE_MEMBER")
    pieces = tuple(member.rstrip("/").split("/"))
    require(bool(pieces) and all(x not in ("", ".", "..") and
            not x.endswith((".", " ")) and not re.search(r'[<>:"|?*\x00-\x1f]', x)
            for x in pieces), "UNSAFE_ARCHIVE_MEMBER")
    return pieces


def extract_local_zip(archive: Path, output: Path) -> None:
    output.mkdir()
    seen = set()
    total = 0
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            pieces = safe_parts(info.filename)
            relative = "/".join(pieces).casefold()
            require(relative not in seen and
                    not stat.S_ISLNK((info.external_attr >> 16) & 0xffff),
                    "UNSAFE_ARCHIVE_MEMBER")
            seen.add(relative)
            total += info.file_size
            require(total <= 2 * 1024**3, "ARCHIVE_TOO_LARGE")
            dest = output.joinpath(*pieces)
            if info.is_dir():
                dest.mkdir(parents=True, exist_ok=True)
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as inp, dest.open("xb") as out:
                    shutil.copyfileobj(inp, out)


def unpack_winget(bundle: Path, scratch: Path) -> Path:
    # Official README describes unpacking MSIX on Server 2022 as experimental.
    # No package registration, dependencies installation, or PATH changes.
    with zipfile.ZipFile(bundle) as z:
        manifest = z.getinfo("AppxMetadata/AppxBundleManifest.xml")
        require(manifest.file_size <= 1024 * 1024, "WINGET_BUNDLE_LAYOUT")
        root = ET.fromstring(z.read(manifest))
        # The pinned v1.30.320 bundle contains both the x64 application
        # and an older x64 IsStub=true entry under AppxMetadata/Stub.
        app = [p.attrib for p in root.iter()
               if p.tag.rsplit("}", 1)[-1] == "Package"
               and p.attrib.get("Architecture", "").lower() == "x64"
               and p.attrib.get("Type", "").lower() == "application"
               and p.attrib.get("IsStub", "false").lower() != "true"]
        require(len(app) == 1
                and app[0].get("IsStub", "false").lower() == "false"
                and app[0].get("Version") == "1.30.320.0"
                and app[0].get("FileName") == "AppInstaller_x64.msix",
                "WINGET_BUNDLE_LAYOUT")
        name = app[0]["FileName"]
        require(len(safe_parts(name)) == 1 and name.lower().endswith(".msix"),
                "WINGET_BUNDLE_LAYOUT")
        item = z.getinfo(name)
        require(item.file_size <= 512 * 1024**2, "WINGET_BUNDLE_LAYOUT")
        x64 = scratch / "x64.msix"
        with z.open(item) as inp, x64.open("xb") as out:
            shutil.copyfileobj(inp, out)
    appdir = scratch / "winget-x64"
    extract_local_zip(x64, appdir)
    executable = appdir / "winget.exe"
    require(executable.is_file() and not executable.is_symlink(), "WINGET_CLIENT_MISSING")
    return executable


def isolated_env(home: Path) -> dict[str, str]:
    home.mkdir(parents=True, exist_ok=True)
    env = {k: os.environ[k] for k in [
        "SystemRoot", "windir", "SystemDrive", "ComSpec", "PATH", "PATHEXT",
        "ProgramFiles", "ProgramFiles(x86)", "ProgramW6432", "ProgramData",
        "PROCESSOR_ARCHITECTURE", "NUMBER_OF_PROCESSORS", "PSModulePath",
        "OS",
    ] if k in os.environ}
    for k in ["TEMP", "TMP", "USERPROFILE", "HOME", "LOCALAPPDATA", "APPDATA",
              "XDG_CONFIG_HOME", "GH_CONFIG_DIR", "SCOOP", "SCOOP_GLOBAL", "SCOOP_CACHE"]:
        p = home / k.lower()
        p.mkdir(parents=True, exist_ok=True)
        env[k] = str(p)
    env.update({"GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull, "NO_COLOR": "1", "TERM": "dumb"})
    # Scoop's Get-GitHubToken sees no SCOOP_GH_TOKEN, GH_TOKEN, GITHUB_TOKEN
    # or configured token; checkout credential is not inherited.
    return env


def execute(argv: list[str], cwd: Path, env: dict, timeout: int = 120):
    # Do not serialize subprocess stdout/stderr; only bounded result markers.
    return subprocess.run(argv, cwd=cwd, env=env, capture_output=True, timeout=timeout,
                          encoding="utf-8", errors="replace", check=False)


def normalized_output(result) -> str:
    return ANSI.sub("", result.stdout).replace("\r\n", "\n")


def checkver_matches(result) -> bool:
    lines = [line.strip() for line in normalized_output(result).splitlines()]
    return result.returncode == 0 and lines.count("pgextwin: 1.0.0") == 1


def firewall(pwsh: str, work: Path, env: dict, winget: Path, name: str, remove=False):
    env = dict(env, PGEXTWIN_WINGET_PROBE_PATH=str(winget), PGEXTWIN_WINGET_RULE=name)
    if remove:
        command = r"""
$ErrorActionPreference='Stop'
$rule = Get-NetFirewallRule -Name $env:PGEXTWIN_WINGET_RULE -ErrorAction SilentlyContinue
if ($rule) { Remove-NetFirewallRule -Name $env:PGEXTWIN_WINGET_RULE -ErrorAction Stop }
if (Get-NetFirewallRule -Name $env:PGEXTWIN_WINGET_RULE -ErrorAction SilentlyContinue) { throw 'RULE_REMAINS' }
"""
    else:
        command = r"""
$ErrorActionPreference='Stop'
$profiles = @(Get-NetConnectionProfile)
if ($profiles.Count -eq 0) { throw 'PROFILE_UNKNOWN' }
foreach ($profile in $profiles) {
    $name = if ($profile.NetworkCategory -eq 'DomainAuthenticated') {'Domain'} else {[string]$profile.NetworkCategory}
    if ((Get-NetFirewallProfile -Name $name -PolicyStore ActiveStore).Enabled -ne 'True') { throw 'PROFILE_NOT_ENABLED' }
}
New-NetFirewallRule -Name $env:PGEXTWIN_WINGET_RULE -DisplayName $env:PGEXTWIN_WINGET_RULE `
    -Direction Outbound -Action Block -Program $env:PGEXTWIN_WINGET_PROBE_PATH -Profile Any -Enabled True | Out-Null
$rule = Get-NetFirewallRule -Name $env:PGEXTWIN_WINGET_RULE -PolicyStore ActiveStore
$app = $rule | Get-NetFirewallApplicationFilter
if ($rule.Enabled -ne 'True' -or $rule.Direction -ne 'Outbound' -or $rule.Action -ne 'Block' -or
    [Environment]::ExpandEnvironmentVariables($app.Program) -ine $env:PGEXTWIN_WINGET_PROBE_PATH) { throw 'RULE_INACTIVE' }
"""
    result = execute([pwsh, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", command],
                     work, env, 45)
    return result.returncode == 0


def winget_probe(scratch: Path, manifests: Path, pwsh: str, row: dict) -> None:
    row["phase"] = "PINNED_CLIENT_GET"
    bundle = scratch / "winget.msixbundle"
    row["officialBundle"] = download_pinned(WINGET_URL, bundle, WINGET_SIZE, WINGET_SHA)
    row["phase"] = "EXPERIMENTAL_MSIX_EXTRACTION"
    winget = unpack_winget(bundle, scratch)
    env = isolated_env(scratch / "winget-home")
    name = "pgextwin-winget-manifest-" + uuid.uuid4().hex
    try:
        row["phase"] = "TEMPORARY_WINGET_EGRESS_BLOCK"
        row["egressBlocked"] = firewall(pwsh, scratch, env, winget, name)
        require(row["egressBlocked"], "WINGET_LOCAL_ISOLATION_UNAVAILABLE")
        row["phase"] = "NATIVE_CLIENT_VERSION"
        result = execute([str(winget), "--version"], winget.parent, env, 45)
        row["versionExitCode"] = result.returncode
        require(result.returncode == 0 and normalized_output(result).strip() == WINGET_VERSION,
                "WINGET_EXPERIMENTAL_CLIENT_UNAVAILABLE")
        row["clientVersion"] = WINGET_VERSION
        row["phase"] = "NATIVE_WINGET_VALIDATE"
        result = execute([str(winget), "validate", "--manifest", str(manifests / WINGET_DIR),
                          "--disable-interactivity"], winget.parent, env, 120)
        row["validateExitCode"] = result.returncode
        require(result.returncode == 0, "WINGET_VALIDATE_FAILED")
        row["status"] = "PASS"
    finally:
        row["egressRuleRemoved"] = firewall(pwsh, scratch, env, winget, name, remove=True)
        require(row["egressRuleRemoved"], "WINGET_EGRESS_RULE_CLEANUP_FAILED")


def materialize_pinned_scoop_blobs(git: str, gitdir: Path, source: Path,
                                  scratch: Path, env: dict) -> None:
    # Git archive honors the upstream * text eol=crlf attribute. The nine
    # existing pins are raw Git objects, not archive-converted worktree bytes.
    # Retrieve only those exact commit:path objects, without text decoding.
    for path, blob in SCOOP_BLOBS.items():
        result = subprocess.run([git, "-C", str(gitdir), "cat-file", "blob",
                                 SCOOP_COMMIT + ":" + path], cwd=scratch, env=env,
                                capture_output=True, timeout=120, check=False)
        require(result.returncode == 0 and git_blob_bytes(result.stdout) == blob,
                "SCOOP_SOURCE_BLOB_MISMATCH")
        dest = source / path
        require(dest.is_file() and not dest.is_symlink(), "SCOOP_SOURCE_BLOB_MISMATCH")
        dest.write_bytes(result.stdout)


def scoop_probe(scratch: Path, manifests: Path, pwsh: str, git: str, row: dict) -> None:
    row["phase"] = "PINNED_SCOOP_SOURCE"
    env = isolated_env(scratch / "scoop-home")
    gitdir = scratch / "scoop-git"
    gitdir.mkdir()
    commands = [
        [git, "-C", str(gitdir), "init", "--quiet"],
        [git, "-C", str(gitdir), "-c", "credential.helper=", "fetch",
         "--no-tags", "--depth=1", SCOOP_REPO, SCOOP_COMMIT],
    ]
    for argv in commands:
        require(execute(argv, scratch, env, 120).returncode == 0, "SCOOP_SOURCE_FETCH_FAILED")
    got = execute([git, "-C", str(gitdir), "rev-parse", "FETCH_HEAD"], scratch, env)
    require(got.returncode == 0 and got.stdout.strip() == SCOOP_COMMIT, "SCOOP_COMMIT_MISMATCH")
    row["sourceCommit"] = SCOOP_COMMIT
    archive = scratch / "scoop-source.zip"
    require(execute([git, "-C", str(gitdir), "archive", "--format=zip",
                     "--output=" + str(archive), SCOOP_COMMIT], scratch, env).returncode == 0,
            "SCOOP_SOURCE_ARCHIVE_FAILED")
    source = scratch / "scoop-source"
    extract_local_zip(archive, source)
    materialize_pinned_scoop_blobs(git, gitdir, source, scratch, env)
    row["sourceBlobsMatched"] = sum(git_blob(source / path) == blob
                                    for path, blob in SCOOP_BLOBS.items())
    require(row["sourceBlobsMatched"] == len(SCOOP_BLOBS), "SCOOP_SOURCE_BLOB_MISMATCH")
    manifest = manifests / SCOOP_FILE
    row["phase"] = "NATIVE_SCOOP_CHECKVER"
    result = execute([pwsh, "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
                      str(source / "bin/checkver.ps1"), "-App", str(manifest),
                      "-ThrowError"], source, env, 120)
    row["checkverExitCode"] = result.returncode
    require(checkver_matches(result), "SCOOP_CHECKVER_NOT_EXACT_CLI_VERSION")
    row["checkverVersion"] = "1.0.0"
    row["releaseTag"] = "cli-v1.0.0"
    row["phase"] = "PINNED_CHECKSUM_SIDECAR"
    sums = scratch / "SHA256SUMS.txt"
    row["checksumSidecar"] = download_pinned(SUMS_URL, sums, SUMS_SIZE, SUMS_SHA)
    values = re.findall(r"(?m)^([a-fA-F0-9]{64})[ \t]+\*?pgextwin\.exe\r?$",
                        sums.read_bytes().decode("utf-8"))
    require(values == [EXE_SHA], "CHECKSUM_SIDECAR_EXE_ENTRY_MISMATCH")
    row["phase"] = "NATIVE_SCOOP_HASH_EXTRACTION"
    result = execute([pwsh, "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
                      str(Path(__file__).with_name("scoop-hash-probe.ps1")),
                      "-ScoopRoot", str(source), "-ManifestPath", str(manifest)],
                     source, env, 120)
    row["hashExitCode"] = result.returncode
    marker = "PGEXTWIN_SCOOP_HASH:" + EXE_SHA
    require(result.returncode == 0 and normalized_output(result).splitlines().count(marker) == 1,
            "SCOOP_NATIVE_HASH_MISMATCH")
    row["assetName"] = "pgextwin.exe"
    row["hashExtracted"] = EXE_SHA
    row["status"] = "PASS"


def record_failure(row: dict, e: BaseException) -> None:
    row["status"] = "HOLD" if isinstance(e, Hold) else "ERROR"
    row["reason"] = str(e) if isinstance(e, Hold) else type(e).__name__
    if isinstance(e, subprocess.TimeoutExpired):
        row["timedOut"] = True


def readonly_owned_unlink(root: Path, path: str, operation, error: OSError,
                          *, windows: bool) -> bool:
    # A Windows read-only file attribute can block an otherwise valid unlink.
    # Do not retry ACL/share violations, links, directories, or anything
    # outside this invocation's freshly allocated scratch directory.
    if not (windows and isinstance(error, PermissionError)
            and getattr(error, "winerror", None) == 5
            and operation in (os.unlink, os.remove)):
        return False
    root = Path(os.path.abspath(root))
    candidate = Path(os.path.abspath(path))
    try:
        relative = candidate.relative_to(root)
        if not relative.parts:
            return False
        current = root
        for part in relative.parts[:-1]:
            info = current.lstat()
            if (not stat.S_ISDIR(info.st_mode) or
                    info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
                return False
            current = current / part
        info = current.lstat()
        if (not stat.S_ISDIR(info.st_mode) or
                info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            return False
        info = candidate.lstat()
        return (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and not info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
                and bool(info.st_file_attributes & stat.FILE_ATTRIBUTE_READONLY))
    except (OSError, ValueError, AttributeError):
        return False


def cleanup_owned_scratch(root: Path, detail: dict) -> bool:
    detail["readOnlyFileRetries"] = 0

    def onerror(operation, path, exc_info):
        error = exc_info[1]
        detail["failureOperation"] = ("UNLINK" if operation in (os.unlink, os.remove)
                                      else "RMDIR" if operation is os.rmdir else "OTHER")
        winerror = getattr(error, "winerror", None)
        detail["win32Code"] = winerror if isinstance(winerror, int) and 0 <= winerror <= 65535 else None
        if not readonly_owned_unlink(root, path, operation, error, windows=os.name == "nt"):
            raise error
        # Windows chmod changes only the read-only file attribute here.
        # One retry of this exact unlink; no ACL or process changes.
        detail["readOnlyFileRetries"] += 1
        os.chmod(path, stat.S_IWRITE)
        operation(path)
        detail.pop("failureOperation", None)
        detail.pop("win32Code", None)

    try:
        shutil.rmtree(root, onerror=onerror)
        return not root.exists()
    except OSError as error:
        detail["failureKind"] = ("PERMISSION_ERROR" if isinstance(error, PermissionError)
                                 else "OS_ERROR")
        return False


def count_exact(root: Path) -> int:
    return sum((root / path).is_file() and sha256(root / path) == pin
               for path, pin in MANIFESTS.items())


def main() -> int:
    env = os.environ
    receipt_path = Path(env["RUNNER_TEMP"]) / "pgextwin-cli-distribution-windows-receipt.json"
    receipt = {
        "schema": "pgextwin.cli-distribution-windows-validation-receipt/v1",
        "status": "HOLD", "phase": "DISPATCH_SCOPE", "commit": env.get("GITHUB_SHA"),
        "runId": env.get("GITHUB_RUN_ID"), "runAttempt": env.get("GITHUB_RUN_ATTEMPT"),
        "runner": "windows-2022", "manifestOrigin": "staging#1685",
        "manifestReadback": {"before": 0, "after": 0}, "scratchCleanup": False,
        "winget": {"status": "NOT_RUN", "experimentalUnregisteredClient": True,
                   "dryRun": "NOT_RUN_NO_DOCUMENTED_INSTALL_DRY_RUN",
                   "packageInstallAttempted": False},
        "scoop": {"status": "NOT_RUN", "version": "v0.6.0", "updatedManifest": False,
                  "packageInstallAttempted": False},
        "targetExecutableDownloaded": False, "targetExecutableExecuted": False,
        "externalSubmission": False, "externalRegistration": False,
        "seoExternalExecuted": "0/6",
    }
    scratch = None
    worktree = None
    ok = False
    try:
        require(os.name == "nt" and env.get("GITHUB_ACTIONS") == "true"
                and env.get("RUNNER_OS") == "Windows" and env.get("RUNNER_ARCH") == "X64"
                and env.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
                and env.get("GITHUB_REPOSITORY") == REPOSITORY
                and env.get("GITHUB_REPOSITORY_ID") == REPOSITORY_ID
                and env.get("GITHUB_REF") == REF and env.get("GITHUB_RUN_ATTEMPT") == "1"
                and re.fullmatch(r"[0-9a-f]{40}", env.get("EXPECTED_COMMIT", ""))
                and env.get("GITHUB_SHA") == env.get("EXPECTED_COMMIT"),
                "INVALID_DISPATCH_SCOPE")
        repo = Path(env["GITHUB_WORKSPACE"])
        git, pwsh = shutil.which("git.exe"), shutil.which("pwsh.exe")
        require(isinstance(git, str) and isinstance(pwsh, str), "REQUIRED_RUNNER_TOOL_MISSING")
        scratch = Path(tempfile.mkdtemp(prefix="pgextwin-distribution-", dir=env["RUNNER_TEMP"]))
        clean = isolated_env(scratch / "git-home")
        head = execute([git, "-C", str(repo), "rev-parse", "HEAD"], repo, clean, 30)
        require(head.returncode == 0 and head.stdout.strip() == env["EXPECTED_COMMIT"],
                "CHECKOUT_IDENTITY_MISMATCH")
        receipt["phase"] = "MANIFEST_PREIMAGES"
        worktree = repo / MANIFEST_ROOT
        require(count_exact(worktree) == len(MANIFESTS), "ORIGINAL_1685_MANIFEST_MISMATCH")
        staged = scratch / "manifests"
        for relative in MANIFESTS:
            dest = staged / relative
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(worktree / relative, dest)
        receipt["manifestReadback"]["before"] = count_exact(staged)
        require(receipt["manifestReadback"]["before"] == len(MANIFESTS), "MANIFEST_COPY_MISMATCH")
        receipt["phase"] = "CLIENT_OBSERVATIONS"
        for name, operation in [
            ("winget", lambda: winget_probe(scratch, staged, pwsh, receipt["winget"])),
            ("scoop", lambda: scoop_probe(scratch, staged, pwsh, git, receipt["scoop"])),
        ]:
            try:
                operation()
            except Exception as e:
                record_failure(receipt[name], e)
        receipt["manifestReadback"]["after"] = min(count_exact(worktree), count_exact(staged))
        ok = (receipt["manifestReadback"]["after"] == len(MANIFESTS) and
              all(receipt[x]["status"] == "PASS" for x in ["winget", "scoop"]))
        receipt["phase"] = "COMPLETE" if ok else "CLIENT_OBSERVATIONS_INCOMPLETE"
    except Exception as e:
        record_failure(receipt, e)
    finally:
        if scratch is not None:
            receipt["scratchCleanupDetail"] = {}
            receipt["scratchCleanup"] = cleanup_owned_scratch(
                scratch, receipt["scratchCleanupDetail"])
        ok = ok and receipt["scratchCleanup"]
        if not receipt["scratchCleanup"] and receipt["phase"] == "COMPLETE":
            receipt["phase"] = "SCRATCH_CLEANUP"
        receipt["status"] = "PASS" if ok else "HOLD"
        receipt_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
