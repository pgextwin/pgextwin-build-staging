"""Inspect the isolated normal-driver output; never upload the binary."""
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
    pin = json.loads((definition / "patches/patch-pin.json").read_text(encoding="utf-8"))
    expected = {}
    for row in cfg["packaging"]["files"]:
        if "zip" not in row["targets"]:
            continue
        src = row["source"]
        if "requiredMatches" in row:
            for name in row["requiredMatches"]:
                expected[row["destination"].replace("{fileName}", name)] = upstream / Path(row["path"]).parent / name
        elif src == "upstream":
            expected[row["destination"]] = upstream / row["path"]
        elif src in ("license", "packaging"):
            expected[row["destination"]] = definition / row["path"]
        elif row["path"].endswith(".sql"):
            expected[row["destination"]] = upstream / "sql/semver.sql"
        else:
            expected[row["destination"]] = None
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
        txt = z.read("PACKAGE-INFO.txt").decode("utf-8-sig")
        if (info["package"]["name"], info["upstream"]["commit"], info["postgresql"]["major"]) != ("semver", pin["upstreamCommit"], major):
            raise ValueError("ZIP metadata identity mismatch")
        if pin["sha256"] not in txt or pin["postimageSha256"] not in txt:
            raise ValueError("ZIP patch identity missing")
    return dict(zipName=zip_path.name, zipBytes=zip_path.stat().st_size, zipSha256=sha(zip_path.read_bytes()), entries=entries, patchSha256=pin["sha256"], postimageSha256=pin["postimageSha256"])

def main():
    zip_path = Path(sys.argv[1])
    major = int(os.environ["PG_MAJOR"])
    result = inspect(zip_path, Path("extensions/semver"), Path(os.environ["GITHUB_WORKSPACE"]) / "upstream", major)
    result.update(status="PASS", candidateOnly=True, productAcceptance=False, formalInclusion=False, formalRedistribution=False, rawPackageUploaded=False, signature=False, pgMajor=major, stagingHead=os.environ["GITHUB_SHA"], buildBase=os.environ["BUILD_BASE"], runId=os.environ["GITHUB_RUN_ID"])
    (Path(os.environ["RUNNER_TEMP"]) / "semver-production-candidate.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
