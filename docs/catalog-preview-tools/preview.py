"""Write corrected Markdown or a filtered preview TSV to stdout."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys


def layout(raw):
    # Restrict the line-based edit to the reviewed English snapshot.
    if hashlib.sha256(raw).hexdigest() != "e3eaa8d8c340de0ffd5a637cc05600f2ea832929c1a977bf46a2b5f6a0634998":
        raise ValueError("Unexpected README revision")
    lines = raw.splitlines(keepends=True)
    heading = lines.pop(4)
    lines.insert(111, heading)
    return b"".join(lines)


def search(mapping, index, parity):
    groups = json.loads(mapping.read_bytes())["central63ByParity"]
    indexed = set(json.loads(index.read_bytes())["extensions"])
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(["extension", "parity", "in_index"])
    for code, names in groups.items():
        if parity is None or code == parity:
            for name in sorted(names):
                writer.writerow([name, code, "yes" if name in indexed else "no"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True, dest="command")
    commands.add_parser("layout").add_argument("readme", type=Path)
    lookup = commands.add_parser("search")
    lookup.add_argument("mapping", type=Path)
    lookup.add_argument("index", type=Path)
    lookup.add_argument("--parity", choices=list("CNDRP"))
    args = parser.parse_args()
    if args.command == "layout":
        sys.stdout.buffer.write(layout(args.readme.read_bytes()))
    else:
        search(args.mapping, args.index, args.parity)
