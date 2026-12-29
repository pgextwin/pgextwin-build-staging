#!/usr/bin/env python3
"""Candidate-only projection of the 13 genuine committed reference inputs for the real central entry."""
import argparse
import json
from pathlib import Path
import subprocess

import materialize_static_license_inputs as supply

HERE = Path(__file__).resolve().parent


def prepare(upstream, output):
    pins = json.loads((HERE / "static-license-input.json").read_bytes())
    c = json.loads((HERE / "central-input.json").read_bytes())
    supplied, source_rows = supply.derive_rows(
        pins, c, upstream, HERE / "static-license-references")
    repo = HERE.parents[1]
    relative_root = HERE.relative_to(repo).as_posix()
    decl = json.loads((HERE / "extension.template.json").read_bytes())
    rows = []
    for row in source_rows:
        name = row["repositoryPath"].split("/")[-1]
        relative = "static-license-references/" + name
        original = subprocess.check_output(
            ["git", "-C", str(repo), "cat-file", "blob", "HEAD:" + relative_root + "/" + relative])
        if original != supplied[name]:
            raise ValueError("Committed persistent reference differs: " + name)
        new = dict(row)
        new["repositoryPath"] = relative
        rows.append(new)
        decl["packaging"]["files"].append(
            {"source": "license", "path": relative, "destination": "licenses/" + name, "targets": ["zip"]})
    if len(rows) != 13 or any("THIRD_PARTY_NOTICES" in r["repositoryPath"] for r in rows):
        raise ValueError("Persistent reference scope differs")
    # This partial config is only for the candidate resolver/K4/adapter diagnostic.
    # The full formal declaration remains unresolved until the original aggregate is supplied.
    decl["license"]["files"] = rows
    with output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(decl, out, ensure_ascii=False, indent=2)
        out.write("\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--upstream", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    prepare(a.upstream, a.output)
