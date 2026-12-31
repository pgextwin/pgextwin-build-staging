import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def main():
    exe, result_path = (Path(p).resolve() for p in sys.argv[1:])
    report = {"schema": "pgextwin.cli-exact-release-exe-probe/v1",
              "status": "not_started", "signed": False, "published": False}
    phase = "list"

    def demand(condition):
        if not condition:
            raise ValueError(phase)

    def invoke(*args, expected=0):
        p = subprocess.run([str(exe), *args, "--json"], stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=300, check=False)
        demand(p.returncode == expected)
        payload = json.loads(p.stdout if expected == 0 else p.stderr)
        demand(payload["schemaVersion"] == "pgextwin.cli.result/v1")
        if expected == 0:
            demand(payload["status"] == "ok" and payload["catalog"]["authenticated"] is True)
        else:
            demand(not p.stdout and payload["status"] == "error" and payload["error"]["code"] == "no_match")
        return payload

    def fingerprint(path):
        h = hashlib.sha256()
        with path.open("rb") as f:
            for part in iter(lambda: f.read(1024 * 1024), b""):
                h.update(part)
        return {"bytes": path.stat().st_size, "sha256": h.hexdigest()}

    def identity(row):
        return {k: row[k] for k in ("name", "version", "packagingRevision", "pgMajor", "architecture",
                                     "origin", "assetKind", "releaseTag", "assetName", "bytes", "sha256",
                                     "downloadUrl", "repositoryId", "releaseId", "assetId")}

    try:
        expected = invoke("list", "--pg", "18", "--arch", "x64", "--origin", "central")
        matches = [r for r in expected["items"] if r["name"] == "hypopg"]
        demand(len(matches) == 1)
        row = matches[0]
        demand(row["pgMajor"] == 18 and row["architecture"] == "x64" and row["origin"] == "central")
        report["feed"] = expected["catalog"]
        report["selected"] = identity(row)
        report["exe"] = fingerprint(exe)
        rev = row["packagingRevision"]
        fixed = ("download", row["name"], "--pg", "18", "--arch", "x64", "--origin", "central")
        with tempfile.TemporaryDirectory(prefix="pgextwin-exact-exe-") as tmp:
            parent = Path(tmp)
            dest = parent / "exact"
            phase = "exact_download"
            download = invoke(*fixed, "--version", row["version"], "--revision", str(rev), "--output", str(dest))
            demand(download["catalog"] == expected["catalog"] and download["count"] == 1)
            demand(identity(download["items"][0]) == identity(row))
            relative = download["items"][0]["relativePath"]
            demand(relative == f"pg18/x64/hypopg/{row['assetName']}")
            asset = dest / relative
            demand(fingerprint(asset) == {"bytes": row["bytes"], "sha256": row["sha256"]})
            report["exactDownload"] = "pass"
            phase = "receipt"
            receipt_path = dest / "DOWNLOAD-INFO.json"
            receipt = json.loads(receipt_path.read_bytes())
            demand(receipt["assetCount"] == 1 and identity(receipt["packages"][0]) == identity(row))
            demand(receipt["catalogCommit"] == expected["catalog"]["commit"] and
                   receipt["catalogSha256"] == expected["catalog"]["feedSha256"])
            report["downloadReceipt"] = fingerprint(receipt_path)
            phase = "verify"
            verified = invoke("verify", str(dest))
            demand(verified["catalog"] == expected["catalog"] and verified["count"] == 1)
            demand(identity(verified["items"][0]) == identity(row))
            report["verify"] = "pass"
            snapshot = {p.relative_to(parent).as_posix(): fingerprint(p) for p in parent.rglob("*") if p.is_file()}
            dirs = {p.relative_to(parent).as_posix() for p in parent.rglob("*") if p.is_dir()}
            phase = "revision_mismatch"
            invoke(*fixed, "--version", row["version"], "--revision", str(rev - 1 if rev == 2147483647 else rev + 1),
                   "--output", str(parent / "wrongrevision"), expected=3)
            demand(not (parent / "wrongrevision").exists())
            report["revisionMismatchExit"] = 3
            phase = "version_mismatch"
            wrong_version = "not-listed-exact-probe" if row["version"] != "not-listed-exact-probe" else "another-probe"
            invoke(*fixed, "--version", wrong_version, "--revision", str(rev),
                   "--output", str(dest), expected=3)
            demand(snapshot == {p.relative_to(parent).as_posix(): fingerprint(p) for p in parent.rglob("*") if p.is_file()})
            demand(dirs == {p.relative_to(parent).as_posix() for p in parent.rglob("*") if p.is_dir()})
            report["versionMismatchExit"] = 3
            report["mismatchNoSave"] = True
        report["status"] = "pass"
        print("CLI_EXACT_EXE_PROBE=PASS")
    except (ValueError, KeyError, IndexError, TypeError, OSError, subprocess.SubprocessError):
        report["status"] = "fail"
        report["failedPhase"] = phase
        print(f"CLI_EXACT_EXE_PROBE=FAIL PHASE={phase}", file=sys.stderr)
    finally:
        result_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0 if report["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
