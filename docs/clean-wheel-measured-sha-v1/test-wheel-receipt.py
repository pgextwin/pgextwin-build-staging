#!/usr/bin/env python3
"""Offline fixture checks; no wheel acquisition, installation, or Windows build."""
import argparse
import hashlib
import importlib.util
import io
import pathlib
import types

parser = argparse.ArgumentParser()
parser.add_argument("candidate_dir", type=pathlib.Path)
args = parser.parse_args()
spec = importlib.util.spec_from_file_location("wheel_receipt", args.candidate_dir / "scripts/pinned-meson-ninja-wheels.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
checks = []

def check(name, condition):
    if not condition:
        raise AssertionError(name)
    checks.append(name)

def fact(b):
    return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

payloads = {"first.whl": b"fixture-one", "second.whl": b"fixture-two"}
pins = [{"filename": name, "url": "https://fixture.invalid/" + name, **fact(data)}
        for name, data in payloads.items()]

class Response(io.BytesIO):
    status = 200
    def __init__(self, data, url):
        super().__init__(data)
        self.url = url
    def geturl(self):
        return self.url

class Opener:
    def __init__(self, replacements=None, redirect=False):
        self.replacements = replacements or {}
        self.redirect = redirect
        self.calls = []
    def open(self, request, timeout):
        url = request.full_url
        name = url.rsplit("/", 1)[-1]
        self.calls.append(url)
        return Response(self.replacements.get(name, payloads[name]), "https://other.invalid/" + name if self.redirect else url)

roots = []
calls = []
def install(argv, **kwargs):
    paths = [pathlib.Path(v) for v in argv[-2:]]
    roots.append(paths[0].parent)
    calls.append(argv)
    assert [p.read_bytes() for p in paths] == list(payloads.values())
    return types.SimpleNamespace(returncode=0)

transport = Opener()
out = m.install_and_observe("orafce", 15, opener=transport, run=install, pins=pins)
check("exact fixture URLs only", transport.calls == [p["url"] for p in pins])
check("actual download facts emitted", [v["download"] for v in out["downloads"]]
      == [{"origin": p["url"], **fact(payloads[p["filename"]]), "redirectCount": 0} for p in pins])
check("receipt slot and identity", out["extension"] == "orafce" and out["pgMajor"] == 15)
check("only pre-measured local files installed", all(p in calls[0] for p in ("--no-index", "--no-deps", "--no-cache-dir", "--force-reinstall", "--isolated")))
check("owned originals deleted", out["originalsDeleted"] and not roots[0].exists() and not out["rawOriginalsUploaded"])

def fails(name, opener, run):
    try:
        m.install_and_observe("pg_stat_monitor", 19, opener=opener, run=run, pins=pins)
    except RuntimeError:
        check(name, True)
    else:
        raise AssertionError(name)

def never_install(*a, **kw):
    raise AssertionError("installer reached with mismatching bytes")

fails("same-length changed byte rejected by existing SHA pin",
      Opener({"first.whl": b"Fixture-one"}), never_install)
fails("oversized file not installed",
      Opener({"first.whl": b"fixture-one-extra"}), never_install)
fails("redirect not installed", Opener(redirect=True), never_install)

def failed_install(argv, **kw):
    install(argv, **kw)
    return types.SimpleNamespace(returncode=1)
fails("failed installation produces no receipt", Opener(), failed_install)
check("failed install owned cleanup", not roots[-1].exists())

def mutating_install(argv, **kw):
    result = install(argv, **kw)
    pathlib.Path(argv[-1]).write_bytes(b"changed")
    return result
fails("changed installed original cannot produce good receipt", Opener(), mutating_install)
check("changed original owned cleanup", not roots[-1].exists())

# The two production adapters use this exact helper, keep installed versions
# checked by their existing code, and no longer run unmeasured version-only pip.
for ext in ("orafce", "pg_stat_monitor"):
    adapter = (args.candidate_dir / "extensions" / ext / "adapter.ps1").read_text(encoding="utf-8")
    check(ext + " helper wiring", adapter.count("pinned-meson-ninja-wheels.py") == 1 and
          adapter.count("--extension '" + ext + "' --pg-major $PostgreSqlMajor") == 1 and
          "pip install --disable-pip-version-check --quiet 'meson==1.8.3'" not in adapter and
          "Get-PythonModuleVersion -PythonPath $python -Package 'meson'" in adapter and
          "Get-PythonModuleVersion -PythonPath $python -Package 'ninja'" in adapter)

print(f"{len(checks)}/{len(checks)} offline fixture checks PASS")
for name in checks:
    print("PASS", name)
