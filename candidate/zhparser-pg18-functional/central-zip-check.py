#!/usr/bin/env python3
"""Generate and verify the candidate ZIP with the existing central writer."""
import hashlib
import importlib
import json
import sys
import zipfile
from pathlib import Path


def main():
    scripts, stage, licenses, out, result, upstream_commit, packaging_commit = sys.argv[1:]
    sys.path.insert(0, str(Path(scripts).resolve()))
    central = importlib.import_module("central-package")
    stage = Path(stage)
    entries = {p.relative_to(stage).as_posix(): p.read_bytes()
               for p in stage.rglob("*") if p.is_file()}
    if "PACKAGE-INFO.txt" not in entries or "PACKAGE-INFO.json" in entries:
        raise ValueError("Expected the actual central stage with candidate-only text metadata.")
    output = central.write_deterministic_zip(entries, Path(out))
    with zipfile.ZipFile(out) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or z.testzip() is not None:
            raise ValueError("Candidate central ZIP member/CRC mismatch.")
    actual = central.read_zip_entries(out)
    if actual != entries:
        raise ValueError("Candidate central ZIP differs from the actual stage.")
    verified = json.loads(Path(licenses).read_text(encoding="utf-8-sig"))
    if verified["upstreamCommit"] != upstream_commit or verified["packagingCommit"] != packaging_commit:
        raise ValueError("Central stage K4 commit binding mismatch.")
    for license_file in verified["licenses"]:
        member = actual[license_file["zipPath"]]
        if len(member) != license_file["size"] or hashlib.sha256(member).hexdigest() != license_file["sha256"]:
            raise ValueError("Central ZIP K4 member mismatch: " + license_file["zipPath"])
    output.update({
        "entries": len(actual),
        "k4PackagedLicenses": len(verified["licenses"]),
        "memberSha256": {name: hashlib.sha256(data).hexdigest()
                         for name, data in sorted(actual.items())},
        "metadata": "candidate-package-info-text-only",
    })
    Path(result).write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
