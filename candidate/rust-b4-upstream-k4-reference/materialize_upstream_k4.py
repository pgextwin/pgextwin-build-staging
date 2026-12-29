#!/usr/bin/env python3
"""Materialize only the upstream-origin K4 references already declared by two candidate templates."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CONFIG = json.loads((HERE / "fixed-input.json").read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def regular(path):
    if not path.is_file() or path.is_symlink():
        raise ValueError(f"not an ordinary file: {path}")
    return path.read_bytes()


def verify_sources(target, template, upstream, reference_root=HERE):
    expected = CONFIG["targets"][target]
    template_bytes = regular(template)
    if blob(template_bytes) != expected["candidateTemplateBlob"]:
        raise ValueError("existing candidate template blob differs")
    decl = json.loads(template_bytes)
    if (decl["name"] != target or decl["upstream"]["commit"] != expected["upstreamCommit"]
            or decl["license"]["verifyAgainstUpstream"] is not True):
        raise ValueError("existing candidate identity differs")
    if git(upstream, "rev-parse", "HEAD").decode().strip() != expected["upstreamCommit"]:
        raise ValueError("upstream HEAD differs from fixed candidate")
    if expected["distributedClosureApproved"] or expected["historicalNotice"]["bodySupplied"]:
        raise ValueError("unexpected approval or notice state")
    # The existing declarations and license placement paths remain the source of scope.
    rows = {r["repositoryPath"]: r for r in decl["license"]["files"]}
    known = {r["repositoryPath"] for r in expected["refs"]}
    placeholder = expected["historicalNotice"]["formalTemplatePlaceholder"]
    if set(rows) != known | {placeholder} or rows[placeholder]["upstreamPath"] is not None:
        raise ValueError("existing K4 scope or unresolved aggregate placeholder differs")
    out = {}
    for pin in expected["refs"]:
        path = pin["repositoryPath"]
        declared = rows[path]
        if declared["upstreamPath"] != pin["upstreamPath"]:
            raise ValueError("existing upstream license source differs")
        if declared.get("upstreamBlob") not in (None, pin["gitBlob"]):
            raise ValueError("existing upstream blob pin differs")
        original = git(upstream, "cat-file", "blob", "HEAD:" + pin["upstreamPath"])
        supplied = regular(reference_root / pin["sourceFile"])
        if (original != supplied or blob(supplied) != pin["gitBlob"]
                or sha(supplied) != pin["sha256"]):
            raise ValueError(f"upstream reference bytes differ: {path}")
        matches = [r for r in decl["packaging"]["files"]
                   if r["source"] == "license" and r["path"] == path and r["targets"] == ["zip"]]
        if len(matches) != 1:
            raise ValueError("existing verified-license package placement differs")
        out[path] = supplied
    # Do not invent generated aggregate bytes, OR license selections or distributed closure.
    pins = [{"repositoryPath": r["repositoryPath"], "upstreamPath": r["upstreamPath"]}
            for r in expected["refs"]]
    return pins, out


def materialize(target, template, upstream, verifier, output, reference_root=HERE):
    if output.exists() or output.is_symlink():
        raise ValueError("output directory must be new")
    if blob(regular(verifier)) != CONFIG["existingK4"]["gitBlob"]:
        raise ValueError("existing Build K4 verifier differs")
    entries, references = verify_sources(target, template, upstream, reference_root)
    with tempfile.TemporaryDirectory(prefix="pgextwin-k4-upstream-") as tmp:
        root = Path(tmp)
        packaging = root / "packaging"
        packaging.mkdir()
        git(packaging, "init", "-q")
        git(packaging, "config", "core.autocrlf", "false")
        (packaging / ".gitattributes").write_text("* -text\n", encoding="utf-8")
        for path, data in references.items():
            f = packaging / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
        git(packaging, "add", "--", ".gitattributes", "licenses")
        git(packaging, "-c", "user.name=pgextwin fixture", "-c",
            "user.email=candidate@example.invalid", "-c", "commit.gpgsign=false",
            "commit", "-qm", "Temporary exact public upstream references")
        pin_file = root / "pins.json"
        pin_file.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")
        stage, result = root / "verified", root / "verified.json"
        subprocess.run([sys.executable, "-B", str(verifier.resolve()), "--license-files",
                        str(pin_file), "--upstream-dir", str(upstream.resolve()),
                        "--packaging-dir", str(packaging), "--stage-dir", str(stage),
                        "--verified-list", str(result)], check=True)
        observed = json.loads(result.read_bytes())
        if (observed["upstreamCommit"] != CONFIG["targets"][target]["upstreamCommit"]
                or len(observed["licenses"]) != len(entries)):
            raise ValueError("existing K4 verification returned different identity or count")
        for row in observed["licenses"]:
            p = row["repositoryPath"]
            if p not in references or row["sha256"] != sha(references[p]) or regular(stage/p) != references[p]:
                raise ValueError("K4 staged bytes differ")
        output.mkdir()
        for path, data in references.items():
            f = output / path
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
        (output / "license-pins.partial.json").write_bytes(pin_file.read_bytes())
        # Explicitly partial: this is not extension.json and cannot replace the resolver's formal config.
        return {"target": target, "upstreamReferencesVerified": len(entries),
                "formalTemplateEmitted": False, "aggregateNoticeSupplied": False,
                "distributedClosureApproved": False, "formalPackageReady": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", choices=CONFIG["targets"], required=True)
    p.add_argument("--candidate-template", required=True, type=Path)
    p.add_argument("--upstream", required=True, type=Path)
    p.add_argument("--existing-k4-verifier", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    print(json.dumps(materialize(a.target, a.candidate_template, a.upstream,
                                 a.existing_k4_verifier, a.output)))


if __name__ == "__main__":
    main()
