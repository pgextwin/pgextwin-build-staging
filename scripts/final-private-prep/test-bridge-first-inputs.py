#!/usr/bin/env python3
"""Offline actual candidate source/NOTICE inputs, local Git tree fixture and seq11 route.
No network, actual Chrome or workflow execution; all approval-shaped data synthetic.
"""
import argparse,copy,importlib.util,io,pathlib,tempfile,zipfile
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(n):
    s=importlib.util.spec_from_file_location(n,BASE/(n+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
q=module("seq1-same-run-intake");b=module("bridge-first-inputs");w=module("single-slot-final");t=module("test-first-five-same-run")
def need(ok,n):
    if not ok:raise AssertionError(n)
def reject(fn,n):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError(n)
def main():
    cli=argparse.ArgumentParser();cli.add_argument('--retained-cron-outer',type=pathlib.Path)
    for major in (15,17,18):cli.add_argument('--retained-cron'+str(major)+'-outer',type=pathlib.Path)
    args=cli.parse_args()
    count=0
    p,r,f,a,d,rt=t.fixture(b.CRON)
    f["actual_source_archive_or_checkout_receipt_sha256"]=None
    f["planned_source_descriptor_sha256"]=d
    result=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
    need(result["allow_source_get"] is True and result["allow_winflex_get"] is False and result["allow_prior_artifact"] is False,"exact cron authorization");count+=1
    f2=copy.deepcopy(f);f2["actual_source_archive_or_checkout_receipt_sha256"]=d
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f2,d,a,d),"do not represent planned as actual original");count+=1
    f2=copy.deepcopy(f);del f2["planned_source_descriptor_sha256"]
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f2,d,a,d),"missing plan descriptor");count+=1
    a2=copy.deepcopy(a);a2["allow_pinned_source_get"]=False
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a2,d),"no source grant");count+=1
    a2=copy.deepcopy(a);a2["allow_pinned_winflex_get"]=True
    reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a2,d),"cron no WinFlex");count+=1
    need(q.route(b.RECORD)["sequence"]==20 and q.route(b.RECORD)["needsWinflex"] is False,"record16 precise build-compare candidate");count+=1
    extension_slots=q.plpgsql_helper().SLOTS+q.notice61_helper().SLOTS
    need(q.FIXED_SLOTS==q.FIRST_SLOTS+q.NEXT_SLOTS and len(q.FIXED_SLOTS)==10 and q.SAME_RUN_SLOTS==q.FIXED_SLOTS+b.CRON_SLOTS+b.PARTMAN_SLOTS+b.RECORD_SLOTS+b.ROARING_SLOTS+b.HTTP_SLOTS+b.HINT_SLOTS+b.BIGM_SLOTS+extension_slots and len(set(q.SAME_RUN_SLOTS))==103,"no original slot replacement");count+=1
    plan=w.fixed_plan()
    for slot,total in ((b.CRON,4),(b.RECORD,2)):
        ref=b.planned_reference(ROOT,slot);row=next(r for r in plan["actions"] if r["slot_key"]==slot)
        need(ref["sourceCommit"]==row["candidate_source"]["upstreamCommit"] and ref["candidateManifest"]["sha256"]==row["candidate_source"]["virtualSelectedManifestSha256"] and len(ref["noticeInputRoster"])==total and ref["sourceArchive"] is None and ref["sourceRoster"] is None and ref["actualGitCheckoutVerified"] is False,"actual fixed candidate planned source");count+=1
        bad=copy.deepcopy(ref);bad["actualGitCheckoutVerified"]=True
        reject(lambda:b.source_reference(ROOT,bad,slot),"false prior checkout");count+=1
    with tempfile.TemporaryDirectory() as td:
        g=pathlib.Path(td);q.git(g,"init","--quiet")
        (g/"a.txt").write_bytes(b"fixed\n");(g/"dir").mkdir();(g/"dir"/"b.txt").write_bytes(b"other\0\n")
        q.git(g,"add","--","a.txt","dir/b.txt")
        q.git(g,"-c","user.name=fixture","-c","user.email=fixture@example.invalid","commit","--quiet","-m","fixture")
        commit=q.git(g,"rev-parse","HEAD").strip().decode()
        _,roster=b.verify_git_tree(g,commit,q.git)
        need(set(roster)=={"a.txt","dir/b.txt"} and roster["a.txt"]["sha256"]==b.sha(b"fixed\n"),"actual Git fixture tree bytes");count+=1
        (g/"a.txt").write_bytes(b"changed\n");reject(lambda:b.verify_git_tree(g,commit,q.git),"changed raw source");count+=1
    if args.retained_cron_outer:
        # Historical package is used as a test payload only, never as an
        # actual new producer. The surrounding success/approval is synthetic.
        old=args.retained_cron_outer.read_bytes()
        with zipfile.ZipFile(io.BytesIO(old)) as z:
            inner=z.read("pg_cron-v1.6.8-pg16-windows-x64.zip")
        comp=b.compare_cron(ROOT,inner)
        need(comp["sameProviderInstallBytesOnly"] is True and comp["actualInstallMemberCount"]==10,"actual historical comparator 10/10");count+=1
        p,r,f,a,d,rt=t.fixture(b.CRON)
        f["planned_source_descriptor_sha256"]=d;f["actual_source_archive_or_checkout_receipt_sha256"]=None
        fr=b.canon(f);a["candidate_input_manifest_sha256"]=b.sha(fr);ar=b.canon(a)
        rb={"repo":"pgextwin/private-prep","ref":f["workflow"]["ref"],"commit":f["workflow"]["head"],"run":"12345","attempt":1,"slot":b.CRON,
           "mode":"BUILD_COMPARE","schema":"pgextwin.final-private-build-readback/v1","scope":f["scope"],"formalBindingCount":0,
           "workspaceRemoved":True,"driverWorkspaceRemoved":True,"taskRemoved":True,"egressRulesRemoved":True,
           "result":{"status":"BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY","runtimeExecuted":False,"buildExit":0,"normalServerStopOrNotStarted":True,"cleanupSafe":True},
           "stage":{"candidateInputManifestSha256":b.sha(fr),"effectiveRecipeSha256":f["effective_recipe_sha256"],"sdkSha256":b.SDK_SHA,
             "packageSha256":b.sha(inner),"packageBytes":len(inner),"installedMemberRosterSha256":comp["actualInstallRosterSha256"],
             "preflight":{"approvalRecordSha256":b.sha(ar),"issuedEpoch":a["recorded_epoch"]}},
           "sameRunInputs":{"actualSourceCheckoutReceipt":{"actualGitCheckoutVerified":True,"actualCommit":b.PINS[b.CRON]["source_commit"],"plannedSourceReferenceSha256":d}},
           "providerBuildComparison":comp}
        rr=b.canon(rb);buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rr)
        outer=buf.getvalue()
        loc={"repository":"pgextwin/private-prep","slot":b.CRON,"ref":rb["ref"],"attempt":1,"status":"completed","conclusion":"success",
             "head":rb["commit"],"run":12345,"artifactId":123,"outerBytes":len(outer),"outerSha256":b.sha(outer),"readbackSha256":b.sha(rr)}
        obs=b.provider_reference(ROOT,outer,loc,fr,ar,b.sha(ar))
        need(obs["provider_runtime_certified"] is False and obs["actualFinalBridgeBinding"] is False and obs["provider_install_member_count"]==10,"synthetic new-shaped provider descriptor remains non-runtime");count+=1
        wrong=dict(loc,outerBytes=len(old),outerSha256=b.sha(old))
        reject(lambda:b.provider_reference(ROOT,old,wrong,fr,ar,b.sha(ar)),"historical outer cannot be actual provider");count+=1
        reject(lambda:b.provider_reference(ROOT,outer,dict(loc,run=12346),fr,ar,b.sha(ar)),"wrong producer run");count+=1
        reject(lambda:b.provider_reference(ROOT,outer,loc,fr,ar,"0"*64),"wrong true approval");count+=1
        ca={"slot_key":b.RECORD,"allow_pinned_provider_artifact_get":True,"provider_repository":obs["provider_repository"],"provider_run":obs["provider_run"],"provider_artifact_id":obs["provider_artifact_id"],"provider_head":obs["provider_head"],"provider_outer_bytes":obs["provider_outer_bytes"],"provider_outer_sha256":obs["provider_outer_sha256"],"provider_input_sha256":b.sha(b.canon(obs)+b"\n"),"private_diagnostic_output_only":True,"no_formal_actions":True}
        need(b.approved_provider_get(ca,obs) and b.provider_api_paths(obs)==("/repos/pgextwin/private-prep/actions/artifacts/123","/repos/pgextwin/private-prep/actions/artifacts/123/zip"),"exact provider permission/paths");count+=1
        need(not b.approved_provider_get(dict(ca,provider_artifact_id=124),obs),"different artifact not approved");count+=1
        need(not b.approved_provider_get(dict(ca,allow_pinned_provider_artifact_get=False),obs),"no artifact grant");count+=1
        reject(lambda:b.provider_api_paths(dict(obs,provider_repository="other/repo")),"different repo");count+=1
        b.verify_provider_descriptor_inputs(obs,fr,ar);count+=1
        reject(lambda:b.verify_provider_descriptor_inputs(obs,fr,b"{}"),"wrong raw producer approval");count+=1
        pr,rr,ff,aa,dg,rt=t.fixture(b.RECORD)
        rr["selected_SDK_edge"]=True;rr["sdk_expected"].update(selectedPgfrMemberCount=14,selectedPgfrMemberRosterSha256=b.SELECTED_SDK["rosterSha256"]);rr["depends_on_provider_slots"]=[b.CRON]
        ff["actual_source_archive_or_checkout_receipt_sha256"]=None;ff["planned_source_descriptor_sha256"]=dg
        ff["sdk"].update(selected_member_count=14,selected_member_roster_sha256=b.SELECTED_SDK["rosterSha256"])
        ff["provider_inputs"]=[obs];ff["actual_provider_descriptor_sha256"]=b.sha(b.canon(obs)+b"\n");aa.update(ca)
        values=w.validate_single_slot_frame(pr,rr,"BUILD_COMPARE",ff,dg,aa,dg)["input_values"]
        need(values["allow_prior_artifact"] and values["allow_source_get"] and not values["allow_runtime_witness"] and not values["allow_winflex_get"],"exact record build-only permission");count+=1
        reject(lambda:w.validate_single_slot_frame(pr,rr,"BUILD_COMPARE",ff,dg,dict(aa,allow_pinned_provider_artifact_get=False),dg),"missing record provider grant");count+=1
        reject(lambda:w.validate_single_slot_frame(pr,rr,"BUILD_COMPARE",ff,dg,dict(aa,provider_artifact_id=124),dg),"wrong provider id");count+=1
        with tempfile.TemporaryDirectory() as sd:
            pg=pathlib.Path(sd);(pg/"lib").mkdir();(pg/"share/extension").mkdir(parents=True)
            observed=b.install_cron_owned(ROOT,pg,inner,obs)
            need(len(observed)==10 and b.current_install_map(pg,observed)==observed,"actual historical bytes staged in isolated synthetic SDK directories");count+=1
            reject(lambda:b.install_cron_owned(ROOT,pg,inner,obs),"no overwriting existing SDK paths");count+=1
    print(f"{count}/{count} bridge-first planned-input / exact candidate data / local Git fixture checks; no actual GET, approval, build or dispatch")
    n=0
    for sequence,slot in enumerate(b.CRON_SLOTS[1:],12):
        p,r,f,a,d,rt=t.fixture(slot);row=next(x for x in plan["actions"] if x["slot_key"]==slot)
        f["actual_source_archive_or_checkout_receipt_sha256"]=None;f["planned_source_descriptor_sha256"]=d
        need(rt["sequence"]==row["sequence"]==sequence and rt["sdk_sha256"]==row["sdk_expected"]["sha256"] and rt["source_commit"]==row["candidate_source"]["upstreamCommit"],"next cron exact #592 slot/pin");n+=1
        ref=b.planned_reference(ROOT,slot)
        need(ref["slot"]==slot and ref["candidateManifest"]["sha256"]==row["candidate_source"]["virtualSelectedManifestSha256"] and len(ref["noticeInputRoster"])==4 and ref["sourceArchive"] is None and ref["actualGitCheckoutVerified"] is False,"next cron actual candidate planned notice inputs");n+=1
        reject(lambda:b.source_reference(ROOT,b.planned_reference(ROOT,b.CRON),slot),"cross major planned descriptor");n+=1
        v=w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,a,d)["input_values"]
        need(v["allow_source_get"] is True and v["allow_winflex_get"] is False and v["allow_prior_artifact"] is False and v["allow_runtime_witness"] is False and q.fields_for(slot)==q.fields_for(b.CRON),"next cron exact build-only permissions");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,source_intake_mode=b.route(b.CRON)["mode"]),d),"cron16 approval cannot cover next slot");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,sdk_sha256=b.SDK_SHA),d),"wrong-major SDK grant");n+=1
        reject(lambda:w.validate_single_slot_frame(p,r,"BUILD_COMPARE",f,d,dict(a,allow_pinned_source_get=False),d),"actual per-slot source grant required");n+=1
        old=getattr(args,"retained_cron"+str(rt["major"])+"_outer")
        if old:
            comparator,data=b.bridge_comparator(ROOT)
            spec=next(x for x in data["retainedBridgeLock"]["providers"] if x["provider_slot_key"]==slot)
            verified,inner=comparator.provider_old(old.read_bytes(),spec)
            comp=b.compare_cron(ROOT,inner,slot)
            need(verified["provider_slot_key"]==comp["provider_slot_key"]==slot and comp["sameProviderInstallBytesOnly"] is True and comp["actualInstallMemberCount"]==10,"actual same-major retained comparator ten members");n+=1
            other=b.compare_cron(ROOT,inner,b.CRON)
            need(other["provider_slot_key"]==b.CRON and other["sameProviderInstallBytesOnly"] is False,"no cross-major same-package claim");n+=1
    reject(lambda:b.route("pg_cron|19"),"not a priority cron build route");n+=1
    need(q.route("pg_cron|19")==q.notice61_helper().route("pg_cron|19"),"PG19 belongs to NOTICE only");n+=1
    reject(lambda:q.route("pg_cron|20"),"undeclared major");n+=1
    reject(lambda:b.compare_cron(ROOT,b"",b.RECORD),"not another provider comparator");n+=1
    print(f"{n}/{n} next-three cron exact #592 same-run / retained provider comparison checks; no actual GET, approval, build or dispatch")
if __name__=="__main__":main()
