#!/usr/bin/env python3
"""Offline direct-input regression for h3 PG15-19 on exact staging #930.
No acquisition, approval creation, workflow dispatch, publication, or formal closure.
The repo-root may be a local #930 reconstruction with the exact retained h3 inputs.
"""
import argparse, hashlib, importlib.util, io, json, pathlib, tempfile, zipfile

DEFAULT_ROOT=pathlib.Path(__file__).resolve().parents[2]
SPEC=DEFAULT_ROOT/"docs/notice-h3-pg15-19-candidate-930-dispatch-ready-v1/notice-h3-pg15-19-dispatch-input.json"

def mod(root,name):
    p=root/"scripts/final-private-prep"/(name+".py")
    s=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
    return m
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def reject(fn):
    try:fn()
    except (ValueError,AssertionError):return
    raise AssertionError("EXPECTED_EXISTING_REJECTION")
def main():
    a=argparse.ArgumentParser()
    a.add_argument("--repo-root",type=pathlib.Path,default=DEFAULT_ROOT)
    a.add_argument("--spec",type=pathlib.Path,default=SPEC)
    args=a.parse_args();root=args.repo_root.resolve()
    data=json.loads(args.spec.read_bytes());pins=data["pins"];rows=data["slotInputs"];expected=data["expectedReadback"]
    n=mod(root,"notice-61-inputs");q=mod(root,"seq1-same-run-intake")
    ext=mod(root,"notice-61-external-inputs");recalc=mod(root,"recompute-candidate-effective-recipes")
    ss=mod(root,"single-slot-final")
    passed=0
    # 1. Direct-input identity and five exact unique slots; no actual approval/head supplied.
    need([x["slot_key"] for x in rows]==[f"h3|{p}" for p in range(15,20)],"H3_EXACT_FIVE")
    need(data["stagingApply"]["head"]=="98b2e6a9a3823ce136765a99dd03ec967a0fff8e","STAGING_930")
    need(data["dispatchTarget"]["expected_commit"] is None and data["dispatchTarget"]["private_input_envelope"] is None and all(x["actualGenuineApproval"] is None for x in rows),"LIVE_INPUTS_NOT_SUPPLIED")
    need(data["governance"]["formalBindingCount"]==0 and data["governance"]["actualFormalNoticeClosure"] is False,"FORMAL_ZERO")
    passed+=1
    # 2. Actual unchanged staged source bytes/sha/blob, including local fixed h3 adapter.
    for key in ("workflow","attestedWorkflow","deliveryIndex","notice61Manifest","manifest","adapter","externalIntakeHelper"):
        f=pins[key];b=(root/f["path"]).read_bytes()
        need((len(b),sha(b),blob(b))==(f["bytes"],f["sha256"],f["gitBlobSha1"]),key)
    passed+=1
    # 3. Recompute all 296 through unchanged #930 function, exactly ten shared inputs.
    rec=recalc.recompute_effective_recipes(root)
    need(len(rec["slots"])==296 and rec["sourceFilesShared"]==pins["sourceFilesShared"] and len(rec["sourceFilesShared"])==10,"EXACT_SHARED_TEN")
    need(rec["common_candidate_files_sha256"]==pins["common_candidate_files_sha256"],"EXACT_COMMON")
    need(rec["actualRuntimeRecipeBindings"]==0 and rec["formalBindingCount"]==0,"NO_ACTUAL_OR_FORMAL")
    passed+=1
    # 4. New #930 recipe pin and old recipe pin differ as expected per slot.
    by={x["slot_key"]:x for x in rec["slots"]}
    for s in rows:
        x=by[s["slot_key"]]
        need(x["effective_recipe_sha256"]==s["effective_recipe_sha256"] and x["base_effective_recipe_sha256"]==s["base_effective_recipe_sha256"] and x["effective_recipe_sha256"]!=x["base_effective_recipe_sha256"],"RECIPE_EXACT:"+s["slot_key"])
    passed+=1
    # 5. Actual retained h3 notice bytes/roster and manifest-derived core pin.
    nm,slot_manifest=n.manifest(root)
    em=nm["extensions"]["h3"];need(em["noticeZipDestinations"]==pins["noticeZipDestinations"],"ZIP_DESTS_EXACT")
    for path,f in pins["noticeFiles"].items():
        b=(root/"build/extensions/h3"/path).read_bytes()
        need((len(b),sha(b))==(f["bytes"],f["sha256"]),"NOTICE_BYTES:"+path)
    need(len(em["noticeZipDestinations"])==3 and nm["h3CorePin"]==pins["h3CorePin"],"H3_CORE_AND_THREE_NOTICES")
    passed+=1
    # 6. Produce exact existing planned reference, no actual source fetch or approval.
    for s in rows:
        key=s["slot_key"];ref=n.planned_reference(root,key)
        need(ref==s["plannedSourceReference"] and sha(q.canonical(ref)+b"\n")==s["plannedSourceReferenceSha256"],"SOURCE_REFERENCE:"+key)
        need(ref["actualGitCheckoutVerified"] is False and ref["sourceArchive"] is None and ref["requiredH3CorePin"]==pins["h3CorePin"],"PLANNED_ONLY:"+key)
        need(q.source_reference(root,ref,key)==ref,"EXISTING_SOURCE_REFERENCE:"+key)
    passed+=1
    # 7. Existing route/SDK identity from unchanged code, source and expected SDK only.
    for s in rows:
        key=s["slot_key"];rt=q.route(key);sdk=s["sdkExpected"]
        need(rt["mode"]==s["source_intake_mode"] and rt["source_url"]==data["target"]["sourceGitUrl"] and rt["source_commit"]==data["target"]["sourceCommit"] and rt["sdk_url"]==sdk["url"] and rt["sdk_sha256"]==sdk["sha256"] and rt["adapter_external_fetch_kind"]=="h3-core-cmake-fetchcontent" and rt["needsWinflex"] is False,"EXISTING_H3_ROUTE:"+key)
        need(sorted(q.fields_for(key))==sorted(data["dispatchTarget"]["requiredEnvelopeFiles"]),"EXISTING_ENVELOPE:"+key)
    passed+=1
    # 8. Existing #592 ordinary row selects exact approved source / SDK, without provider dependencies.
    plan=json.loads((root/"metadata/final-private-prep/slot-plan.json").read_bytes());pl={}
    specs={f"sdk:{s['pg_major']}":{"version":s["pg_version"],"bytes":s["sdkExpected"]["bytes"],"sha256":s["sdkExpected"]["sha256"],"entryCount":s["sdkExpected"]["entryCount"]} for s in rows}
    for s in rows:
        key=s["slot_key"];row=n.slot_row(plan,specs,key,root);pl[key]=row
        need(row["kind"]=="BUILD_COMPARE" and row["planned_scope"]==s["planned_scope"] and row["depends_on_provider_slots"]==[],"EXACT_ORDINARY_ROW:"+key)
    passed+=1
    # 9. Existing scoped policy accepts specification examples; these are NOT genuine tickets.
    for s in rows:
        f=s["expectedApprovalFieldsNotAnApproval"];key=s["slot_key"]
        need(q.approved(f,key) and ext.approved(root,key,f),"EXISTING_H3_SCOPE:"+key)
    passed+=1
    # 10. Existing conditional acquisition rejects missing/wrong pins and unrelated acquisitions.
    for s in rows:
        f=s["expectedApprovalFieldsNotAnApproval"];key=s["slot_key"]
        for change in ({"allow_pinned_h3_core_fetch_get":False},{"h3_core_pin":dict(pins["h3CorePin"],sha256="0"*64)},{"allow_pinned_meson_ninja_get":True},{"allow_pinned_provider_artifact_get":True}):
            need(not q.approved(dict(f,**change),key) and not ext.approved(root,key,dict(f,**change)),"EXISTING_REJECT:"+key)
    passed+=1
    # 11. Existing recipe_row accepts recomputed, refuses stale digest; no true frame issued.
    old_meta=ss.META
    try:
        with tempfile.TemporaryDirectory() as d:
            ss.META=pathlib.Path(d);(ss.META/"effective-recipes.json").write_text(json.dumps(rec))
            for s in rows:
                key=s["slot_key"]
                need(ss.recipe_row(pl[key],{"effective_recipe_sha256":s["effective_recipe_sha256"]})["effective_recipe_sha256"]==s["effective_recipe_sha256"],"RECIPE_RECEIVER:"+key)
                reject(lambda: ss.recipe_row(pl[key],{"effective_recipe_sha256":s["base_effective_recipe_sha256"]}))
    finally:ss.META=old_meta
    passed+=1
    # 12. Existing #929 non-HTTP stage projection; placeholders are local test-only data.
    for s in rows:
        key=s["slot_key"]
        fixture={"candidate_source_head":"a"*40,"extension_upstream_commit":data["target"]["sourceCommit"],"actual_source_archive_or_checkout_receipt_sha256":"1"*64,"actual_toolchain_receipt_sha256":None,"actual_notice_input_roster_sha256":"2"*64,"sdk":{"actual_intake_receipt_sha256":"3"*64},"workflow":{"reviewed_workflow_raw_sha256":pins["workflow"]["sha256"]},"host":{"private_transport_receipt_sha256":None,"approved_isolation_preflight_sha256":"4"*64},"provider_inputs":[]}
        stage=ss.project_build_compare_stage({"stage":{}},fixture,pl[key])
        need(all(k in stage for k in expected["requiredStageFields"]) and expected["omittedHttpOnlyStageField"] not in stage,"STAGE_11:"+key)
    passed+=1
    # 13. Original #926 artifact layout + fixed H3 core helper and observation fields.
    att=(root/pins["attestedWorkflow"]["path"]).read_text()
    need("single-slot-final-readback-" in att and "single-slot-final-package-" in att and "readback.json" in att and "unsigned-inner.zip" in att,"EXISTING_SEPARATE_ARTIFACT_LAYOUT")
    need(ext.H3_SHA==pins["h3CorePin"]["sha256"] and ext.H3_DOWNLOAD==pins["h3CorePin"]["downloadUrl"] and ext.H3_LICENSE=={"bytes":11357,"sha256":pins["noticeFiles"]["licenses/H3-CORE-APACHE-2.0"]["sha256"]},"EXACT_CORE_HELPER")
    wrapper=(root/"scripts/final-private-prep/single-slot-final.py").read_text()
    need(expected["noticeObservationField"] in wrapper and expected["externalInputObservationField"] in wrapper,"EXISTING_OBSERVATION_PATH")
    passed+=1
    # 14. Existing notice observation on a clearly synthetic ZIP using actual retained notice bytes.
    for s in rows:
        key=s["slot_key"];sdk=s["sdkExpected"];commit="a"*40
        info={"schema":"pgextwin.unsigned-diagnostic-package/v1","extension":"h3","upstreamCommit":data["target"]["sourceCommit"],"postgresql":{"major":s["pg_major"],"version":s["pg_version"],"distribution":"EDB binaries","archiveSha256":sdk["sha256"]},"candidateHead":commit,"formalBindingCount":0,"runtimeExecuted":False}
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as z:
            z.writestr("PACKAGE-INFO.json",json.dumps(info))
            for dest,rel in pins["noticeZipDestinations"].items():z.writestr(dest,(root/"build/extensions/h3"/rel).read_bytes())
        raw=buf.getvalue()
        rb={"schema":"pgextwin.final-private-build-readback/v1","slot":key,"mode":"BUILD_COMPARE","commit":commit,"formalBindingCount":0,"stage":{"packageBytes":len(raw),"packageSha256":sha(raw),"sdkSha256":sdk["sha256"]}}
        src={"actualGitCheckoutVerified":True,"actualCommit":data["target"]["sourceCommit"]}
        obs=n.observe_diagnostic(root,key,raw,src,rb)
        need(len(obs["verifiedNoticeMembers"])==3 and obs["actualFinalNoticeClosure"] is False and obs["formalBindingCount"]==0,"FIXTURE_ONLY_NOTICE_OBSERVATION:"+key)
    passed+=1
    print(f"NOTICE_H3_PG15_19_CANDIDATE_930_READY_PASS={passed}/14 (exact_shared=10/10, recipes=296, h3=5/5, actual_dispatch=0, formal=0)")
    return 0
if __name__=="__main__":raise SystemExit(main())
