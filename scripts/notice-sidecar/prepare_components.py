#!/usr/bin/env python3
"""Prepare private, derived NOTICE component ZIPs before #829 generate. Offline only."""

import argparse
import csv
import hashlib
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

# Exact public ledgers. Only the reviewed #815 member pairs may be replaced.
DIFF_815 = "953b049b6fc24e45a97687ada0f9cda2fcf06e02a52fdf29000b358d7ec942cd"
NATIVE_873 = "9d6eb41ef32a219e586a5199a9a6f48a222a040086767ec1d2b17d7b7db119e2"
REFERENCE_664 = "acfdce6cc28123143956310d32495b66578a08202168941410dcd2e1657ea5e5"
README = "PGEXTWIN-README.md"
CURRENT = "PGEXTWIN-README.current.md"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected):
    data = path.read_bytes()
    if digest(data) != expected:
        raise ValueError(f"Wrong input SHA-256 for {path.name}")
    return data


def prepare(native, retained, differences):
    if not differences:
        return native, "unchanged", []

    replacements = {}
    crlf = []
    current = None
    with zipfile.ZipFile(io.BytesIO(native)) as src, zipfile.ZipFile(io.BytesIO(retained)) as old:
        for row in differences:
            name = row["member"]
            before, after = src.read(name), old.read(name)
            if digest(before) != row["observedSha256"] or digest(after) != row["retainedSha256"]:
                raise ValueError(f"Member differs from #815: {name}")

            # Test equality in memory only. Always emit the exact retained bytes.
            if before != after and after.replace(b"\r\n", b"\n") == before:
                crlf.append(name)
            elif name == README and before != after:
                # Keep the current version and license guidance intact alongside the reference.
                current = before
            else:
                raise ValueError(f"Unreviewed difference: {name}")
            replacements[name] = after

        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as out:
            for info in src.infolist():
                name = info.filename
                data = replacements[name] if name in replacements else src.read(info)
                out.writestr(info, data)
            if current is not None:
                if CURRENT in src.namelist():
                    raise ValueError(f"Already present: {CURRENT}")
                out.writestr(zipfile.ZipInfo(CURRENT), current, zipfile.ZIP_DEFLATED)

    category = "crlf_only"
    if current is not None:
        category = "both" if crlf else "readme_only"
    return buf.getvalue(), category, sorted(crlf)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("differences", "ledger", "reference", "native", "retained", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()

    changes = defaultdict(list)
    for row in csv.DictReader(pinned(args.differences, DIFF_815).decode().splitlines()):
        changes[row["slot"]].append(row)
    ledger = csv.DictReader(pinned(args.ledger, NATIVE_873).decode().splitlines())
    native_sha = {r["slot"]: r["zipSha256"] for r in ledger}
    refs = json.loads(pinned(args.reference, REFERENCE_664))

    # Refuse existing directories, including the originals and previous sidecars.
    args.out.mkdir(mode=0o700)
    with (args.out / "components.csv").open("w", newline="", encoding="utf-8") as report:
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(["slot", "category", "crlfMembers", "readmeContentChange",
                         "nativeSha256", "componentZipSha256"])
        for ref in refs:
            slot = ref["slot"]
            name = ref["zip"]["fileName"]
            native = pinned(args.native / name, native_sha[slot])
            retained = pinned(args.retained / name, ref["zip"]["outer"]["sha256"])
            data, category, crlf = prepare(native, retained, changes[slot])
            (args.out / name).write_bytes(data)
            writer.writerow([slot, category, " ".join(crlf), int(category in ("both", "readme_only")),
                             native_sha[slot], digest(data)])


if __name__ == "__main__":
    main()
