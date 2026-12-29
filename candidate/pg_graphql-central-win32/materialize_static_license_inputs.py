#!/usr/bin/env python3
"""Supply exact static K4 candidate inputs; never promote or publish a package."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib

HERE = Path(__file__).resolve().parent

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()

def read_regular(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or nonregular reference: {path.name}")
    return path.read_bytes()

def checked_bytes(path, want):
    raw = read_regular(path)
    if digest(raw) != want["sha256"] or ("bytes" in want and len(raw) != want["bytes"]):
        raise ValueError(f"Fixed reference bytes mismatch: {path.name}")
    return raw

def derive_rows(pins, config, upstream, references):
    if not pins["candidateOnly"] or pins["formalPackageReady"]:
        raise ValueError("Candidate-only static supply required")
    if pins["sourceCommit"] != config["sourceCommit"] or pins["lockSha256"] != config["lockSha256"]:
        raise ValueError("Existing central input mismatch")
    if pins["aggregate"]["sha256"] != config["noticeSha256"] or pins["aggregate"]["originalAboutJsonSha256"] != config["aboutJsonSha256"]:
        raise ValueError("Existing aggregate pins mismatch")
    if git(upstream, "rev-parse", "HEAD") != pins["sourceCommit"]:
        raise ValueError("Wrong fixed upstream checkout")
    lock = upstream / "Cargo.lock"
    raw_lock = read_regular(lock)
    if digest(raw_lock) != pins["lockSha256"]:
        raise ValueError("Cargo.lock SHA-256 mismatch")
    lock_rows = tomllib.loads(raw_lock.decode())["package"]
    if len(lock_rows) != config["lockPackages"]:
        raise ValueError("Cargo.lock count mismatch")
    archives = {(x["name"], x["version"]): x["checksum"] for x in lock_rows if "checksum" in x}
    known = {x["name"]: x for x in config["inventory"]["namedNoticePins"]}
    records = pins["references"]
    roster = [r["name"] for r in records]
    if len(roster) != 13 or len(set(roster)) != len(roster) or roster.count("UPSTREAM-LICENSE") != 1:
        raise ValueError("Actual measured static reference roster mismatch")
    if set(p.name for p in references.iterdir()) != set(roster):
        raise ValueError("Static reference directory has unexpected/missing members")
    supplied = {}
    rows = []
    for r in records:
        n = r["name"]
        if Path(n).name != n or "\\" in n or n in (".", ".."):
            raise ValueError("Invalid flat reference name")
        path = "licenses/" + n
        body = checked_bytes(references / n, r)
        if r["kind"] == "upstream":
            if n != "UPSTREAM-LICENSE" or r["upstreamPath"] != "LICENSE" or r["gitBlob"] != config["licenseGitBlob"]:
                raise ValueError("Upstream license identity mismatch")
            if body != checked_bytes(upstream / "LICENSE", r) or git(upstream, "hash-object", "--", "LICENSE") != r["gitBlob"]:
                raise ValueError("Upstream LICENSE mismatch")
            rows.append({"repositoryPath": path, "upstreamPath": "LICENSE"})
        elif r["kind"] == "registry":
            old = known.get(n)
            if not old or any(r[k] != old[k] for k in ("source", "path", "bytes", "sha256")):
                raise ValueError(f"Named reference differs from existing fixed inventory: {n}")
            crate, version = r["crateName"], r["crateVersion"]
            if r["source"] != f"registry:{crate}@{version}" or archives.get((crate, version)) != r["archiveSha256"]:
                raise ValueError(f"Fixed crate archive checksum mismatch: {n}")
            if r["archiveUrl"] != f"https://static.crates.io/crates/{crate}/{crate}-{version}.crate" or r["archiveMember"] != f"{crate}-{version}/COPYRIGHT":
                raise ValueError(f"Crate source reference mismatch: {n}")
            rows.append({"repositoryPath": path, "origin": "build", "generatedSource": "buildOutput", "generatedPath": path, "sha256": r["sha256"]})
        else:
            raise ValueError("Unknown reference kind")
        supplied[n] = body
    return supplied, rows

def materialize(upstream, output, aggregate_file=None, refs=HERE / "static-license-references"):
    pins = json.loads((HERE / "static-license-input.json").read_bytes())
    config = json.loads((HERE / "central-input.json").read_bytes())
    supplied, rows = derive_rows(pins, config, upstream, refs)
    expected = pins["aggregate"]
    full = aggregate_file is not None
    if full:
        payload = checked_bytes(aggregate_file, expected)
        path = "licenses/" + expected["name"]
        # Place the aggregate before the named notice files, matching the existing template.
        rows.insert(1, {"repositoryPath": path, "origin": "build", "generatedSource": "buildOutput", "generatedPath": path, "sha256": expected["sha256"]})
        supplied[expected["name"]] = payload
    # Rejected inputs must not create or overwrite any output.
    output.mkdir(parents=False, exist_ok=False)
    (output / "licenses").mkdir()
    for name, raw in supplied.items():
        (output / "licenses" / name).write_bytes(raw)
    def write_json(name, obj):
        (output / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if full:
        write_json("license-files.json", rows)
        decl = json.loads((HERE / "extension.template.json").read_bytes())
        decl["license"]["files"] = rows
        decl["packaging"]["files"] += [
            {"source": "license", "path": r["repositoryPath"], "destination": r["repositoryPath"], "targets": ["zip"]} for r in rows
        ]
        # Explicitly a template, not a formal extension.json or a production release input.
        write_json("extension.template.with-static-licenses.json", decl)
    else:
        write_json("partial-license-files.json", rows)
    status = {
        "candidateOnly": True,
        "referenceBytesAvailable": len(supplied),
        "referenceBytesRequiredByMeasuredCandidate": 14,
        "missing": [] if full else [expected["name"]],
        "completeStaticLicenseInputs": full,
        "formalPackageReady": False,
        "formalLicenseSelection": False,
    }
    write_json("static-input-status.json", status)
    return status

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new isolated candidate directory")
    parser.add_argument("--aggregate-file", type=Path, help="optional exact original Windows-generated reference, never substitute")
    args = parser.parse_args()
    print(json.dumps(materialize(args.upstream_dir, args.output, args.aggregate_file), sort_keys=True))

if __name__ == "__main__":
    main()
