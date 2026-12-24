"""Validate retained packaging and stage only a separately authorized diagnostic input."""
import hashlib, io, json, os, re, shutil, stat, struct, subprocess, sys, time, zipfile
from pathlib import Path
BASE = Path(__file__).resolve().parent
PIN = json.loads((BASE/"pin.json").read_bytes())

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def sha(value):
    return hashlib.sha256(value).hexdigest()

def file_sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verify_bytes(b, spec, what):
    need(len(b)==spec["bytes"] and sha(b)==spec["sha256"], "PIN_"+what)

def tool_fact(path, spec, dll=False):
    p = path.resolve(strict=True)
    need(p == path and p.is_file() and not p.is_symlink(), "NONCANONICAL_BINARY")
    need(p.stat().st_size==spec["bytes"] and file_sha(p)==spec["sha256"], "BINARY_PIN")
    amd64(p.read_bytes(),dll)
    return {"path":str(p),"bytes":spec["bytes"],"sha256":spec["sha256"],"machine":"AMD64"}

def amd64(b,dll=False):
    need(len(b)>64 and b[:2]==b"MZ","DOS_PE")
    start=struct.unpack_from("<I",b,60)[0]
    need(64<=start<=len(b)-26 and b[start:start+4]==b"PE\0\0","PE_SIGNATURE")
    m=struct.unpack_from("<H",b,start+4)[0]
    flag,magic=struct.unpack_from("<HH",b,start+22)
    need(m==0x8664 and magic==0x20b and flag&2 and bool(flag&0x2000)==dll,"PE_AMD64_ARCH")

def closed_zip(b, spec):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        es=z.infolist()
        need(len(es)==len(spec) and len(es)==len({e.filename.casefold() for e in es})
             and {e.filename for e in es}==set(spec),"ZIP_ROSTER")
        for e in es:
            need(not e.is_dir() and e.file_size==spec[e.filename]["bytes"] and not e.flag_bits&1
                 and stat.S_IFMT(e.external_attr>>16) in (0,stat.S_IFREG),"ZIP_MEMBER_SIZE_OR_TYPE")
        out={n:z.read(n) for n in spec}
        for n,data in out.items():
            verify_bytes(data,spec[n],"ZIP_MEMBER")
        return out

def verify_original(b):
    a=PIN["artifact"];dll=PIN["install"][0]
    verify_bytes(b,a,"ARTIFACT_OUTER")
    files=closed_zip(b,PIN["outerMembers"])
    z=PIN["innerName"]; s=PIN["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in (s,z)},"ORIGINAL_SUMS")
    inside=closed_zip(files[z],PIN["innerMembers"])
    amd64(inside[dll],True)
    need(set(PIN["install"])=={n for n in inside if n.startswith("share/extension/") or n==dll},"SENTINEL_INSTALL_ROSTER")
    i=json.loads(inside["PACKAGE-INFO.json"])
    need(i["upstream"]==PIN["upstream"] and i["postgresql"]["testedVersion"]==PIN["pgVersion"] and
         i["postgresql"]["major"]==PIN["pgMajor"] and i["postgresql"]["installation"]["packageVersion"]=="15.20.1" and i["source"]["packagingRepository"]==PIN["repo"] and
         i["source"]["packagingCommit"]==a["head"] and i["workflowRun"]["id"]==a["run"] and
         i["workflowRun"]["attempt"]==a["attempt"] and i["workflowRun"]["ref"]=="refs/heads/"+a["ref"],"PACKAGE_INFO")
    sb=json.loads(files[s])
    def match(row,digest):
        return any(c["algorithm"]=="SHA256" and c["checksumValue"]==digest for c in row.get("checksums",[]))
    need(sb["spdxVersion"]=="SPDX-2.3" and
         sum(x["name"]==z.removesuffix(".zip") and match(x,sha(files[z])) for x in sb["packages"])==1 and
         sum(x["fileName"]==dll and match(x,sha(inside[dll])) for x in sb["files"])==1,"SPDX_SUBJECT")
    rec=PIN["historicalRecipe"]
    for name,v in rec["files"].items():
        raw=(BASE/"original-pg15-source"/name).read_bytes()
        verify_bytes(raw,v,"EXACT_OLD_PG15_RECIPE")
        need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==v["gitBlob"],"EXACT_OLD_PG15_RECIPE_GIT")
    need(rec["files"]["extension.json"]["sha256"]==rec["recipeSha256"],"PG15_VARIANT_ROSTER")
    for old_path,n in (("licenses/LICENSE","LICENSE"),("licenses/SOURCE-COPYRIGHT","LICENSES/SOURCE-COPYRIGHT"),("README.md","PGEXTWIN-README.md")):
        need((BASE/"original-pg15-source"/old_path).read_bytes()==inside[n],"ORIGINAL_NOTICE_AND_README")
    manifest=json.loads((BASE/"original-pg15-source/extension.json").read_bytes())
    need(manifest["upstream"]==PIN["upstream"] and set(PIN["install"])=={x["destination"] for x in manifest["packaging"]["files"] if "install" in x["targets"]},"PG15_EXACT_INSTALL_ROSTER")
    return inside

def identity():
    g=os.environ
    need(g.get("PV_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and
         g.get("PV_REPO_ID")==str(PIN["repoId"]) and g.get("PV_REPO_PRIVATE")=="false" and
         g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and
         g.get("RUNNER_OS")=="Windows" and g.get("RUNNER_ARCH")=="X64" and
         g.get("PV_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PV_ALLOW_EDB")=="true" and g.get("PV_ALLOW_PRIOR")=="true","DENIED_TWO_READS_REQUIRE_APPROVAL")
    s=g.get("PV_PREFLIGHT","").split(":")
    need(len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in (PIN["artifact"]["sha256"],PIN["sdk"]["sha256"]) and
         s[5]==PIN["sdk"]["sha256"] and -60<=int(time.time())-int(s[3])<=900,"DENIED_APPROVAL_AND_FRESHNESS")
    return {"issuedEpoch":int(s[3]),"approvalRecordSha256":s[4]}

def gh_api(route, out=None):
    a=["gh","api","--method","GET","-H","X-GitHub-Api-Version: 2022-11-28",route]
    if out is not None:
        with out.open("xb") as f:subprocess.run(a,check=True,stdout=f,timeout=60)
    else:
        return json.loads(subprocess.check_output(a,timeout=25))

def archive_safe(e):
    n=e.filename.rstrip("/") if e.is_dir() else e.filename
    reserved={"CON","NUL","AUX","PRN"} | {f"{x}{i}" for x in ("COM","LPT") for i in "123456789¹²³"}
    need(n and not any(x in ("",".","..") or x.endswith((".", " ")) or x.split(".")[0].upper() in reserved or
                       any(ord(c)<32 or c in ':\\*?"<>|' for c in x) for x in n.split("/")) and
         stat.S_IFMT(e.external_attr>>16) in (0,stat.S_IFREG,stat.S_IFDIR) and not e.flag_bits&1,"SDK_ARCHIVE_PATH")
    return n

def write_new(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)

def main(base):
    receipt=identity();a=PIN["artifact"];s=PIN["sdk"]
    # The two exact GET origins below are never reached without individual approvals.
    route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
    md=gh_api(route); prov=md["workflow_run"]
    need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False) and
         (prov["id"],prov["repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],a["head"],a["ref"]),
         "PRIOR_ARTIFACT_METADATA")
    prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
    need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["status"],prior["conclusion"])==
         (a["run"],1,a["head"],"completed",a["priorRunConclusion"]),"PRIOR_RUN_IDENTITY")
    jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1/jobs')
    matches=[j for j in jobs["jobs"] if j["id"]==a["priorJob"]]
    need(len(matches)==1 and matches[0]["name"]==a["jobName"] and matches[0]["run_id"]==a["run"] and matches[0]["head_sha"]==a["head"] and matches[0]["status"]=="completed" and matches[0]["conclusion"]==a["targetJobConclusion"] and len(matches[0]["steps"])==a["targetStepCount"] and all(s["status"]=="completed" and s["conclusion"]=="success" for s in matches[0]["steps"]),"PRIOR_TARGET_JOB")
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    dependency={}
    required=set(PIN["sdkLocalDependency"]["required"])
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        seen=set()
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
                rel=n.removeprefix("pgsql/")
                if rel in required or re.fullmatch(r"share/extension/pg_stat_statements--[0-9.]+(?:--[0-9.]+)?\.sql",rel):
                    original=z.read(e)
                    spec={"bytes":len(original),"sha256":sha(original)}
                    if rel.endswith(".dll"):
                        amd64(original,True)
                        dependency[rel]=tool_fact(p,spec,True)
                    else:
                        need(p.stat().st_size==spec["bytes"] and file_sha(p)==spec["sha256"],"SDK_DEPENDENCY_EXTRACT")
                        dependency[rel]={"path":str(p),**spec}
    need(required<=set(dependency) and any(n.endswith(".sql") for n in dependency),"SDK_PGSS_DEPENDENCY_MISSING")
    dest.unlink()
    tools={n:tool_fact(base/"pgsql"/n,v) for n,v in s["tools"].items()}
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"tools":tools,"notice":PIN["innerMembers"]["LICENSE"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"localSdkDependency":dependency,"originalNoticePreserved":True,"priorTargetJobId":a["priorJob"],"historicalRecipeFilesVerified":len(PIN["historicalRecipe"]["files"]),"historicalRecipeSha256":PIN["historicalRecipe"]["recipeSha256"],"sourceCopyrightNotice":PIN["innerMembers"]["LICENSES/SOURCE-COPYRIGHT"]
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        print("ORIGINAL_PGSENTINEL_STATIC_MATCH")
    else:
        main(Path(sys.argv[1]).resolve(strict=True))
