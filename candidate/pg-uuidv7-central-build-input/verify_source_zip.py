#!/usr/bin/env python3
"""Read the existing unsigned central package and verify its corresponding-source member."""
import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import zipfile

SOURCE_MEMBER = "SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip"
INSTALL = ["lib/pg_uuidv7.dll", "share/extension/pg_uuidv7.control",
           "share/extension/pg_uuidv7--1.8.sql"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_source_module(ext):
    spec = importlib.util.spec_from_file_location("pg_uuidv7_source", ext / "build-source-bundle.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def source_expected(ext, upstream):
    source = load_source_module(ext)
    entries = source.upstream_entries(upstream)
    additions = {name: (ext / name).read_bytes() for name in source.ADDITIONS}
    expected = {source.ROOT + name: content for name, (_, content) in entries.items()}
    for name, content in additions.items():
        expected[source.ROOT + "pgextwin/" + name.removeprefix("licenses/")] = content
    if len(entries) != 40 or len(additions) != 9 or len(expected) != 49:
        raise ValueError("Pinned corresponding-source inventory differs")
    generated = io.BytesIO()
    if source.write_bundle(generated, entries, additions) != len(expected):
        raise ValueError("Existing source generator count differs")
    return expected, generated.getvalue()


def verify_source(source_bytes, expected, regenerated):
    with zipfile.ZipFile(io.BytesIO(source_bytes)) as z:
        names = [i.filename for i in z.infolist() if not i.is_dir()]
        if (len(names) != len(expected) or len(names) != len(set(names))
                or set(names) != set(expected) or z.testzip() is not None):
            raise ValueError("Corresponding-source ZIP inventory or CRC differs")
        for name, contents in expected.items():
            if z.read(name) != contents:
                raise ValueError("Corresponding-source member differs: " + name)
    if source_bytes != regenerated:
        raise ValueError("Corresponding-source ZIP differs from exact existing generator output")
    return {"member": SOURCE_MEMBER, "bytes": len(source_bytes), "sha256": sha(source_bytes),
            "crcPassed": True, "upstreamBlobCount": 40, "recipeCount": 9,
            "memberCount": len(expected), "exactBytesMatched": len(expected),
            "regeneratedBytesIdentical": True}


def verify_package(package, ext, upstream, pgroot):
    declaration = json.loads((ext / "extension.json").read_bytes())
    rows = declaration["packaging"]["files"]
    install = [r["destination"] for r in rows if "install" in r["targets"]]
    expected_zip = [r["destination"] for r in rows if "zip" in r["targets"]]
    if (install != INSTALL or len(expected_zip) != 7
            or sum(r["destination"] == SOURCE_MEMBER and r["targets"] == ["zip"] for r in rows) != 1):
        raise ValueError("Existing central package declaration differs")
    expected_zip += ["PACKAGE-INFO.txt", "PACKAGE-INFO.json"]
    expected, regenerated = source_expected(ext, upstream)
    with zipfile.ZipFile(package) as outer:
        names = [entry.filename for entry in outer.infolist() if not entry.is_dir()]
        if (len(names) != len(expected_zip) or len(set(names)) != len(names)
                or set(names) != set(expected_zip) or outer.testzip() is not None):
            raise ValueError("Unsigned central ZIP inventory or CRC differs")
        coverage = verify_source(outer.read(SOURCE_MEMBER), expected, regenerated)
        for path in install:
            if (pgroot / path).read_bytes() != outer.read(path):
                raise ValueError("Existing central installed bytes differ: " + path)
        if (pgroot / SOURCE_MEMBER).exists():
            raise ValueError("Corresponding source must be ZIP-only, not installed")
        for s in ("LICENSE", "NOTICE", "MODIFICATIONS.md"):
            if outer.read(s) != (ext / "licenses" / s).read_bytes():
                raise ValueError("Existing K4 license/notice bytes differ: " + s)
        info = outer.read("PACKAGE-INFO.txt").decode("utf-8-sig")
        if "Corresponding source: " + SOURCE_MEMBER not in info.splitlines():
            raise ValueError("Existing corresponding-source location metadata differs")
    return {"candidateOnly": True, "formalInclusion": False, "signature": False,
            "rawPackageUploaded": False, "centralZipMembers": len(names),
            "centralZipBytes": package.stat().st_size, "centralZipSha256": sha(package.read_bytes()),
            "centralZipCrcPassed": True, "installMembersMatched": len(install),
            "sourceArchiveInstalled": False, "k4LicenseMembersMatched": 3, "source": coverage}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--package", type=Path, required=True)
    p.add_argument("--extension-root", type=Path, required=True)
    p.add_argument("--upstream-tree", type=Path, required=True)
    p.add_argument("--pgroot", type=Path, required=True)
    p.add_argument("--receipt", type=Path, required=True)
    args = p.parse_args()
    r = verify_package(args.package, args.extension_root, args.upstream_tree, args.pgroot)
    args.receipt.write_text(json.dumps(r, indent=2) + "\n", encoding="utf-8")
    print("Existing central MPL source archive: 49/49 exact bytes, ZIP-only placement and both CRCs PASS")


if __name__ == "__main__":
    main()
