#!/usr/bin/env python3
"""Local single-slot rebuild/sidecar input transport for #840's 68 remaining rows.
Uses the actually adopted private candidate's existing producer/frame/pack and
the unchanged #829 sidecar functions. No GET, actual approval creation,
dispatch, input ZIP mutation, simulation, signing, or formal admission.
"""
import argparse,contextlib,hashlib,importlib.util,io,json,pathlib,re,sys,tempfile,types,zipfile
HERE=pathlib.Path(__file__).resolve().parent
DEFAULT_INDEX=HERE.parents[1]/"docs/notice-83-sidecar-direct-inputs-15-ready-v1/notice-83-sidecar-direct-inputs.json"
INDEX_SHA="3e7ef3a0d700d9f599044d4f485915af47ee21d7d32fefe41677266dd5c8964a"
TOOL_SHA="e173b720f8285f4e4cc4b54a5a7470412abb5bf0e6a2a57cb94545ab0ef0f13d"
MANIFEST_SHA="1f706167fced2f7de236a98045788a713f4d0ea46276db2ada730c9b754ca49c"
VERIFIER_SHA="9d4e83c02fcde6ab1be65fc00cb458350bedd5fe7732cc858f4d102c05166e77"
SBOM_SHA="63f2e2efea6b6473971c00c27ba0bc274351ae059470418a87a6a59adf17cdfb"
REPO="pgextwin/private-prep"
REF="refs/heads/candidate/final-296-v1"
def need(ok,code):
    if not ok:raise ValueError(code)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def packet(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()+b"\n"
def read(path):
    p=pathlib.Path(path);need(p.is_file() and not p.is_symlink(),"LOCAL_INPUT_REQUIRED");return p.read_bytes()
def parse(raw):return json.loads(raw.decode("utf-8-sig"))
def put(path,raw):
    with path.open("xb") as f:f.write(raw)
def mod(path):
    p=pathlib.Path(path);s=importlib.util.spec_from_file_location(p.stem,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def index(path):
    raw=read(path);need(sha(raw)==INDEX_SHA,"EXACT_840_MISSING_SLOT_INDEX")
    v=parse(raw);rows=v["slots"];missing=[r for r in rows if not r["readyForImmediateSidecarApply"]]
    need(len(rows)==83 and len(missing)==68 and len({r["slot"] for r in rows})==83
         and all(r["readyStatus"]=="NOT_READY_MISSING_STANDARD_PACKAGE_INFO" for r in missing),
         "EXACT_EXISTING_68_REBUILD_SCOPE")
    return {r["slot"]:r for r in missing}
def candidate(path):
    root=pathlib.Path(path).resolve(strict=True)
    prep=mod(root/"scripts/final-private-prep/prepare-seq1-dispatch.py")
    return root,prep,prep.q
def route_for(root,prep,q,old):
    route=q.route(old["slot"]);slot=old["slot"]
    _,row=prep.row_plan(slot)
    need(row["kind"]=="BUILD_COMPARE" and row["slot_key"]==slot
         and route["extension"]==old["extension"] and route["major"]==old["pgMajor"],"EXACT_EXISTING_BUILD_COMPARE_ROUTE")
    need(slot not in q.RECORD_SLOTS and slot not in q.PLPGSQL_CHECK_SLOTS,"NO_NEW_PROVIDER_OR_TOOL_ROUTES")
    if slot in q.NOTICE_61_SLOTS:
        need(route["adapter_external_fetch_kind"] is None,"EXACT_CLEAN_NOTICE_61_REBUILD")
        source_kind="CURRENT_REVIEWED_NOTICE_PLANNED_SOURCE"
    elif slot in q.BRIDGE_SOURCE_SLOTS:
        source_kind="CURRENT_REVIEWED_FIXED_GIT_PLANNED_SOURCE"
    else:
        need(route["extension"]=="pg_tle" and slot in q.FIXED_SLOTS,"EXACT_RETAINED_PG_TLE_SOURCE")
        source_kind="RETAINED_PG_TLE_SOURCE_REFERENCE"
    return route,row,source_kind
def inventory(a):
    missing=index(a.index);root,prep,q=candidate(a.candidate)
    slots=[a.slot] if a.slot else list(missing)
    result=[]
    for slot in slots:
        need(slot in missing,"EXACT_840_MISSING_SLOT");old=missing[slot]
        rt,row,source_kind=route_for(root,prep,q,old)
        required=[f"sdk-{rt['major']}.json","pgport-readback.json","fresh-live.json"]
        if source_kind=="RETAINED_PG_TLE_SOURCE_REFERENCE":required.append("retained-source-reference.json")
        if rt["needsWinflex"]:required.append("winflex.json")
        if slot in q.HTTP_SLOTS:required.append("curl.json")
        required.append("new-genuine-approval.json")
        result.append({"slot":slot,"historicalRun":old["liveRunId"],"historicalArtifactId":old["liveArtifactId"],
                       "historicalArtifactName":old["liveArtifactName"],"historicalHead":old["liveHeadSha"],
                       "historicalZipSha256":old["currentPrePatchZipSha256"],
                       "historicalZipBytes":old["currentPrePatchZipBytes"],
                       "historicalReadbackSha256":old["liveReadbackSha256"],
                       "requiredScope":row["planned_scope"],"intake":rt["mode"],"sourceKind":source_kind,
                       "sourceGitUrl":rt["source_url"],"sourceCommit":rt["source_commit"],
                       "sameSdk":{"url":rt["sdk_url"],"sha256":rt["sdk_sha256"],"bytes":row["sdk_expected"]["bytes"],
                                  "entryCount":row["sdk_expected"]["entryCount"]},
                       "winflex":({"url":q.WIN_URL,"sha256":q.WIN_SHA} if rt["needsWinflex"] else None),
                       "curl":({"url":q.bridge_helper().CURL_URL,"sha256":q.bridge_helper().CURL_SHA} if slot in q.HTTP_SLOTS else None),
                       "requiredLocalFiles":required,
                       "newRunId":None,"newTargetZipSha256":None,"newSidecarSha256":None,"formalBindingCount":0})
    return result

def prepare(a):
    old=index(a.index)[a.slot];root,prep,q=candidate(a.candidate)
    head=prep.current_head(a.expected_commit)
    rt,row,source_kind=route_for(root,prep,q,old)
    out=pathlib.Path(a.out);out.mkdir(exist_ok=False)
    if source_kind=="RETAINED_PG_TLE_SOURCE_REFERENCE":
        need(a.retained_source_reference is not None,"PRESERVED_PG_TLE_SOURCE_REFERENCE_REQUIRED")
        source_raw=read(a.retained_source_reference)
    else:
        need(a.retained_source_reference is None,"RETAINED_REFERENCE_NOT_DECLARED_FOR_SLOT")
        helper=q.notice61_helper() if a.slot in q.NOTICE_61_SLOTS else q.bridge_helper()
        source_raw=q.canonical(helper.planned_reference(root,a.slot))+b"\n"
    source=out/"source-reference.json";put(source,source_raw)
    frame_dir=out/"frame"
    prep.make_frame(types.SimpleNamespace(slot=a.slot,expected_commit=head,live_preflight=a.live_preflight,
        source_reference=source,sdk_receipt=a.sdk_receipt,isolation_receipt=a.isolation_receipt,
        winflex_receipt=a.winflex_receipt,curl_receipt=a.curl_receipt,out=frame_dir,
        provider_reference=None,producer_frame=None,producer_approval=None))
    raw=read(frame_dir/"private-frame.json");m=q.parse(raw);need(m["candidate_source_head"]==head,"EXACT_ACTUAL_NEW_FRAME_HEAD")
    # Non-authorizing worksheet only; genuine owner approval remains a separate
    # actual file, never created here or copied from the historical Run.
    grant={"schema":"pgextwin.final-candidate-private-approval/v1","slot_key":a.slot,"scope":row["planned_scope"],
           "mode":"BUILD_COMPARE","source_intake_mode":rt["mode"],"source_git_url":rt["source_url"],
           "source_commit":rt["source_commit"],"allow_pinned_source_get":True,"allow_pinned_get":True,
           "sdk_url":rt["sdk_url"],"sdk_sha256":rt["sdk_sha256"],
           "allow_pinned_winflex_get":rt["needsWinflex"],"winflex_url":q.WIN_URL if rt["needsWinflex"] else None,
           "winflex_sha256":q.WIN_SHA if rt["needsWinflex"] else None,
           "allow_pinned_curl_get":a.slot in q.HTTP_SLOTS,"curl_url":q.bridge_helper().CURL_URL if a.slot in q.HTTP_SLOTS else None,
           "curl_sha256":q.bridge_helper().CURL_SHA if a.slot in q.HTTP_SLOTS else None,
           "allow_pinned_meson_ninja_get":False,"meson_ninja_pins":None,
           "allow_pinned_h3_core_fetch_get":False,"h3_core_pin":None,
           "allow_pinned_plpgsql_tool_wheels_get":False,"plpgsql_tool_wheels":None,
           "allow_pinned_provider_artifact_get":False,"allow_pinned_record_artifact_get":False,
           "allow_pinned_timeseries_provider_artifact_get":False,"allow_pinned_package_artifact_get":False,
           "allow_pinned_roaring_artifact_get":False,
           "private_dispatch_inputs_only":True,"private_diagnostic_output_only":True,"no_formal_actions":True,
           "no_other_external_get_or_public_output":True,"attempt":1,"repository_id":m["workflow"]["repository_id"],
           "workflow_head":head,"workflow_ref":REF,"candidate_input_manifest_sha256":sha(raw)}
    put(out/"approval-request.json",packet({"status":"NEEDS_SEPARATELY_ISSUED_GENUINE_APPROVAL",
            "required_fresh_fields":["approved","recorded_epoch"],"binding_values":grant,"formalBindingCount":0}))
    print(json.dumps({"slot":a.slot,"head":head,"privateFrameSha256":sha(raw),"dispatchPerformed":False}))
def pack(a):
    need(a.slot in index(a.index),"EXACT_840_MISSING_SLOT")
    _,prep,_=candidate(a.candidate)
    prep.pack(types.SimpleNamespace(slot=a.slot,expected_commit=a.expected_commit,inputs=pathlib.Path(a.prepared)/"frame",
                                  approval=a.approval,output=a.output))

def tools(a):
    # Exact existing implementation and unchanged existing validators.
    need(sha(read(a.sidecar_tool))==TOOL_SHA and sha(read(a.sidecar_manifest))==MANIFEST_SHA,
         "EXACT_EXISTING_829_SIDECAR_IMPLEMENTATION")
    tool=mod(a.sidecar_tool);manifest=tool.load_manifest(a.sidecar_manifest)
    rows=[s for s in manifest["slots"] if s["slot"]==a.slot]
    need(len(rows)==1,"EXACT_EXISTING_NOTICE_SIDECAR_SLOT")
    return tool,manifest,rows[0]

def admit_pair(a,old,tool,row):
    outer=read(a.outer);loc=parse(read(a.locator))
    need(loc["repository"]==REPO and loc["ref"]==REF and loc["slot"]==a.slot
         and loc["head"]==a.expected_commit and loc["attempt"]==1 and loc["status"]=="completed"
         and loc["conclusion"]=="success" and type(loc["run"]) is int and loc["run"]!=old["liveRunId"]
         and type(loc["artifactId"]) is int and loc["outerBytes"]==len(outer) and loc["outerSha256"]==sha(outer),
         "NEW_ACTUAL_BUILD_PAIR_LOCATOR_REQUIRED")
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        rb_raw=z.read("readback.json");inner=z.read("unsigned-inner.zip")
    rb=parse(rb_raw);result=rb["result"]
    need(loc["readbackSha256"]==sha(rb_raw) and rb["repo"]==REPO and rb["ref"]==REF and rb["commit"]==a.expected_commit
         and str(rb["run"])==str(loc["run"]) and rb["attempt"]==1 and rb["slot"]==a.slot
         and rb["mode"]=="BUILD_COMPARE" and rb["formalBindingCount"]==0
         and result["status"]=="BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY" and result["runtimeExecuted"] is False
         and result["buildExit"]==0 and result["cleanupSafe"] is True and rb["workspaceRemoved"] is True,
         "ACTUAL_NEW_PRODUCER_BUILD_PAIR_REQUIRED")
    # Read existing embedded PACKAGE-INFO; never patch it. Use the existing
    # #829 output identity vocabulary, and the unchanged raw pair extractor.
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        need(z.testzip() is None,"ACTUAL_UNSIGNED_INNER_CRC")
        info=parse(z.read("PACKAGE-INFO.json"))
    std=row["standardPackageInfo"]
    # Same standard package/upstream requirements used by existing #829 and #664;
    # do not repack or synthesize missing metadata, or require extra fields.
    pkg=info.get("package");up=info.get("upstream");pg=info.get("postgresql")
    need(isinstance(pkg,dict) and isinstance(up,dict) and isinstance(pg,dict)
         and pkg.get("name")==row["extension"] and pkg.get("platform")=="windows" and pkg.get("architecture")=="x64"
         and type(up.get("version")) is str and up.get("version")==std["upstream"]["version"]
         and up.get("commit")==std["upstream"]["commit"] and pg.get("major")==row["pgMajor"]
         and info.get("candidateHead")==a.expected_commit and pg.get("archiveSha256")==rb["stage"]["sdkSha256"],
         "ACTUAL_NATIVE_STANDARD_PACKAGE_INFO_REQUIRED")
    out=pathlib.Path(a.out);out.mkdir(exist_ok=False)
    with tempfile.TemporaryDirectory() as td:
        src=pathlib.Path(td);put(src/"actual-producer-outer.zip",outer)
        extracted=tool.extract_private_artifacts(src,[row],out)
    need(set(extracted)=={a.slot} and read(out/row["localZipName"])==inner,"UNCHANGED_EXISTING_829_PAIR_EXTRACTION")
    put(out/"readback.json",rb_raw)
    receipt={"slot":a.slot,"actualProducerRun":loc["run"],"actualProducerArtifactId":loc["artifactId"],
         "actualProducerHead":a.expected_commit,"actualOuterBytes":len(outer),"actualOuterSha256":sha(outer),
         "actualReadbackSha256":sha(rb_raw),"actualInnerBytes":len(inner),"actualInnerSha256":sha(inner),
         "embeddedNativeStandardPackageInfo":True,"sidecarInputReady":True,"sidecarActualClosure":False,
         "formalBindingCount":0}
    put(out/"sidecar-ready.json",packet(receipt))
    return out,receipt,inner

def sidecars(a):
    old=index(a.index)[a.slot];tool,manifest,row=tools(a)
    out,receipt,inner=admit_pair(a,old,tool,row)
    if a.syft is None:
        print(json.dumps(receipt));return
    root,_,_=candidate(a.candidate)
    sbom=root/"build/scripts/validate-sbom.py"
    need(a.verifier is not None and sha(read(a.verifier))==VERIFIER_SHA and sha(read(sbom))==SBOM_SHA,
         "EXACT_EXISTING_664_AND_SBOM_VALIDATORS")
    sel=out/"selected";sel.mkdir()
    put(sel/f"{row['extension']}.json",read(root/"build/extensions"/row["extension"]/"extension.json"))
    # Reuse #829 exactly; no simulate-producer call and no PINFO modification.
    generated=tool.generate_one_sidecar(row,out,out,a.syft)
    validation=tool.validate_slots(manifest,[row],zip_dir=out,sidecar_dir=out,selected_dir=sel,
                                  verifier_path=a.verifier,validate_sbom_path=sbom)
    counts=validation["counts"]
    ok=(generated.get("embeddedPackageInfoStandard") is True and generated.get("spdxRootShaMatchesZip") is True
        and all(counts[k]==1 for k in ("slotsSelected","slotsPresent","sha256SidecarOk","spdxRootShaMatchesZip","validateSbomPass","sidecar664Accepted")))
    need(read(out/row["localZipName"])==inner,"ACTUAL_NATIVE_ZIP_UNCHANGED_AFTER_SIDECAR")
    # Keep only bounded validation facts; no tool stderr or raw package content.
    receipt.update(sidecarActualClosure=ok,sha256SidecarSha256=generated["sha256SidecarSha256"],
                   spdxSidecarSha256=generated["spdxSidecarSha256"],validationCounts=counts,
                   actualFinalNoticeClosure=False)
    put(out/"sidecar-validation.json",packet(receipt))
    print(json.dumps(receipt))
    need(ok,"SIDECAR_EXISTING_VALIDATION_NOT_COMPLETE")

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest="op",required=True)
    def common(x,slot=True):
        x.add_argument("--candidate",type=pathlib.Path,required=True);x.add_argument("--index",type=pathlib.Path,default=DEFAULT_INDEX)
        x.add_argument("--slot",required=slot)
    i=sub.add_parser("inventory");common(i,False)
    f=sub.add_parser("prepare");common(f);f.add_argument("--expected-commit",required=True)
    for n in ("live-preflight","sdk-receipt","isolation-receipt","out"):f.add_argument("--"+n,type=pathlib.Path,required=True)
    for n in ("retained-source-reference","winflex-receipt","curl-receipt"):f.add_argument("--"+n,type=pathlib.Path)
    k=sub.add_parser("pack");common(k);k.add_argument("--expected-commit",required=True)
    for n in ("prepared","approval","output"):k.add_argument("--"+n,type=pathlib.Path,required=True)
    g=sub.add_parser("sidecars");common(g);g.add_argument("--expected-commit",required=True)
    for n in ("outer","locator","out","sidecar-tool","sidecar-manifest"):g.add_argument("--"+n,type=pathlib.Path,required=True)
    g.add_argument("--syft",type=pathlib.Path);g.add_argument("--verifier",type=pathlib.Path)
    a=p.parse_args()
    if a.op=="inventory":print(json.dumps(inventory(a),indent=2));return
    {"prepare":prepare,"pack":pack,"sidecars":sidecars}[a.op](a)
if __name__=="__main__":
    try:main()
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,zipfile.BadZipFile) as exc:
        code=str(exc)
        print(json.dumps({"status":"HOLD_NOTICE68_INPUT_NOT_READY",
            "reason":code if re.fullmatch("[A-Z0-9_]{1,120}",code) else type(exc).__name__,
            "formalBindingCount":0,"dispatchPerformed":False}))
        sys.exit(2)
