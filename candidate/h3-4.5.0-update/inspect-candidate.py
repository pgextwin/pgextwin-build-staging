"""Inspect the isolated normal-driver h3 ZIP; return only a receipt."""
import hashlib
import json
import os
from pathlib import Path
import sys
import zipfile

def sha(data):
    return hashlib.sha256(data).hexdigest()

def inspect(zip_path, definition, upstream, major):
    cfg = json.loads((definition / "extension.json").read_text(encoding="utf-8"))
    roots = {"buildOutput": definition / "build", "license": definition, "upstream": upstream, "packaging": definition}
    expected = {}
    for row in cfg["packaging"]["files"]:
        if "zip" not in row["targets"]:
            continue
        root = roots[row["source"]]
        if "expectedCount" in row:
            items = sorted(root.glob(row["path"]))
            if len(items) != row["expectedCount"]:
                raise ValueError("Generated SQL roster differs")
            for p in items:
                expected[row["destination"].replace("{fileName}", p.name)] = p
        else:
            expected[row["destination"]] = root / row["path"]
    expected["PACKAGE-INFO.txt"] = expected["PACKAGE-INFO.json"] = None
    with zipfile.ZipFile(zip_path) as z:
        names = [m.filename for m in z.infolist() if not m.is_dir()]
        if len(names) != len(expected) or set(names) != set(expected) or z.testzip() is not None:
            raise ValueError("ZIP roster or CRC mismatch")
        entries = []
        for name, source in sorted(expected.items()):
            data = z.read(name)
            if not data or (source is not None and data != source.read_bytes()):
                raise ValueError("ZIP member bytes differ: " + name)
            entries.append(dict(name=name, bytes=len(data), sha256=sha(data)))
        info = json.loads(z.read("PACKAGE-INFO.json"))
        if (info["package"]["name"], info["upstream"]["commit"], info["postgresql"]["major"]) != ("h3", cfg["upstream"]["commit"], major):
            raise ValueError("ZIP metadata identity mismatch")
    return dict(zipName=zip_path.name, zipBytes=zip_path.stat().st_size, zipSha256=sha(zip_path.read_bytes()), entries=entries)

def main():
    major = int(os.environ["PG_MAJOR"])
    result = inspect(Path(sys.argv[1]), Path("extensions/h3"), Path(os.environ["GITHUB_WORKSPACE"]) / "upstream", major)
    result.update(status="PASS", candidateOnly=True, productAcceptance=False, formalInclusion=False, formalRedistribution=False, rawPackageUploaded=False, signature=False, pgMajor=major, stagingHead=os.environ["GITHUB_SHA"], buildBase=os.environ["BUILD_BASE"], runId=os.environ["GITHUB_RUN_ID"])
    (Path(os.environ["RUNNER_TEMP"]) / "h3-450-update-candidate.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
