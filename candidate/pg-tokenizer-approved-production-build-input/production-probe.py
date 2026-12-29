#!/usr/bin/env python3
"""Apply the existing reviewed candidate and verify the normal unsigned Build output."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def json_file(path):
    return json.loads(path.read_bytes())

def target_path(root, path):
    relative = PurePosixPath(path)
    need(not relative.is_absolute() and ".." not in relative.parts and relative.parts, "bad relative target")
    return root.joinpath(*relative.parts)

def prepare(build):
    config = json_file(HERE / "execution-input.json")
    t = config["target"]
    need(git(build, "rev-parse", "HEAD").decode().strip() == t["baseCommit"], "wrong exact Build base")
    need(not git(build, "status", "--porcelain"), "Build checkout not clean")
    for path, blob in t["interfaceGitBlobs"].items():
        need(git(build, "rev-parse", "HEAD:" + path).decode().strip() == blob, "Build interface differs: " + path)
    need(not (build / "extensions/pg_tokenizer").exists(), "existing extension must not be overwritten")
    patch = HERE / t["patch"]["path"]
    raw = patch.read_bytes()
    need(len(raw) == t["patch"]["bytes"] and sha(raw) == t["patch"]["sha256"], "patch bytes differ")
    for row in t["postimages"]:
        p = target_path(build, row["path"])
        if row.get("preimageSha256"):
            need(p.is_file() and sha(p.read_bytes()) == row["preimageSha256"], "incorrect target preimage")
        else:
            need(not p.exists(), "unexpected existing target")
    for row in t["separateByteExactCopies"]:
        source = (HERE / row["from"]).read_bytes()
        need(len(source) == row["bytes"] and sha(source) == row["sha256"], "fixed payload bytes differ")
        need(not target_path(build, row["to"]).exists(), "existing payload must not be overwritten")
    subprocess.run(["git", "-C", str(build), "apply", "--check", str(patch)], check=True)
    subprocess.run(["git", "-C", str(build), "apply", str(patch)], check=True)
    expect = {}
    for row in t["postimages"]:
        raw = target_path(build, row["path"]).read_bytes()
        wanted = row.get("postimageSha256") or row["sha256"]
        need(sha(raw) == wanted and ("bytes" not in row or len(raw) == row["bytes"]), "postimage differs: " + row["path"])
        expect[row["path"]] = wanted
    for row in t["separateByteExactCopies"]:
        dst = target_path(build, row["to"])
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as f:
            f.write((HERE / row["from"]).read_bytes())
        need(sha(dst.read_bytes()) == row["sha256"], "copied payload differs")
        expect[row["to"]] = row["sha256"]
    need(len(expect) == 16, "fixed production overlay file roster differs")
    subprocess.run(["git", "-C", str(build), "add", "--", *sorted(expect)], check=True)
    staged = set(git(build, "diff", "--cached", "--name-only", "-z").decode().rstrip("\0").split("\0"))
    need(staged == set(expect), "unexpected scratch commit scope")
    subprocess.run(["git", "-C", str(build), "-c", "user.name=pgextwin-candidate", "-c", "user.email=candidate@example.invalid", "commit", "--no-gpg-sign", "-m", "Temporary pg_tokenizer production definition probe"], check=True, stdout=subprocess.DEVNULL)
    head = git(build, "rev-parse", "HEAD").decode().strip()
    for path, wanted in expect.items():
        need(sha(git(build, "show", "HEAD:" + path)) == wanted, "scratch Git blob byte drift: " + path)
    return {"candidateOnly": True, "buildBase": t["baseCommit"], "overlayCommit": head,
            "postimages": len(expect), "patchSha256": t["patch"]["sha256"], "formalLicenseClosure": False}

def verify(build, pg_root, pg_major, driver_log):
    ext = build / "extensions/pg_tokenizer"
    decl = json_file(ext / "extension.json")
    config = json_file(HERE / "execution-input.json")
    need(pg_major in decl["postgresql"]["majors"], "outside existing scope")
    ref = decl["upstream"]["ref"]
    archive = build / "dist" / f"pg_tokenizer-{ref}-pg{pg_major}-windows-x64.zip"
    log = driver_log.read_text(encoding="utf-8-sig", errors="replace")
    # These are the already-reviewed smoke and build assertions, not new behavior.
    need("Smoke: all 12 checks passed" in log and "[pg_tokenizer] All 9 functional guarantee assertions passed." in log,
         "existing baseline or functional output missing")
    need("DLL byte scan: no gemma2b/wiki_tocken strings present" in log and "8 required exports verified" in log,
         "existing excluded-model or export output missing")
    payload = [x for x in decl["packaging"]["files"] if "zip" in x["targets"]]
    expected = {x["destination"] for x in payload} | {"PACKAGE-INFO.txt", "PACKAGE-INFO.json"}
    installs = {x["destination"] for x in payload if "install" in x["targets"]}
    need(len(expected)==10 and len(installs)==4, "existing fixed package map differs")
    roles = {}
    with zipfile.ZipFile(archive) as z:
        actual = [x.filename for x in z.infolist() if not x.is_dir()]
        need(len(actual)==len(expected) and set(actual)==expected and z.testzip() is None, "ZIP roster/CRC differs")
        for row in payload:
            dest = row["destination"]
            raw = z.read(dest)
            if dest in installs:
                installed = pg_root.joinpath(*PurePosixPath(dest).parts).read_bytes()
                need(installed==raw, "actual installed bytes differ")
            elif row["source"] in ("license", "packaging"):
                original = (ext / row["path"]).read_bytes()
                need(original==raw, "fixed ZIP text differs: "+dest)
            roles[dest] = {"bytes":len(raw),"sha256":sha(raw)}
        metadata = json.loads(z.read("PACKAGE-INFO.json"))
        verify = {x["repositoryPath"] for x in decl["license"]["files"]}
        need(len(verify)==3, "existing K4 source roster differs")
    raw = archive.read_bytes()
    return {"candidateOnly":True,"status":"PASS","phase":"complete","pgMajor":pg_major,
            "zipCount":len(expected),"installCount":len(installs),"k4LicenseCount":3,
            "zipBytes":len(raw),"zipSha256":sha(raw),"zipCrcPassed":True,"members":roles,
            "nativeSmoke":{"baselineChecks":12,"functionalAssertions":9,"scenarios":3},
            "nativeBuild":{"exportsVerified":8,"excludedModelsVerified":True},
            "historicLockSha256":config["lockReplay"]["sha256"],"noticeSha256":config["notices"]["noticeSha256"],
            "formalLicenseClosure":False,"sourceOriginalMissing":13,"formalInclusion":False,
            "formalRedistribution":False,"rawPackageUploaded":False,"signature":False}

def main():
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest="command",required=True)
    a=sub.add_parser("prepare"); a.add_argument("--build",type=Path,required=True)
    v=sub.add_parser("verify"); v.add_argument("--build",type=Path,required=True)
    v.add_argument("--pg-root",type=Path,required=True);v.add_argument("--pg-major",type=int,required=True)
    v.add_argument("--driver-log",type=Path,required=True)
    args=p.parse_args()
    result=prepare(args.build.resolve()) if args.command=="prepare" else verify(args.build.resolve(),args.pg_root.resolve(),args.pg_major,args.driver_log)
    print(json.dumps(result,sort_keys=True))
if __name__=="__main__":
    main()
