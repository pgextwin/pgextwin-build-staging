#!/usr/bin/env python3
"""Offline cross-package Windows install-map alias regression.

Reuse the exact already reviewed producer/runtime fixture constructors and
actual retained historical provider ZIP/readback bytes. All final-shaped
observations and amended packages are synthetic in RAM, never actual approvals,
host observations, final binding, or operation. No writes or network.
"""
import argparse, ast, copy, hashlib, io, json, pathlib, time, types, zipfile

PARENT="9876c7e2dab7fc1ae62ec8050a33d4cde05b073a"
LEGACY="620c8486e2f4c79c92a9d38ae86f625d8fb467a3"
T618="3ba0a39244065d01d62e0839442b6970abb93379"
T632="00625ea4fcc792ed0725009402a465338376eab0"
CRON="pg_cron|15"; OWN="pgfr_record|15"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name+".py","exec"),m.__dict__);return m
def member_map(pcmp,raw):
    return {n:v for n,v in pcmp.closed_roster(raw,allow_dirs=True).items() if pcmp.INSTALL.fullmatch(n)}
def read_member(raw,n):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:return z.read(n)
def append_member(t,raw,name,data):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert name not in z.namelist()
        return t.archive([(n,z.read(n)) for n in z.namelist()]+[(name,data)])
def wire_map(m):
    return {n:{"bytes":v[0],"sha256":v[1]} for n,v in m.items()}

def run(parent,new,legacy,public,fixture618,fixture632,actual):
    assert blob(parent)==PARENT and blob(legacy)==LEGACY
    assert blob(fixture618)==T618 and blob(fixture632)==T632
    old=module("parent636",parent);fix=module("corrected",new)
    prior629=module("prior629",legacy)
    t=module("fixture618",fixture618);rt=module("fixture632",fixture632)
    c=old.contract_bytes({k:public[k] for k in old.PIN})
    fx=fix.contract_bytes({k:public[k] for k in fix.PIN})
    assert c[-1]==fx[-1] and len(c[-1])==28
    pcmp,comp,bridge,host,providers,consumers,sdk,hist,edges=c
    builder=old.corrected_producer_module(public[old.CORRECTED_PRODUCER_NAME])
    # Load the actual independently pinned #622 builder helper bytes, not a
    # mock result, but without any caller-supplied filesystem changes.
    original=builder.pinned
    try:
        builder.pinned=lambda path,name:builder.verify_pinned_bytes(public[name],name)
        bc=builder.load_contract(pathlib.Path("/offline-reviewed"))
    finally:builder.pinned=original
    rows={r["slot_key"]:r for r in bc[3]["actions"]}
    base=rt.case_fixture(old.__dict__,c,builder,bc,t,actual)
    retained=base["packages"]
    def build_case(key,run_id,artifact_id,pkg,dep=None):
        case=t.make_case(builder,bc,rows[key],pkg[key],int(time.time()))
        frame=json.loads(case["frame_raw"]);ap=json.loads(case["approval_raw"])
        sr=json.loads(case["sdk_raw"]);sr.update(executedOriginal=False,actualRuntimeBound=False)
        sspec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:15")
        sr["actual"].update(selectedMemberCount=sspec["selectedMemberCount"],
            selectedMemberRosterSha256=sdk["15"]["member_roster_sha256"])
        case["sdk_raw"]=t.raw(sr);sdsha=sha(case["sdk_raw"]);frame["sdk"]["actual_intake_receipt_sha256"]=sdsha
        obs={};deps={}
        if dep:
            k,pr,ar=dep;raw=pkg[k];roster=member_map(pcmp,raw)
            ob={"innerSha256":sha(raw),"installRosterSha256":builder.canon(roster),
                "producerReadbackSha256":sha(pr),"trueProducerApprovalRehash":sha(ar)}
            frame["provider_inputs"]=[{"provider_slot_key":k,"actual_final_inner_sha256":ob["innerSha256"],
                "actual_final_install_roster_sha256":ob["installRosterSha256"],"producer_readback_sha256":ob["producerReadbackSha256"],
                "true_producer_approval_rehash":ob["trueProducerApprovalRehash"],"privately_preserved":True,"producer_normal_cleanup":True}]
            obs[k]=ob;deps[k]=(raw,pr,ar)
        case["provider_inputs"]=deps;case["frame_raw"]=t.raw(frame);fsha=sha(case["frame_raw"])
        ap["candidate_input_manifest_sha256"]=fsha;case["approval_raw"]=t.raw(ap);ash=sha(case["approval_raw"])
        case["genuine_approval_sha"]=ash;case["record"].update(run=str(run_id),artifactId=str(artifact_id))
        def update(d):
            d["run"]=str(run_id);st=d["stage"];p=st["preflight"]
            st["candidateInputManifestSha256"]=fsha;st["sdkIntakeReceiptSha256"]=sdsha;st["providerInputs"]=obs
            p["approvalRecordSha256"]=ash
            p["sdkPreflight"]=f"v1:{frame['scope']}:{frame['workflow']['head']}:{ap['recorded_epoch']}:{ash}:{frame['sdk']['sha256']}"
        t.replace_readback(case,update)
        rr=builder.review(bc,**case)
        with zipfile.ZipFile(io.BytesIO(case["outer"])) as z:pr=z.read("readback.json")
        assert rr["readbackSha256"]==sha(pr)
        return case,pr
    def fixtures(pkg,ids,extra=None,drop=None):
        a,apr=build_case(CRON,*ids[0],pkg)
        b,bpr=build_case(OWN,*ids[1],pkg,dep=(CRON,apr,a["approval_raw"]))
        x=copy.deepcopy(base);x["packages"]=dict(pkg)
        actual_rosters={k:member_map(pcmp,v) for k,v in pkg.items()}
        for k,bb,pr in [(CRON,a,apr),(OWN,b,bpr)]:
            p=x["pmap"][k];p.update(inner=sha(pkg[k]),roster=builder.canon(actual_rosters[k]),
                producerReadback=sha(pr),producerApproval=bb["genuine_approval_sha"],sdkReceiptSha256=sha(bb["sdk_raw"]))
        frame=x["frame"];frame["sdk"]["actual_intake_receipt_sha256"]=sha(a["sdk_raw"])
        own=x["pmap"][OWN];provider=x["pmap"][CRON]
        frame["actual_final_package"].update(actual_inner_sha256=own["inner"],actual_install_roster_sha256=own["roster"],
            actual_producer_readback_sha256=own["producerReadback"],true_producer_approval_rehash=own["producerApproval"])
        frame["provider_inputs"][0].update(actual_final_inner_sha256=provider["inner"],actual_final_install_roster_sha256=provider["roster"],
            producer_readback_sha256=provider["producerReadback"],true_producer_approval_rehash=provider["producerApproval"])
        x["sdk"]=a["sdk_raw"];d=x["d"];d["stage"]["packageSha256"]=own["inner"]
        d["stage"]["installedMembers"]=wire_map(actual_rosters[OWN])
        combined={**actual_rosters[CRON],**actual_rosters[OWN]}
        for field in ("installedBefore","installedAfter"):
            d["result"][field]=wire_map(combined)
        if extra:
            for field in extra:d["result"][field]["lib/fixture-extra.dll"]={"bytes":7,"sha256":"a"*64}
        if drop:
            for field in ("installedBefore","installedAfter"):d["result"][field].pop(drop,None)
        d["run"]=str(ids[2][0]);x["recordChanges"]={"run":ids[2][0],"artifactId":ids[2][1]}
        files,inputs,v,frraw,ar,rd=rt.retie(old.__dict__,t,x)
        ps={}
        for k,bb in [(CRON,a),(OWN,b)]:
            label=k+"-";named={n:label+n for n in ("package","frame","approval","record","readback")}
            files.update({named["package"]:bb["package"],named["frame"]:bb["frame_raw"],named["approval"]:bb["approval_raw"],
                named["record"]:t.raw(bb["record"]),named["readback"]:bb["outer"]})
            paths={}
            for n,data in bb["receipt_raws"].items():
                path=label+"receipt-"+n;files[path]=data;paths[n]=path
            ps[k]={"package":named["package"],"producerFrame":named["frame"],"producerApproval":named["approval"],
                "producerRunRecord":named["record"],"producerReadbackZip":named["readback"],
                "genuineApprovalSha256":bb["genuine_approval_sha"],"receiptFiles":paths}
        inputs["providers"]=ps
        return files,inputs
    def review(m,pkg,ids,extra=None,drop=None):
        files,inputs=fixtures(pkg,ids,extra,drop)
        saved=m.read;compread=comp.read
        m.read=lambda p,limit:files[str(p)];comp.read=lambda p,limit:files[str(p)]
        try:
            cb=m.connected_reviewer(c,builder,bc,inputs)
            out=m.final_review(c,inputs,cb)
            val=out["consumerReceipts"][OWN]
            return {"edges":out["actualFinalReviewableEdges"],"status":val["status"],"reason":val.get("reason"),
                    "provider":{k:out["providerInputs"][k]["status"] for k in (CRON,OWN)},
                    "formal":out["formalBindingCount"]}
        finally:m.read=saved;comp.read=compread
    ids=[("101","201"),("102","202"),("103","203")]
    counts={};cases={};results={}
    def check(group,label,ok):
        assert ok,(group,label);counts[group]=counts.get(group,0)+1;cases.setdefault(group,[]).append(label)
    def pair(pkg,chosen=ids,extra=None,drop=None):
        return review(old,pkg,chosen,extra,drop),review(fix,pkg,chosen,extra,drop)
    variants={}
    def copied(target,source,source_path,alias):
        p=dict(retained);p[target]=append_member(t,p[target],alias,read_member(p[source],source_path));return p
    variants["own DLL alias of central provider"]=copied(OWN,CRON,"lib/pg_cron.dll","lib/PG_CRON.dll")
    variants["own control alias of central provider"]=copied(OWN,CRON,"share/extension/pg_cron.control","share/extension/PG_CRON.control")
    variants["provider control alias of own package"]=copied(CRON,OWN,"share/extension/pgfr_record.control","share/extension/PGFR_RECORD.control")
    variants["both changed packages invent different spellings of one path"]={
        CRON:append_member(t,retained[CRON],"lib/fixture-common.dll",b"fixture"),
        OWN:append_member(t,retained[OWN],"lib/FIXTURE-COMMON.dll",b"fixture")}
    for label,pkg in variants.items():
        # The aliases occur across two separately valid candidate packages.
        assert all(member_map(pcmp,p) for p in pkg.values())
        a,b=pair(pkg);results[label]={"prior":a,"corrected":b}
        check("oldConnectedAliasReviewable",label,a["edges"]==2 and a["formal"]==0)
        check("correctedConnectedAliasHold",label,b["edges"]==0 and
              b["reason"]=="RUNTIME_INSTALLED_WINDOWS_PATH_ALIAS" and b["formal"]==0)
    a,b=pair(retained)
    check("normalConnectedFixture","separate retained install maps",a==b and b["edges"]==2 and b["formal"]==0)
    p={CRON:append_member(t,retained[CRON],"lib/fixture-provider.dll",b"P"),
       OWN:append_member(t,retained[OWN],"lib/fixture-consumer.dll",b"C")}
    a,b=pair(p);check("normalConnectedFixture","changed but distinct paths",a==b and b["edges"]==2)
    p=copied(OWN,CRON,"lib/pg_cron.dll","lib/pg_cron.dll")
    a,b=pair(p);check("compatibility","identical exact spelling uses existing shared-byte checks",a==b and b["edges"]==2)
    a,b=pair(variants["own DLL alias of central provider"],drop="lib/PG_CRON.dll")
    check("existingIncompleteMapHold","missing candidate runtime alias map",a["edges"]==b["edges"]==0)

    # Exercise the same helper with *two* central providers separately from the
    # full connected consumer fixture, without inventing ordinary-producer
    # standard route evidence. Both provider packages remain valid.
    analy="pgfr_analyze|15"
    d,_=comp.read_receipt(pathlib.Path(actual["consumers"][analy]),hist[analy])
    mixed=copied(OWN,CRON,"share/extension/pg_cron.control","share/extension/PG_CRON.control")
    m={**member_map(pcmp,mixed[CRON]),**member_map(pcmp,mixed[OWN])}
    merged={**wire_map(m),**d["stage"]["installedMembers"]}
    d["result"]["installedBefore"]=copy.deepcopy(merged);d["result"]["installedAfter"]=copy.deepcopy(merged)
    pm={k:{"packagePath":k,"inner":sha(v)} for k,v in mixed.items()}
    def component(mod):
        oldread=mod.read;mod.read=lambda key,limit:mixed[str(key)]
        try:
            mod.require_exact_runtime_installed_paths(c,analy,d,pm,[CRON,OWN]);return "OK"
        except mod.Hold as exc:return str(exc)
        finally:mod.read=oldread
    check("oldMultiProviderComponentAlias","two provider maps",component(old)=="OK")
    check("correctedMultiProviderComponentHold","two provider maps",component(fix)=="RUNTIME_INSTALLED_WINDOWS_PATH_ALIAS")

    # Re-execute #636 connected identity and unmodeled-path cases on exact
    # prior and corrected implementations; these are not new defects.
    conflicts=[[("101","201"),("102","202"),(101,"203")],
      [("101","201"),("102","202"),("103",201)],
      [("101","201"),("101","202"),("103","203")],
      [("101","201"),("102","201"),("103","203")],
      [("101","201"),("102","202"),("102","203")],
      [("101","201"),("102","202"),("103","202")]]
    for i,choice in enumerate(conflicts):
        a,b=pair(retained,choice)
        check("prior636IdentityRefusal",str(i+1),a["edges"]==b["edges"]==0)
    for extra in (["installedBefore","installedAfter"],["installedBefore"],["installedAfter"]):
        a,b=pair(retained,extra=extra)
        check("prior636ExtraPathRefusal","+".join(extra),a["edges"]==b["edges"]==0 and
              b["reason"]=="RUNTIME_INSTALLED_MEMBER_PATH_SET_MISMATCH")
    previous632=rt.run_tests(prior629.__dict__,fix.__dict__,c,builder,bc,t,actual)
    assert previous632["count"]==20 and len(previous632["additionalOrdinaryOwnProducerBoundaryDenials"])==3

    oldh=old.historical_review(c,actual);newh=fix.historical_review(c,actual)
    check("actualHistoricalRegression","actual held provider/runtime readbacks unchanged",
          oldh==newh and oldh["providerOriginalsVerified"]==oldh["consumerReceiptsReviewed"]==12 and
          oldh["actualFinalReviewableEdges"]==oldh["formalBindingCount"]==0)
    matches={}
    for key,h in hist.items():
        receipt,_=comp.read_receipt(pathlib.Path(actual["consumers"][key]),h)
        combined=set(receipt["stage"]["installedMembers"])
        for pk in consumers[key]["central_provider_keys"]:
            combined.update(bridge["actualRetainedProviderInstallMembers"][pk])
        matches[key]=len(combined)==len({n.casefold() for n in combined})
        check("actualHistoricalCombinedPathUniqueness",key,matches[key])
    def ast_functions(source):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    a,b=ast_functions(parent),ast_functions(new)
    check("unchangedContract","only exact combined installed-path review modified",
          set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={"require_exact_runtime_installed_paths"})
    return {"status":"PASS_OFFLINE_COMBINED_WINDOWS_PATH_SCOPE","passed":sum(counts.values()),"counts":counts,
       "cases":cases,"connectedVariants":results,"prior632RuntimeBoundary":previous632,
       "actualHistoricalProviderOriginals":oldh["providerOriginalsVerified"],
       "actualHistoricalProviderMembers":oldh["providerInstallMembersVerified"],
       "actualHistoricalRuntimeReadbacks":oldh["consumerReceiptsReviewed"],
       "actualHistoricalCentralMemberJoins":oldh["centralHistoricalActualMemberJoins"],
       "actualHistoricalSelectedSdkRuntimeObserved":oldh["selectedSdkHistoricalRuntimeObserved"],
       "actualHistoricalSelectedSdkWholeArchiveJoins":oldh["selectedSdkHistoricalWholeArchiveJoins"],
       "actualFinalEdges":0,"formalBindingCount":0,"dispatches":0,"fixtureOnlyFutureObservations":True}
def main():
    p=argparse.ArgumentParser()
    for name in ("prior","corrected","prior629","reviewed-inputs","fixture-618-script","fixture-632-script","historical-files"):
        p.add_argument("--"+name,type=pathlib.Path,required=True)
    a=p.parse_args()
    old=a.prior.read_bytes();base=module("parent",old)
    builder=base.corrected_producer_module((a.reviewed_inputs/base.CORRECTED_PRODUCER_NAME).read_bytes())
    keys=set(base.PIN)|set(builder.PIN)|{base.CORRECTED_PRODUCER_NAME}
    public={key:(a.reviewed_inputs/key).read_bytes() for key in keys}
    print(json.dumps(run(old,a.corrected.read_bytes(),a.prior629.read_bytes(),public,
          a.fixture_618_script.read_bytes(),a.fixture_632_script.read_bytes(),
          json.loads(a.historical_files.read_bytes())),sort_keys=True,indent=2))
if __name__=="__main__":main()
