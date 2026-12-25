"""Validate retained packaging and stage only a separately authorized diagnostic input."""
import hashlib, io, json, os, re, shutil, stat, struct, subprocess, sys, time, zipfile
from pathlib import Path
BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
from sdk_abi import inspect_sdk_zip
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
    a=PIN["artifact"];p=PIN["buildReceiptFacts"]
    verify_bytes(b,a,"ARTIFACT_OUTER")
    files=closed_zip(b,PIN["outerMembers"]);z=PIN["innerName"];s=PIN["spdxName"]
    need(set(files["SHA256SUMS.txt"].decode("ascii").splitlines())=={sha(files[n])+"  "+n for n in (s,z)},"NEW_PACKAGE_SUMS")
    r=json.loads(files["readback.json"])
    need((r["scope"],r["head"],r["ref"],r["runId"],r["runAttempt"],r["status"],r["phase"])==
        ("verify-rum-pg19-0-final-ten-rebuild-v2",a["head"],a["ref"],a["run"],1,"PASS_TARGET_REBUILD_STATIC_ONLY","COMPLETE_STATIC_ONLY"),"NEW_BUILD_RECEIPT")
    need(r["preflight"]==p["preflight"] and r["source"]["hunks"]==56 and r["source"]["baseHunks"]==21 and r["source"]["pg19Hunks"]==35
         and r["source"]["basePostimages"]==PIN["candidateProfile"]["selectedDesign"]["postimages"]
         and r["source"]["pg19CompatSha256"]==PIN["candidateProfile"]["selectedDesign"]["pg19Compat"]["patchSha256"]
         and r["source"]["postimages"]==p["postimages"]==PIN["candidateProfile"]["selectedDesign"]["pg19Compat"]["stackPostimages"] and
         r["source"]["filesVerified"]==143 and r["source"]["expectedUnchanged"]==53 and r["sourceProposalCompiled"] and r["compile"]["passed"]==15 and r["link"]["exit"]==0 and
         r["toolchainRehashCount"]==3 and r["toolchainMatchesKnownX64Anchor"] and r["sdk"]["requiredMembers"]==p["sdkFacts"]["requiredMembers"]
         and r["sdk"]["headerRosterSha256"]==p["sdkFacts"]["headerRosterSha256"] and r["sdk"]["headerRosterCount"]==p["sdkFacts"]["headerRosterCount"]
         and len(r["sdk"]["headerFacts"])==p["sdkFacts"]["headerRosterCount"]
         and sha(json.dumps(r["sdk"]["headerFacts"],sort_keys=True,separators=(",",":")).encode())==p["sdkFacts"]["headerRosterSha256"] and r["sdk"]["pgVersionNumFromHeader"]==190000
         and r["compile"]["flags"].count("/std:c17")==1 and r["package"]["actualPg19CompileLinkAbiOnly"] is True and r["package"]["sdkPostbuildMembersVerified"]==42
         and r["package"]["sdkPostbuildHeadersVerified"]==p["sdkFacts"]["headerRosterCount"] and
         r["cleanupSafe"] and r["formalBindingCount"]==0 and not any(r[k] for k in ("actualRuntimeRan","actualSuiteRan","patchedCanaryRan","productAcceptance")),"NEW_BUILD_STATIC_GATES")
    need(r["package"]["innerMembers"]==PIN["innerMembers"] and r["package"]["exports"]==p["exports"] and r["package"]["imports"]==p["imports"] and r["package"]["nativeDll"]==p["nativeDll"] and r["package"]["postgresMissingSymbols"]==[],"NEW_BUILD_PE_RECEIPT")
    inside=closed_zip(files[z],PIN["innerMembers"]);dlls=[n for n in inside if n.lower().endswith((".dll",".exe"))]
    need(dlls==["lib/rum.dll"],"EXPECTED_SINGLE_AMD64_DLL");amd64(inside["lib/rum.dll"],dll=True)
    need(json.loads(inside["PACKAGE-INFO.json"])==p["meta"],"NEW_PACKAGE_INFO")
    sb=json.loads(files[s]);need(sb["spdxVersion"]=="SPDX-2.3" and len(sb["packages"])==1 and
        sb["packages"][0]["name"]==z and sb["packages"][0]["licenseDeclared"]=="PostgreSQL" and sb["packages"][0]["licenseConcluded"]=="NOASSERTION" and
        sb["packages"][0]["checksums"]==[{"algorithm":"SHA256","checksumValue":sha(files[z])}],"NEW_SPDX_SUBJECT")
    need(len(sb["files"])==11 and {row["fileName"][2:] for row in sb["files"]}==set(inside),"NEW_SPDX_ROSTER")
    for row in sb["files"]:
        b=inside[row["fileName"][2:]]
        need({x["algorithm"]:x["checksumValue"] for x in row["checksums"]}=={"SHA1":hashlib.sha1(b).hexdigest(),"SHA256":sha(b)},"NEW_SPDX_FILE")
    verify_bytes(inside["LICENSE"],PIN["notice"],"NOTICE_BODY")
    ctl=inside[PIN["install"][0]]
    need(re.search(rb"(?m)^default_version\s*=\s*'1\.3'\s*$",ctl) is not None and
         re.search(rb"(?m)^module_pathname\s*=\s*'\$libdir/rum'\s*$",ctl) is not None,"CONTROL_VERSION")
    return inside

def verify_runtime_scope():
    need(PIN["supplyBindingStatus"]=="INDEPENDENTLY_VERIFIED_ACTUAL_BUILD_SUPPLY","HOLD_PENDING_MUSE_ACTUAL_PR567_REHASH")
    # The owner authorizes observation on the exact freshly rebuilt diagnostic DLL.
    # Neither a runtime pass nor the prior static ABI proof is a verified vendor core/build-map.
    c=PIN["vendorCoreBinding"]
    need(c["status"]=="RUNTIME_OBSERVATION_ONLY" and c["receiptSha256"] is None and c["metadataPinPath"] is None
         and c["vendorBuildMapVerified"] is False and c["plannerExecutorHeapSortContractsVerified"] is False
         and c["formalContractStatus"]=="UNVERIFIED_HOLD" and c["runtimeCanaryIsVendorSourceProof"] is False
         and c["requiredSdkSha256"]==PIN["sdk"]["sha256"] and c["requiredVersion"]=="19.0-4"
         and c["requiredTargetPatchSha256"]==PIN["candidateProfile"]["selectedDesign"]["patchSha256"]
         and c["requiredPg19CompatPatchSha256"]==PIN["candidateProfile"]["selectedDesign"]["pg19Compat"]["patchSha256"]
         and c["requiredNativeDllSha256"]==PIN["innerMembers"]["lib/rum.dll"]["sha256"],
         "DIAGNOSTIC_ONLY_SCOPE")
    a=PIN["priorApprovalFileRehash"]
    need(a["status"]=="MATCH" and a["fileName"]=="approval-pr567.json" and a["bytes"]==1193
         and a["recordedEpoch"]==PIN["artifact"]["readbackApprovalEpoch"]
         and a["sha256"]==PIN["artifact"]["readbackApprovalSha256"]==os.environ.get("PV_PRIOR_APPROVAL"),
         "DENIED_PRIOR_GENUINE_REHASH")
    return a

def verify_canary_contract(path):
    c=PIN["canaryContract"]
    for fn,k in (("pairs.json","reviewedPairsManifestSha256"),("rank_contract.py","rankContractSha256"),("ordered_pairs.py","orderedPairsAdapterSha256"),("canary.py","runtimeRunnerSha256")):
        need(sha((path/fn).read_bytes())==c[k],"FIXED_CANARY_CONTRACT")

def verify_fixtures(src):
    kit=PIN["suite"]["sourceMembers"]
    need({str(p.relative_to(src).as_posix()) for p in src.rglob("*") if p.is_file()}==set(kit),"FIXTURE_ROSTER")
    for n,spec in kit.items():
        p=src/n
        need(p.is_file() and not p.is_symlink(),"FIXTURE_TYPE")
        b=p.read_bytes();verify_bytes(b,spec,"FIXTURE")
        need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==spec["gitBlob"],"FIXTURE_BLOB")
    need(sha((src/"LICENSE").read_bytes())==PIN["notice"]["sha256"],"FIXTURE_LICENSE")
    mk=(src/"Makefile").read_bytes()
    need(b"EXTENSION = rum" in mk and
         b"REGRESS = security rum rum_validate rum_hash ruminv timestamp" in mk and
         b"numeric rum_weight expr array" in mk,
         "FIXED_REGRESS_DECLARATION")
    sql_stems={p.stem for p in (src/"sql").glob("*.sql")}
    need(sql_stems==set(PIN["suite"]["order"]) and len(PIN["suite"]["order"])==35,"FIXED_TEST_FILES")
    for n in PIN["suite"]["order"]:
        need((src/"expected"/(n+".out")).is_file(),"FIXED_EXPECTED_FILES")
    return list(PIN["suite"]["order"])

def identity():
    g=os.environ
    need(PIN["supplyBindingStatus"]=="INDEPENDENTLY_VERIFIED_ACTUAL_BUILD_SUPPLY","HOLD_PENDING_MUSE_ACTUAL_PR567_REHASH")
    need(g.get("PV_SCOPE")==PIN["scope"] and g.get("GITHUB_REPOSITORY")==PIN["repo"] and
         g.get("PV_REPO_ID")==str(PIN["repoId"]) and g.get("PV_REPO_PRIVATE")=="false" and
         g.get("GITHUB_REF")=="refs/heads/"+PIN["ref"] and g.get("GITHUB_EVENT_NAME")=="workflow_dispatch" and
         g.get("GITHUB_RUN_ATTEMPT")=="1" and g.get("RUNNER_ENVIRONMENT")=="github-hosted" and
         g.get("RUNNER_OS")=="Windows" and g.get("RUNNER_ARCH")=="X64" and
         g.get("PV_EXPECTED_COMMIT")==g.get("GITHUB_SHA") and re.fullmatch(r"[0-9a-f]{40}",g.get("GITHUB_SHA","")),
         "DENIED_RUN_IDENTITY")
    need(g.get("PV_ALLOW_EDB")=="true" and g.get("PV_ALLOW_PRIOR")=="true" and g.get("PV_PRIOR_APPROVAL")==PIN["artifact"]["readbackApprovalSha256"],"DENIED_TWO_READS_AND_PRIOR_GENUINE_REHASH")
    prior_rehash=verify_runtime_scope()
    s=g.get("PV_PREFLIGHT","").split(":")
    need(len(s)==6 and s[:3]==["v1",PIN["scope"],g["GITHUB_SHA"]] and
         re.fullmatch(r"[1-9][0-9]{9}",s[3]) and re.fullmatch(r"[a-f0-9]{64}",s[4]) and s[4] not in (PIN["artifact"]["sha256"],PIN["sdk"]["sha256"],PIN["artifact"]["readbackApprovalSha256"],PIN["candidateProfile"]["selectedDesign"]["patchSha256"],PIN["innerMembers"]["lib/rum.dll"]["sha256"],PIN["outerMembers"]["readback.json"]["sha256"],PIN["candidateProfile"]["selectedDesign"]["pg19Compat"]["patchSha256"],PIN["historicalAcceptance"]["pg16PriorCanaryApproval"],
          PIN["historicalAcceptance"]["pg16PriorCanaryArtifactSha"],PIN["historicalAcceptance"]["pg16PriorReadbackSha"],PIN["historicalAcceptance"]["pr560FailedBuildApproval"],PIN["historicalAcceptance"]["pr560FailedBuildArtifactSha"],PIN["historicalAcceptance"]["pr560FailedBuildReadbackSha"]) and
         s[5]==PIN["sdk"]["sha256"] and -60<=int(time.time())-int(s[3])<=900,"DENIED_APPROVAL_AND_FRESHNESS")
    return {"issuedEpoch":int(s[3]),"approvalRecordSha256":s[4],"priorApprovalFileRehashProvided":g["PV_PRIOR_APPROVAL"],"priorApprovalFileRehash":prior_rehash,"priorApprovalRehashAttestedByMuseInput":True,"priorApprovalOriginalFileIndependentlyReadOnRunner":False,"vendorCoreContractStatus":"UNVERIFIED_HOLD"}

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

def verify_prior_provenance(prior, jobs):
    """Pin the exact historical attempt and successful job; never infer a job's success from the matrix run."""
    a=PIN["artifact"]
    need((prior["id"],prior["run_attempt"],prior["head_sha"],prior["head_branch"],prior["status"],prior["conclusion"],
          prior["event"],prior["name"],prior["workflow_id"],prior["path"],prior["repository"]["id"],prior["head_repository"]["id"])==
         (a["run"],a["attempt"],a["head"],a["ref"],"completed",a["runConclusion"],
          a["runEvent"],a["runName"],a["workflowId"],a["workflowPath"],PIN["repoId"],PIN["repoId"]),"PRIOR_RUN_IDENTITY")
    roster=jobs["jobs"]
    need(jobs["total_count"]==a["jobCount"] and len(roster)==a["jobCount"] and
         len({j["id"] for j in roster})==len(roster),"PRIOR_JOB_ROSTER")
    by_id=[j for j in roster if j["id"]==a["job"]]
    by_name=[j for j in roster if j["name"]==a["jobName"]]
    need(len(by_id)==len(by_name)==1 and by_id[0]["id"]==by_name[0]["id"],"PRIOR_JOB_SELECTION")
    j=by_id[0]
    need((j["id"],j["name"],j["run_id"],j["run_attempt"],j["head_sha"],j["head_branch"],j["status"],j["conclusion"])==
         (a["job"],a["jobName"],a["run"],a["attempt"],a["head"],a["ref"],"completed","success"),"PRIOR_JOB_IDENTITY")
    steps=[{"number":s["number"],"name":s["name"],"status":s["status"],"conclusion":s["conclusion"]} for s in j["steps"]]
    need(steps==a["stepRoster"],
         "PRIOR_JOB_STEPS")
    return {"run":prior["id"],"attempt":prior["run_attempt"],"head":prior["head_sha"],"ref":prior["head_branch"],
            "workflowId":prior["workflow_id"],"runStatus":prior["status"],"runConclusion":prior["conclusion"],
            "jobCount":len(roster),"jobId":j["id"],"jobName":j["name"],"jobStatus":j["status"],"jobConclusion":j["conclusion"],
            "steps":steps}

def main(base):
    receipt=identity();a=PIN["artifact"];s=PIN["sdk"]
    verify_fixtures(BASE.parent/"fixtures")
    verify_canary_contract(BASE)
    # The two exact GET origins below are never reached without individual approvals.
    route=f'repos/{PIN["repo"]}/actions/artifacts/{a["id"]}'
    md=gh_api(route); prov=md["workflow_run"]
    need(md["name"]==a["name"] and (md["id"],md["size_in_bytes"],md["digest"],md["expired"],md["expires_at"])==(a["id"],a["bytes"],"sha256:"+a["sha256"],False,a["expiresAt"]) and
         (prov["id"],prov["repository_id"],prov["head_repository_id"],prov["head_sha"],prov["head_branch"])==(a["run"],PIN["repoId"],PIN["repoId"],a["head"],a["ref"]),
         "PRIOR_ARTIFACT_METADATA")
    prior=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/1')
    jobs=gh_api(f'repos/{PIN["repo"]}/actions/runs/{a["run"]}/attempts/{a["attempt"]}/jobs?per_page=100')
    provenance=verify_prior_provenance(prior,jobs)
    identity()
    raw=base/"prior-artifact.zip"; gh_api(route+"/zip",raw)
    need(raw.stat().st_size==a["bytes"],"PRIOR_OUTER_SIZE")
    members=verify_original(raw.read_bytes());raw.unlink()
    src=BASE.parent/"fixtures"; shutil.copytree(src,base/"fixtures")
    verify_fixtures(base/"fixtures")
    identity()
    dest=base/s["filename"]; url=s["url"]
    need(url=="https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip","SDK_ORIGIN")
    run=subprocess.run(["curl.exe","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","20",
        "--max-time","220","--max-filesize",str(s["bytes"]),"--write-out","%{http_code}|%{url_effective}",
        "-o",str(dest),url],check=True,timeout=225,capture_output=True,text=True)
    need(run.stdout=="200|"+url and dest.stat().st_size==s["bytes"] and file_sha(dest)==s["sha256"],"SDK_ARCHIVE_BYTES")
    with zipfile.ZipFile(dest) as z:
        es=z.infolist()
        need(len(es)==s["entryCount"] and sum(e.file_size for e in es)<=(3<<30),"SDK_ARCHIVE_BOUNDS")
        # The complete same-version SDK is already SHA-bound. Only derive the explicitly named local libpq member.
        dh=s['derivedLibpq'];need(dh['path']=='bin/libpq.dll' and dh['path'] not in s['tools'],'DERIVED_LIBPQ_SCOPE')
        libpq_es=[e for e in es if e.filename=='pgsql/'+dh['path']]
        need(len(libpq_es)==1 and not libpq_es[0].is_dir(),'MISSING_FIXED_SDK_LIBPQ')
        libpq_bytes=z.read(libpq_es[0]);amd64(libpq_bytes,dll=True)
        libpq_pin={'bytes':len(libpq_bytes),'sha256':sha(libpq_bytes)}
        del libpq_bytes
        sdk_abi_facts=inspect_sdk_zip(z)
        fixed=PIN["buildReceiptFacts"]["sdkFacts"]
        # Exact values from independent actual #567, never guessed or PG16 imports.
        need(len(fixed["requiredMembers"])==42,"PG19_ACTUAL_BUILD_MEMBER_ROSTER")
        for n,spec in fixed["requiredMembers"].items():
            candidates=[e for e in es if e.filename=="pgsql/"+n]
            need(len(candidates)==1 and not candidates[0].is_dir(),"SDK_REBUILD_ABI_MEMBER_UNIQUE")
            verify_bytes(z.read(candidates[0]),spec,"SDK_REBUILD_ABI_MEMBER")
        observed_header_facts={}
        for entry in es:
            if not entry.is_dir() and entry.filename.startswith("pgsql/include/"):
                rel=entry.filename[len("pgsql/"):]
                need(rel not in observed_header_facts,"SDK_PG19_HEADER_UNIQUE")
                hb=z.read(entry);observed_header_facts[rel]={"bytes":len(hb),"sha256":sha(hb)}
        need(len(observed_header_facts)==fixed["headerRosterCount"],"SDK_PG19_HEADER_ROSTER")
        need(sha(json.dumps(observed_header_facts,sort_keys=True,separators=(",",":")).encode())==fixed["headerRosterSha256"],"SDK_PG19_HEADER_DIGEST")
        need(sdk_abi_facts["headerFacts"]["pgVersionNum"]==190000,"SDK_PG19_HEADER_VERSION")
        derived_tools={}
        need(set(s["derivedToolNames"])=={"bin/initdb.exe","bin/pg_ctl.exe","bin/pg_isready.exe","bin/pg_config.exe"} and not (set(s["derivedToolNames"])&set(s["tools"])),"SDK_DERIVED_TOOL_SCOPE")
        for rel in s["derivedToolNames"]:
            candidates=[e for e in es if e.filename=="pgsql/"+rel]
            need(len(candidates)==1 and not candidates[0].is_dir(),"SDK_DERIVED_TOOL_UNIQUE")
            bb=z.read(candidates[0]);amd64(bb);derived_tools[rel]={"bytes":len(bb),"sha256":sha(bb)}
            del bb
        seen=set()
        for e in es:
            n=archive_safe(e)
            need(n.casefold() not in seen,"SDK_PATH_COLLISION")
            seen.add(n.casefold())
            if not e.is_dir() and n.startswith(("pgsql/bin/","pgsql/lib/","pgsql/share/")):
                p=base/n;p.parent.mkdir(parents=True,exist_ok=True)
                with z.open(e) as src,p.open("xb") as out:shutil.copyfileobj(src,out)
    dest.unlink()
    tools={n:tool_fact(base/"pgsql"/n,v,n.endswith(".dll")) for n,v in {**s["tools"],**derived_tools}.items()}
    tools[dh['path']]=tool_fact(base/'pgsql'/dh['path'],libpq_pin,dll=True)
    diff=PIN["gitDiff"];tools["git-diff"]=tool_fact(Path(diff["path"]),diff)
    for n in PIN["install"]:
        write_new(base/"pgsql"/n,members[n])
    write_new(base/"staged.json",json.dumps({
        "preflight":receipt,"artifactId":a["id"],"artifactName":md["name"],"priorPackageHead":a["head"],"historicalProvenance":provenance,
        "outerSha256":a["sha256"],"packageSha256":PIN["outerMembers"][PIN["innerName"]]["sha256"],
        "spdxSha256":PIN["outerMembers"][PIN["spdxName"]]["sha256"],
        "sdkSha256":s["sha256"],"tools":tools,"derivedLibpqPinOrigin":dh["pinOrigin"],"derivedLibpqZipMember":libpq_pin,"notice":PIN["innerMembers"]["LICENSE"],"installedMembers":{n:PIN["innerMembers"][n] for n in PIN["install"]},
        "nativeDll":PIN["innerMembers"]["lib/rum.dll"],
        "fixtureLicenseSha256":PIN["suite"]["members"]["LICENSE"]["sha256"],"spdxDeclared":"PostgreSQL","spdxConcluded":"NOASSERTION","noticeReadbackMatched":True,"suiteOrder":PIN["suite"]["order"],"sdkZipRemoved":not dest.exists(),"priorArchiveRemoved":not raw.exists(),"fixturesExpanded":len(PIN["suite"]["members"]),"sourceFixtureCount":len(PIN["suite"]["sourceMembers"]),"sdkContribMembers":{},"sdkContribMissing":[],"sqlOnly":False,"sdkEntryCount":len(es),
        "candidateProfile":PIN["candidateProfile"],"sdkAbiInventory":sdk_abi_facts,"exactRebuildAbiSdkMembersVerified":42,"derivedPg19ToolPins":derived_tools,"exactRebuildHeaderRosterVerified":fixed["headerRosterCount"],"vendorCoreBinding":PIN["vendorCoreBinding"]
    },indent=2).encode())

if __name__=="__main__":
    if sys.argv[1:2]==["--verify-original"]:
        verify_original(Path(sys.argv[2]).read_bytes())
        verify_fixtures(BASE.parent/"fixtures")
        print("ORIGINAL_AND_FIXTURES_STATIC_MATCH")
    else:
        try:main(Path(sys.argv[1]).resolve(strict=True))
        except Exception as e:
            t=str(e);print("CANARY_PREPARE_HOLD",t if re.fullmatch(r"[A-Z0-9_]{1,100}",t) else type(e).__name__);sys.exit(1)
