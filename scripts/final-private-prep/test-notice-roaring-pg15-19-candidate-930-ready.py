#!/usr/bin/env python3
"""Exact #930-bound priority roaringbitmap NOTICE input exercise; offline only."""
import argparse,hashlib,importlib.util,json,pathlib,tempfile
DEFAULT_ROOT=pathlib.Path(__file__).resolve().parents[2]
SPEC=DEFAULT_ROOT/"docs/notice-roaring-pg15-19-candidate-930-dispatch-ready-v1/notice-roaring-pg15-19-dispatch-input.json"
def mod(root,name):
    p=root/"scripts/final-private-prep"/(name+".py");s=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def need(ok,msg):
    if not ok:raise AssertionError(msg)
def reject(fn):
    try:fn()
    except (ValueError,AssertionError):return
    raise AssertionError("EXPECTED_EXISTING_REJECTION")
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--repo-root",type=pathlib.Path,default=DEFAULT_ROOT);ap.add_argument("--spec",type=pathlib.Path,default=SPEC)
    a=ap.parse_args();root=a.repo_root.resolve();d=json.loads(a.spec.read_bytes());pins=d["pins"];rows=d["slotInputs"];exp=d["expectedReadback"]
    q=mod(root,"seq1-same-run-intake");b=mod(root,"bridge-first-inputs");ss=mod(root,"single-slot-final");rec=mod(root,"recompute-candidate-effective-recipes");passed=0
    # 1. Exact static priority batch; no actual private head, approval, or formal claim.
    need([s["slot_key"] for s in rows]==[f"roaringbitmap|{p}" for p in (16,15,17,18,19)] and [s["sequence"] for s in rows]==list(range(24,29)),"EXACT_FIVE_ORDER")
    need(d["stagingApply"]["head"]=="98b2e6a9a3823ce136765a99dd03ec967a0fff8e" and d["dispatchTarget"]["expected_commit"] is None and d["dispatchTarget"]["private_input_envelope"] is None and all(s["actualGenuineApproval"] is None for s in rows) and d["governance"]["formalBindingCount"]==0,"STAGING_AND_LIVE_NOT_SUPPLIED")
    passed+=1
    # 2. Actual staged workflow/index/plan/helper/manifest bytes/blob; exact retained adapter/patch.
    for k in ("workflow","attestedWorkflow","deliveryIndex","slotPlan","routeHelper","manifest","adapter","patch"):
        f=pins[k];raw=(root/f["path"]).read_bytes()
        need((len(raw),sha(raw),blob(raw))==(f["bytes"],f["sha256"],f["gitBlobSha1"]),"BYTE_PIN:"+k)
    passed+=1
    # 3. Unchanged #930 recalculation over exact 10 shared and complete 296 index.
    doc=rec.recompute_effective_recipes(root)
    need(len(doc["slots"])==296 and len(doc["sourceFilesShared"])==10 and doc["sourceFilesShared"]==pins["sourceFilesShared"] and doc["common_candidate_files_sha256"]==pins["common_candidate_files_sha256"] and doc["formalBindingCount"]==0,"EXACT_930_RECIPE_ROSTER")
    passed+=1
    # 4. Five recipe pins differ from pre-#930 static base.
    by={r["slot_key"]:r for r in doc["slots"]}
    for s in rows:
        x=by[s["slot_key"]];need(x["effective_recipe_sha256"]==s["effective_recipe_sha256"] and x["base_effective_recipe_sha256"]==s["base_effective_recipe_sha256"] and x["effective_recipe_sha256"]!=x["base_effective_recipe_sha256"],"RECIPE:"+s["slot_key"])
    passed+=1
    # 5. Actual selected manifest's full five ZIP-only NOTICE declarations compare to existing #601.
    m=json.loads((root/pins["manifest"]["path"]).read_bytes());decl={x["destination"]:x for x in m["packaging"]["files"] if x["targets"]==["zip"]}
    need(len(decl)==5 and decl==pins["expectedZipOnlyDeclarations"] and pins["actualNewZipOnlyMemberHashes"] is None,"FIVE_DECLARATIONS_NOT_ACTUAL")
    for s in rows:
        r=s["historicalNoticeReference"]
        need(r["slot"]==s["slot_key"] and r["sourcePr"]==601 and r["expectedFullZipOnlyDeclarations"]==decl and r["effectiveManifest"]["sha256"]==pins["manifest"]["sha256"] and r["effectiveManifest"]["blob"]==pins["manifest"]["gitBlobSha1"] and r["finalZipNoticeClosure"].startswith("HOLD_") and r["formalBindingCount"]==0,"601_DECLARATION:"+s["slot_key"])
    passed+=1
    # 6. Actual local selected 3 license source files + two #601 delta bytes for every slot.
    need(len(pins["noticeSourceFiles"])==3,"THREE_ACTUAL_SOURCE_NOTICES")
    for rel,f in pins["noticeSourceFiles"].items():
        raw=(root/f["path"]).read_bytes();need((len(raw),sha(raw),blob(raw))==(f["bytes"],f["sha256"],f["gitBlobSha1"]),"LICENSE_SOURCE:"+rel)
    for s in rows:
        delta=s["historicalNoticeReference"]["expectedDeltaMembers"];need(len(delta)==2,"TWO_DELTA")
        for dest,x in delta.items():
            raw=(root/"build/extensions/roaringbitmap"/decl[dest]["path"]).read_bytes()
            need({"bytes":len(raw),"sha256":sha(raw)}==x,"601_DELTA:"+dest)
    passed+=1
    # 7. Existing exact planned source reference includes manifest/adapter/patch/license.
    for s in rows:
        key=s["slot_key"];r=b.planned_reference(root,key)
        need(r==s["plannedSourceReference"] and sha(q.canonical(r)+b"\n")==s["plannedSourceReferenceSha256"] and r["actualGitCheckoutVerified"] is False and r["sourceArchive"] is None and r["sourceRoster"] is None,"REFERENCE:"+key)
        need(q.source_reference(root,r,key)==r,"EXISTING_SOURCE_REFERENCE:"+key)
        n={"members":r["noticeInputRoster"],"slot":key,"sourceCommit":r["sourceCommit"],"actualFinalZipClosure":False}
        need(q.notice_reference(root,r,n,key)==r["noticeInputRoster"],"EXISTING_NOTICE_REFERENCE:"+key)
    passed+=1
    # 8. Exact #592 sequence/priority rows, no provider, existing route and SDK pins.
    plan=json.loads((root/pins["slotPlan"]["path"]).read_bytes());p={x["slot_key"]:x for x in plan["actions"]}
    for s in rows:
        key=s["slot_key"];rt=q.route(key);r=p[key];sdk=s["sdkExpected"]
        need(r["sequence"]==rt["sequence"]==s["sequence"] and r["kind"]=="BUILD_COMPARE" and r["planned_scope"]==s["planned_scope"] and r["depends_on_provider_slots"]==[] and rt["source_commit"]==d["target"]["sourceCommit"] and rt["mode"]==s["source_intake_mode"] and rt["source_url"]==d["target"]["sourceGitUrl"] and rt["sdk_url"]==sdk["url"] and rt["sdk_sha256"]==r["sdk_expected"]["sha256"]==sdk["sha256"] and r["sdk_expected"]["bytes"]==sdk["bytes"] and r["sdk_expected"]["entryCount"]==sdk["entryCount"] and rt["needsWinflex"] is False,"PRIORITY_ROUTE:"+key)
        need(sorted(q.fields_for(key))==sorted(d["dispatchTarget"]["requiredEnvelopeFiles"]),"EXISTING_ENVELOPE:"+key)
    passed+=1
    # 9. Existing scoped approval accepts test examples, not genuine tickets.
    for s in rows:
        f=s["expectedApprovalFieldsNotAnApproval"];key=s["slot_key"];need(q.approved(f,key),"AUTH_SCOPE:"+key)
    passed+=1
    # 10. Existing approval refuses wrong source/sdk, extra WinFlex/curl/tool grants.
    for s in rows:
        f=s["expectedApprovalFieldsNotAnApproval"];key=s["slot_key"]
        for change in ({"source_commit":"0"*40},{"sdk_sha256":"0"*64},{"allow_pinned_winflex_get":True},{"allow_pinned_curl_get":True},{"allow_pinned_meson_ninja_get":True},{"allow_pinned_h3_core_fetch_get":True}):
            need(not q.approved(dict(f,**change),key),"EXISTING_REJECT:"+key)
    passed+=1
    # 11. Existing #930 recipe receiver accepts recomputed, refuses stale.
    old=ss.META
    try:
        with tempfile.TemporaryDirectory() as td:
            ss.META=pathlib.Path(td);(ss.META/"effective-recipes.json").write_text(json.dumps(doc))
            for s in rows:
                r=p[s["slot_key"]]
                need(ss.recipe_row(r,{"effective_recipe_sha256":s["effective_recipe_sha256"]})["effective_recipe_sha256"]==s["effective_recipe_sha256"],"RECIPE_RECEIVER")
                reject(lambda: ss.recipe_row(r,{"effective_recipe_sha256":s["base_effective_recipe_sha256"]}))
    finally:ss.META=old
    passed+=1
    # 12. Existing #929 projection, fixture-only pointer values; no actual output claimed.
    for s in rows:
        fixture={"candidate_source_head":"a"*40,"extension_upstream_commit":d["target"]["sourceCommit"],"actual_source_archive_or_checkout_receipt_sha256":"1"*64,"actual_toolchain_receipt_sha256":None,"actual_notice_input_roster_sha256":"2"*64,"sdk":{"actual_intake_receipt_sha256":"3"*64},"workflow":{"reviewed_workflow_raw_sha256":pins["workflow"]["sha256"]},"host":{"private_transport_receipt_sha256":None,"approved_isolation_preflight_sha256":"4"*64},"provider_inputs":[]}
        stage=ss.project_build_compare_stage({"stage":{}},fixture,p[s["slot_key"]])
        need(all(k in stage for k in exp["requiredStageFields"]) and "curlSourceReceiptSha256" not in stage,"STAGE_11")
    passed+=1
    # 13. Exact old #809 recorded prior generation evidence only; never use this as new receipt.
    ids=set()
    for s in rows:
        h=s["historicalGenerationReference"];w=h["workflowRun"];c=h["memberCounts"];dll=h["dllDeltaSummary"]
        need(h["sourcePr"]==809 and h["slot"]==s["slot_key"] and h["sequence"]==s["sequence"] and h["formalBindingCount"]==0 and h["comparatorExitCode"]==2 and h["classification"]=="DLL_ONLY_BYTE_DIFF_ALL_NON_DLL_IDENTICAL" and c["candidateInstallMembers"]==12 and c["unchangedInstallMembers"]==11 and c["changedInstallMembers"]==1 and c["addedInstallMembers"]==c["missingInstallMembers"]==0 and dll["path"]=="lib/roaringbitmap.dll" and dll["candidateSha256"]!=dll["retainedSha256"] and h["loadedModuleWitness"]=="NOT_ESTABLISHED_BY_THIS_COMPARATOR" and w["runHeadSha"]!="98b2e6a9a3823ce136765a99dd03ec967a0fff8e","HISTORICAL_GENERATION_ONLY")
        ids.add((w["runId"],w["artifactId"]))
    need(len(ids)==5,"OLD_PRODUCER_FIVE_UNIQUE")
    passed+=1
    # 14. Existing #926 artifact split and priority wrapper output route still wired.
    att=(root/pins["attestedWorkflow"]["path"]).read_text();wrapper=(root/"scripts/final-private-prep/single-slot-final.py").read_text()
    need("single-slot-final-readback-" in att and "single-slot-final-package-" in att and "readback.json" in att and "unsigned-inner.zip" in att and exp["generationObservationField"] in wrapper and exp["buildObservationField"] in wrapper and "installedMemberCount" in wrapper and callable(b.compare_roaring),"EXISTING_OUTPUT_ROUTE")
    passed+=1
    print(f"NOTICE_ROARING_PG15_19_CANDIDATE_930_READY_PASS={passed}/14 (exact_shared=10/10, recipes=296, roaring=5/5, notice_delta=10/10, actual_dispatch=0, formal=0)")
    return 0
if __name__=="__main__":raise SystemExit(main())
