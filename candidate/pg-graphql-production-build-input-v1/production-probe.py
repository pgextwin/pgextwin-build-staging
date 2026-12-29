#!/usr/bin/env python3
"""Run the existing reviewed pg_graphql production definition in an isolated Build checkout."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "execution-input.json").read_bytes())
CENTRAL = HERE.parent / "pg_graphql-central-win32"
MAJORS = SPEC["scopePgMajors"]
WORKFLOW = ".github/workflows/pg_graphql-win32-probe.yml"
REPOSITORY = "pgextwin/pgextwin-build-staging"
spec = importlib.util.spec_from_file_location("existing_materializer", HERE / "apply-build-input.py")
materializer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(materializer)

def need(value, message):
    if not value:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def readj(path):
    return json.loads(path.read_bytes())

def relpath(root, name):
    path = PurePosixPath(name)
    need(path.parts and not path.is_absolute() and ".." not in path.parts, "invalid fixed relative path")
    return root.joinpath(*path.parts)

def prepare(build, upstream, major):
    need(major in MAJORS, "outside approved PG range")
    need(git(build, "rev-parse", "HEAD").decode().strip() == SPEC["buildBase"], "wrong exact Build base")
    need(not git(build, "status", "--porcelain") and not git(upstream, "status", "--porcelain"), "checkout not clean")
    need(git(upstream, "rev-parse", "HEAD").decode().strip() == SPEC["sourceCommit"], "wrong exact source")
    result = materializer.apply(build, upstream, SPEC["buildBase"], CENTRAL)
    need(result["licenseReferences"] == 14 and result["installMembers"] == 3 and result["packageMapMembersBeforePackageInfo"] == 17, "existing materializer scope differs")
    rows = SPEC["staticReadback"]["targetPostimages"]
    expect = {r["path"]: r for r in rows}
    need(len(expect) == len(rows) == 23, "existing postimage roster differs")
    target = build / SPEC["targetPath"]
    installed = {p.relative_to(build).as_posix() for p in target.rglob("*") if p.is_file()}
    need(installed == set(expect), "isolated materializer file roster differs")
    for p, entry in expect.items():
        body = relpath(build, p).read_bytes()
        need(len(body) == entry["bytes"] and sha(body) == entry["sha256"], "actual materialized postimage differs: " + p)
    subprocess.run(["git", "-C", str(build), "add", "--", *sorted(expect)], check=True)
    actual = set(git(build, "diff", "--cached", "--name-only", "-z").decode().rstrip("\0").split("\0"))
    need(actual == set(expect), "scratch commit scope differs")
    subprocess.run(["git", "-C", str(build), "-c", "user.name=pgextwin-candidate", "-c",
                    "user.email=candidate@example.invalid", "commit", "--no-gpg-sign", "-m",
                    "Temporary pg_graphql production definition probe"], check=True, stdout=subprocess.DEVNULL)
    head = git(build, "rev-parse", "HEAD").decode().strip()
    for p, entry in expect.items():
        need(sha(git(build, "show", "HEAD:" + p)) == entry["sha256"], "scratch Git blob differs: " + p)
    return {"buildBase": SPEC["buildBase"], "overlayCommit": head, "postimages": len(expect), "pgMajor": major,
            "noticeSha256": SPEC["noticeSha256"], "licenseReferences": 14}

def verify_archive(archive, extension, pgroot, major, run_id, overlay, matrix):
    decl = readj(extension / "extension.json")
    need(major in MAJORS and major in decl["postgresql"]["majors"], "PG scope differs")
    need(matrix["major"] == major and matrix["upstreamCommit"] == SPEC["sourceCommit"], "fixed resolved matrix differs")
    rows = [r for r in decl["packaging"]["files"] if "zip" in r["targets"]]
    expected = {r["destination"] for r in rows} | {"PACKAGE-INFO.txt", "PACKAGE-INFO.json"}
    installs = {r["destination"] for r in rows if "install" in r["targets"]}
    licenses = {r["repositoryPath"] for r in decl["license"]["files"]}
    need(len(rows) == 17 and len(expected) == 19 and len(installs) == 3 and len(licenses) == 14, "existing package/K4 roster differs")
    seen = set()
    members = {}
    with zipfile.ZipFile(archive) as z:
        names = [e.filename for e in z.infolist() if not e.is_dir()]
        need(len(names) == len(expected) and set(names) == expected and z.testzip() is None, "actual finalized ZIP roster/CRC differs")
        for row in rows:
            destination = row["destination"]
            body = z.read(destination)
            need(bool(body), "empty member: " + destination)
            if destination in installs:
                need(relpath(pgroot, destination).read_bytes() == body, "installed member differs: " + destination)
            elif row["source"] == "license":
                path = row["path"]
                need(path in licenses and relpath(extension, path).read_bytes() == body, "fixed K4 member differs: " + destination)
                seen.add(path)
            else:
                raise ValueError("unexpected source in reviewed packaging: " + row["source"])
            members[destination] = {"bytes": len(body), "sha256": sha(body)}
        need(seen == licenses, "fixed K4 set differs")
        notice_row = next(r for r in rows if r["path"] == "licenses/THIRD_PARTY_NOTICES.txt")
        need(members[notice_row["destination"]] == {"bytes": SPEC["noticeBytes"], "sha256": SPEC["noticeSha256"]}, "historical aggregate original differs")
        info = json.loads(z.read("PACKAGE-INFO.json"))
        need(info["buildMode"] == "normal" and info["package"] == {"name":"pg_graphql","platform":"windows","architecture":"x64"}, "unsigned finalized metadata differs")
        need(info["upstream"] == {"repository":decl["upstream"]["repository"], "ref":decl["upstream"]["ref"],
             "version":decl["upstream"]["version"], "commit":SPEC["sourceCommit"]}, "source metadata differs")
        need(info["postgresql"]["major"] == major and info["postgresql"]["testedVersion"] == matrix["minor"]
             and info["postgresql"]["installation"]["package"] == matrix["chocolateyPackage"]
             and info["postgresql"]["installation"]["packageVersion"] == matrix["chocolateyVersion"], "host metadata differs")
        need(info["source"] == {"packagingRepository":REPOSITORY,"packagingCommit":overlay}
             and info["buildInfrastructure"] == {"repository":REPOSITORY,"commit":overlay,"workflow":WORKFLOW}
             and info["workflowRun"]["id"] == run_id and info["workflowRun"]["event"] == "workflow_dispatch", "run/overlay metadata differs")
        fields = {"Upstream repository":decl["upstream"]["repository"],"Upstream ref":decl["upstream"]["ref"],
                  "Upstream commit":SPEC["sourceCommit"],"PostgreSQL major":str(major),
                  "PostgreSQL tested":matrix["minor"],"Architecture":"Windows x64"}
        body = z.read("PACKAGE-INFO.txt").decode("utf-8-sig")
        for label, value in fields.items():
            matches = [s.split(":",1)[1].strip() for s in body.splitlines() if s.startswith(label+":")]
            need(matches == [value], "existing packageInfo compatibility field differs: " + label)
        for n in ("PACKAGE-INFO.txt","PACKAGE-INFO.json"):
            body = z.read(n)
            members[n] = {"bytes":len(body),"sha256":sha(body)}
    raw = archive.read_bytes()
    return {"zipCount":19,"installCount":3,"k4LicenseCount":14,"packageInfoFields":6,
            "zipBytes":len(raw),"zipSha256":sha(raw),"zipCrcPassed":True,"members":members,
            "noticeBytes":SPEC["noticeBytes"],"noticeSha256":SPEC["noticeSha256"],"noticeTexts":SPEC["noticeTexts"]}

def verify(build, pgroot, major, run_id, overlay, matrix, log, upload_dir):
    decl = readj(build / SPEC["targetPath"] / "extension.json")
    need(git(build,"rev-parse","HEAD").decode().strip() == overlay, "wrong actual overlay")
    logs = log.read_text(encoding="utf-8-sig", errors="replace")
    need(len(re.findall(r"(?m)^[ \t]*PROBE_OK[ \t]*\r?$", logs)) == 1, "existing terminal SQL smoke marker not observed")
    contract = readj(build / SPEC["targetPath"] / "tests/test-contract.json")
    need(len(contract["functionalScenarios"]) == 3, "existing smoke scenario scope differs")
    filename = f'pg_graphql-{decl["upstream"]["ref"]}-pg{major}-windows-x64.zip'
    path = build / "dist" / filename
    result = verify_archive(path, build / SPEC["targetPath"], pgroot, major, run_id, overlay, matrix)
    upload_dir.mkdir(exist_ok=False)
    with (upload_dir / filename).open("xb") as out:
        out.write(path.read_bytes())
    need(sha((upload_dir / filename).read_bytes()) == result["zipSha256"], "artifact staging bytes differ")
    result.update(status="PASS",phase="complete",candidateOnly=True,pgMajor=major,overlayCommit=overlay,
                  existingSmokeScenarios=3,terminalSmokeMarker="PROBE_OK",zipFile=filename,
                  formalInclusion=False,formalRedistribution=False,signature=False,rawPackageUploaded=False)
    return result

def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("prepare")
    a.add_argument("--build",type=Path,required=True)
    a.add_argument("--upstream",type=Path,required=True)
    a.add_argument("--pg-major",type=int,required=True)
    v = sub.add_parser("verify")
    v.add_argument("--build",type=Path,required=True)
    v.add_argument("--pg-root",type=Path,required=True)
    v.add_argument("--pg-major",type=int,required=True)
    v.add_argument("--run-id",type=int,required=True)
    v.add_argument("--overlay",required=True)
    v.add_argument("--matrix-json",type=Path,required=True)
    v.add_argument("--driver-log",type=Path,required=True)
    v.add_argument("--upload-dir",type=Path,required=True)
    x = p.parse_args()
    if x.command == "prepare":
        result = prepare(x.build.resolve(),x.upstream.resolve(),x.pg_major)
    else:
        result = verify(x.build.resolve(),x.pg_root.resolve(),x.pg_major,x.run_id,x.overlay,
                        readj(x.matrix_json),x.driver_log.resolve(),x.upload_dir.resolve())
    print(json.dumps(result,sort_keys=True))

if __name__ == "__main__":
    main()
