"""Local-only fixture tests for the #589 roaring owned-module hook.

No subprocess, database, Windows, network, real PID or actual loaded module is
used. Optionally rehash the five already-retained historical package archives,
then run the same simulated observation against their exact DLL bytes.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from types import SimpleNamespace
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HOOK = ROOT / "docs/final-witness-recovery-v1/templates/roaring-owned-module-witness.py"
LOCK = ROOT / "docs/final-witness-recovery-v1/roaring-owned-module-witness-lock.json"
PASS_STATUS = "PASS_BOUNDED_OWNED_LOADED_MODULE_WITNESS_ONLY"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def loaded(path):
    ns = {}
    exec(compile(path.read_bytes(), str(path), "exec"), ns)
    return ns


def alternate(data):
    return bytes([data[0] ^ 1]) + data[1:]


def simulate(ns, data, case="normal", create=True):
    """The supplied data are bytes in a virtual owned path, not a loaded DLL."""
    pg = "/fixture/pgsql"
    dll = pg + "/lib/roaringbitmap.dll"
    db = ("pgextwin_witness_" if create else "pgextwin_regress_") + "0123456789abcdef"
    state = {"data": data, "calls": 0, "launched": 0}
    expected = {"bytes": len(data), "sha256": digest(data)}
    start = "1798179000.123456"
    post_pid, backend_pid = 4000, 4001
    if case == "wrong_initial_bytes":
        state["data"] = alternate(data)
    row = {"pid": backend_pid, "postmasterStart": start, "database": db,
           "loopback": "127.0.0.1", "installed": "1.3", "rb32Type": True,
           "rb64Type": True, "rb32Card": 3, "rb64Card": 3}
    if case == "float_rb32":
        row["rb32Card"] = 3.0
    if case == "float_rb64":
        row["rb64Card"] = 3.0
    if case == "unexpected_api_field":
        row["additional"] = "not produced by the fixed query"
    if case == "nonfinite_api_field":
        row["additional"] = float("inf")
    if case == "wrong_db":
        row["database"] = "another_fixture"
    if case == "wrong_cardinality":
        row["rb64Card"] = 2
    if case == "wrong_api_pid_type":
        row["pid"] = float(backend_pid)
    if case == "wrong_extension":
        row["installed"] = "1.2"
    first = json.dumps(row)
    if case == "duplicate_api_pid":
        first = '{"pid":0,' + first[1:]
    if case == "duplicate_api_card":
        first = '{"rb32Card":0,' + first[1:]
    second = first
    if case == "different_backend":
        second = json.dumps({**row, "pid": backend_pid + 1})
    # Fake output is exactly the ordered output of the fixed SQL/psql fixture.
    lines = (["0"] if create else []) + [first, second]
    if create:
        lines += ["1" if case == "failed_cleanup" else "0"]
    if case == "truncated_session":
        lines = lines[:1]

    class MemoryPath:
        def __init__(self, value):
            self.name = str(PurePosixPath(str(value)))

        def __truediv__(self, child):
            return MemoryPath(PurePosixPath(self.name) / child)

        def __str__(self):
            return self.name

        def __eq__(self, other):
            return isinstance(other, MemoryPath) and self.name == other.name

        def resolve(self, strict=True):
            return self

        def stat(self):
            require(self.name == dll, "unexpected file stat in offline fixture")
            return SimpleNamespace(st_size=len(state["data"]))

        def open(self, mode):
            require(self.name == dll and mode == "rb",
                    "unexpected file read in offline fixture")
            return io.BytesIO(state["data"])

    class Process:
        def __init__(self):
            self.stdin = io.StringIO()
            self.stdout = io.StringIO("\n".join(lines) + "\n")
            self.returncode = None

        def poll(self):
            return self.returncode

        def wait(self, timeout):
            self.returncode = int(case == "nonzero_psql_exit")
            return self.returncode

        def kill(self):
            self.returncode = -9

    def popen(*args, **kwargs):
        state["launched"] += 1
        return Process()

    def attest(pid):
        state["calls"] += 1
        n = state["calls"]
        # Emulate an attestation already returned for the pinned file, then
        # vary the currently opened file independently of that observation.
        reported = expected["sha256"]
        if case == "mutable_pin":
            state["data"] = alternate(data)
            expected["sha256"] = digest(state["data"])
            reported = expected["sha256"]
        if (case == "wrong_bytes_after_first_attest" and n == 1
                or case == "wrong_bytes_after_second_attest" and n == 2):
            state["data"] = alternate(data)
        return {
            "sid": "wrong" if case == "wrong_sid" else "S-1-5-19",
            "localServiceNonElevated": case != "elevated",
            "pid": float(pid) if case == "float_attest_pid" else pid,
            "processCreatedUtcTicks": 123 + int(case == "different_creation" and n == 2),
            "modulePath": pg + "/lib/another.dll" if case == "wrong_path" else dll,
            "moduleSha256": "f" * 64 if case == "wrong_attest_hash" else reported,
        }

    with patch.dict(ns, {"Path": MemoryPath}), patch.object(
            ns["subprocess"], "Popen", side_effect=popen):
        result = ns["capture_roaring_loaded_witness"](
            db, start, 1 if case == "numeric_create_mode" else create,
            pg, "/fixture/owner", SimpleNamespace(pid=post_pid, poll=lambda: None),
            lambda db: ["-X", "-q", "-A", "-t", "-w", "-v", "ON_ERROR_STOP=1",
                        "-h", "127.0.0.1", "-d", db],
            {}, attest, lambda: None, expected)
    require(state["launched"] == 1 and state["calls"] == 2, "fixture observation count")
    require(result["status"] == PASS_STATUS and result["sameBackend"] is True
            and type(result["formalBindingCount"]) is int and result["formalBindingCount"] == 0
            and result["upstreamFullSuiteRanByHook"] is False
            and result["normalSessionExit"] is True, "component result")
    return result


NEW_DEFECTS = {
    "wrong_initial_bytes": "EXPECTED_FINAL_PACKAGE_DLL",
    "wrong_bytes_after_first_attest": "EXPECTED_FINAL_PACKAGE_DLL",
    "wrong_bytes_after_second_attest": "EXPECTED_FINAL_PACKAGE_DLL",
    "mutable_pin": "ACTUAL_OWNED_LOADED_DLL",
    "float_rb32": "FIXED_NATIVE_WITNESS_API",
    "float_rb64": "FIXED_NATIVE_WITNESS_API",
    "duplicate_api_pid": "FIXED_NATIVE_WITNESS_JSON",
    "duplicate_api_card": "FIXED_NATIVE_WITNESS_JSON",
    "unexpected_api_field": "FIXED_NATIVE_WITNESS_JSON",
    "nonfinite_api_field": "FIXED_NATIVE_WITNESS_JSON",
    "float_attest_pid": "ACTUAL_OWNED_LOADED_DLL",
    "numeric_create_mode": "OWNED_DIAGNOSTIC_MODE",
}
REGRESSION = {
    "wrong_db": "FIXED_NATIVE_WITNESS_API",
    "wrong_cardinality": "FIXED_NATIVE_WITNESS_API",
    "wrong_api_pid_type": "FIXED_NATIVE_WITNESS_API",
    "wrong_extension": "FIXED_NATIVE_WITNESS_API",
    "different_backend": "SAME_BACKEND_AND_NATIVE_WITNESS",
    "different_creation": "SAME_BACKEND_AND_NATIVE_WITNESS",
    "wrong_sid": "ACTUAL_OWNED_LOADED_DLL",
    "elevated": "ACTUAL_OWNED_LOADED_DLL",
    "wrong_path": "ACTUAL_OWNED_LOADED_DLL",
    "wrong_attest_hash": "ACTUAL_OWNED_LOADED_DLL",
    "failed_cleanup": "WITNESS_EXTENSION_CLEANUP",
    "nonzero_psql_exit": "WITNESS_SESSION_EXIT",
    "truncated_session": "WITNESS_BOUNDED_RESULT",
}


def rejected(ns, data, case, code):
    try:
        simulate(ns, data, case)
    except RuntimeError as exc:
        require(str(exc) == code, f"{case}: unexpected rejection: {exc}")
        return
    raise AssertionError(f"{case}: false component PASS")


def positive(ns, data, create):
    r = simulate(ns, data, create=create)
    expected = {"moduleSha256": digest(data), "moduleBytes": len(data)}
    for key in ("backendModuleBefore", "backendModuleAfter"):
        require(all(r[key][k] == v for k, v in expected.items()), "wrong byte result")
    require(r["backendModuleBefore"] == r["backendModuleAfter"]
            and r["extensionRemovedIfCreated"] is create, "normal component scope")


def retained_data(root, slot):
    # Only the exact explicitly supplied historical provider artifact; no new
    # downloads, extraction or raw readback. All comparisons before use.
    path = root / ("practical2-generation-%d.zip" % slot["retained_provider_artifact"])
    outer = path.read_bytes()
    require(digest(outer) == slot["retained_provider_outer_sha256"], "old outer SHA")
    with zipfile.ZipFile(io.BytesIO(outer)) as arc:
        require(arc.testzip() is None, "old outer CRC")
        members = [s for s in arc.namelist() if s.endswith(".zip")]
        require(len(members) == 1, "old sole package inner")
        inner = arc.read(members[0])
    require(digest(inner) == slot["retained_inner_sha256"], "old inner SHA")
    with zipfile.ZipFile(io.BytesIO(inner)) as arc:
        require(arc.testzip() is None, "old inner CRC")
        member = slot["retained_dll"]
        require(arc.namelist().count(member["path"]) == 1, "old DLL identity")
        data = arc.read(member["path"])
    require(len(data) == member["bytes"] and digest(data) == member["sha256"], "old DLL bytes")
    return data


def run_tests(ns, slots, retained_root=None, old_ns=None):
    data = b"synthetic-roaring-owned-module-fixture"
    good = [positive(ns, data, mode) for mode in (True, False)]
    for case, code in NEW_DEFECTS.items():
        rejected(ns, data, case, code)
        if old_ns is not None:
            simulate(old_ns, data, case)
    for case, code in REGRESSION.items():
        rejected(ns, data, case, code)
        if old_ns is not None:
            rejected(old_ns, data, case, code)
    if old_ns is not None:
        for mode in (True, False):
            positive(old_ns, data, mode)
    actual_old = 0
    if retained_root is not None:
        for slot in slots:
            blob = retained_data(retained_root, slot)
            for mode in (True, False):
                positive(ns, blob, mode)
            actual_old += 1
    return {
        "newRejected": len(NEW_DEFECTS), "previousFalsePassReproduced": len(NEW_DEFECTS) if old_ns else None,
        "regressionRejected": len(REGRESSION), "syntheticNormal": len(good),
        "historicalRetainedPackagesRehashed": actual_old,
        "retainedBytesFixtureNormal": actual_old * 2,
        "newChecksPassed": len(good) + len(NEW_DEFECTS) + len(REGRESSION) + actual_old * 2,
        "oldChecksPassed": len(good) + len(NEW_DEFECTS) + len(REGRESSION) if old_ns else None,
        "actualWindowsRuntime": False, "actualFinalWitnessSlots": 0, "formalBindingCount": 0,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--hook", type=Path, default=HOOK)
    p.add_argument("--lock", type=Path, default=LOCK)
    p.add_argument("--prior-hook", type=Path)
    p.add_argument("--retained-root", type=Path)
    a = p.parse_args()
    slots = json.loads(a.lock.read_bytes())["slots"]
    require([s["slot_key"] for s in slots] == ["roaringbitmap|%d" % i for i in range(15, 20)],
            "exact five-slot roster")
    print(json.dumps(run_tests(loaded(a.hook), slots, a.retained_root,
                               loaded(a.prior_hook) if a.prior_hook else None), sort_keys=True))


if __name__ == "__main__":
    main()
