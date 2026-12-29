#!/usr/bin/env python3
"""Materialize the reviewed vectorscale definition into an isolated Build checkout."""
import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
CENTRAL = HERE.parent / "vectorscale-central-win32"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--build-root", type=Path, required=True)
    args = p.parse_args()
    build = args.build_root.resolve(strict=True)
    inp = json.loads((HERE / "execution-input.json").read_bytes())
    head = subprocess.check_output(["git", "-C", str(build), "rev-parse", "HEAD"], text=True).strip()
    if head != inp["buildBase"]:
        raise SystemExit("Build checkout differs from the inspected base; recheck against the actual target before applying")
    dest = build / inp["targetPath"]
    if dest.exists():
        raise SystemExit("Refusing to replace existing vectorscale definition")
    config = json.loads((HERE / "extension/extension.json").read_bytes())
    refs = config["license"]["files"]
    named = json.loads((HERE / "extension/named-notices.json").read_bytes())
    if len(refs) != inp["totalLicenseReferences"] or len(named["entries"]) != inp["namedNoticeReferences"] or named["errors"]:
        raise SystemExit("Fixed license reference input differs")
    paths = [CENTRAL / "licenses" / f for f in ("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.txt")]
    for n, ref in zip(paths, refs[:3]):
        if not n.is_file():
            raise SystemExit("Missing exact source input " + n.name)
    if sha(paths[2]) != inp["persistentNoticeSha256"] or paths[2].stat().st_size != inp["persistentNoticeBytes"]:
        raise SystemExit("Persistent NOTICE bytes differ")
    for n in named["entries"]:
        source = HERE / "extension/licenses" / n["file"]
        if sha(source) != n["sha256"] or source.stat().st_size != n["bytes"]:
            raise SystemExit("Named source notice bytes differ")
    shutil.copytree(HERE / "extension", dest)
    for source in paths:
        shutil.copyfile(source, dest / "licenses" / source.name)
    for ref in refs[2:]:
        if sha(dest / ref["repositoryPath"]) != ref["sha256"]:
            raise SystemExit("K4 reference differs after application")
    shutil.copyfile(CENTRAL / "notice-supply-evidence.json", dest / "notice-supply-evidence.json")
    print(json.dumps({"candidateOnly": True, "targetPath": inp["targetPath"], "base": head,
                      "licenseReferences": len(refs), "productionDispatchPerformed": False}))


if __name__ == "__main__":
    main()
