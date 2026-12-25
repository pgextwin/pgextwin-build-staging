#!/usr/bin/env python3
"""Reproduce #632 batch identity and installed-member counterexamples offline.

Frozen #628 NOTICE and #632 bridge algorithms, actual retained #590 ZIPs and
#598 readbacks only. New observations, final-shaped packages, sidecars and
approvals are explicitly fixtures in memory. No actual admission or writes.
"""
import argparse, copy, hashlib, io, json, pathlib, types, time, zipfile

def mod(name,code):
    m=types.ModuleType(name)
    exec(compile(code,name+".py","exec"),m.__dict__)
    return m

def pinned(path,wanted):
    raw=path.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==wanted, "wrong frozen input"
    return raw

p=argparse.ArgumentParser(description=__doc__)
for name in ("old-script","fixed-script","reviewed-inputs","fixture-618-script",
             "runtime-fixture-script","historical-files","notice-script","notice-fixture-script",
             "notice-input-lock","notice-reference-index","notice-baseline-manifest",
             "notice-selected-manifest","notice-source-dir"):
    p.add_argument("--"+name,required=True,type=pathlib.Path)
q=p.parse_args()
old=mod("old632",pinned(q.old_script,"353eeb9c7ba4a81243067aa108f0991981cfd9fc"))
fixed=mod("fixed632",q.fixed_script.read_bytes())
c=old.contract(q.reviewed_inputs)
builder=old.corrected_producer_module(old.read(q.reviewed_inputs/old.CORRECTED_PRODUCER_NAME,old.MAX_JSON))
bc=builder.load_contract(q.reviewed_inputs)
t=old.module("fixture618",pinned(q.fixture_618_script,"3ba0a39244065d01d62e0839442b6970abb93379"))
rt=mod("fixture632",pinned(q.runtime_fixture_script,"00625ea4fcc792ed0725009402a465338376eab0"))
notice=mod("notice628",pinned(q.notice_script,"1b36e58218123a6e2a2ff12d59c21809813b4887"))
nt=mod("notice_fixture",pinned(q.notice_fixture_script,"3dec7a8514da08cd6072ab0394b44a30a968b0f3"))
ns=q.notice_input_lock.read_bytes();nrbytes=q.notice_reference_index.read_bytes()
notice_spec=notice.parse_json_bytes(ns)
notice_index,fixture=notice.reviewed_reference(notice_spec,ns,nrbytes,None)
assert len(notice_index)==83 and not fixture
actual=old.parse(old.read(q.historical_files,old.MAX_JSON))
pcmp,comp,bridge,host,providers,consumers,sdk,hist,g=c
now=int(time.time())
rows={x["slot_key"]:x for x in bc[3]["actions"]}
slot="pgfr_record|15";cron="pg_cron|15"
base=rt.case_fixture(old.__dict__,c,builder,bc,t,actual)
pkg=base["packages"]
def build_case(key,run,artifact,dep=None,package=None):
    case=t.make_case(builder,bc,rows[key],package if package is not None else pkg[key],now)
    f=json.loads(case["frame_raw"]);a=json.loads(case["approval_raw"])
    sr=json.loads(case["sdk_raw"]);sr.update(executedOriginal=False,actualRuntimeBound=False)
    sspec=next(x for x in host["hostOriginalSpecs"] if x["key"]=="sdk:15")
    sr["actual"].update(selectedMemberCount=sspec["selectedMemberCount"],selectedMemberRosterSha256=sdk["15"]["member_roster_sha256"])
    case["sdk_raw"]=t.raw(sr);sdsha=builder.sha(case["sdk_raw"]);f["sdk"]["actual_intake_receipt_sha256"]=sdsha
    obs={};deps={}
    if dep:
        k,pr,ar=dep
        depraw=pkg[k];facts=pcmp.closed_roster(depraw,allow_dirs=True)
        ins={n:v for n,v in facts.items() if pcmp.INSTALL.fullmatch(n)}
        ob={"innerSha256":builder.sha(depraw),"installRosterSha256":builder.canon(ins),
            "producerReadbackSha256":builder.sha(pr),"trueProducerApprovalRehash":builder.sha(ar)}
        f["provider_inputs"]=[{"provider_slot_key":k,"actual_final_inner_sha256":ob["innerSha256"],
          "actual_final_install_roster_sha256":ob["installRosterSha256"],"producer_readback_sha256":ob["producerReadbackSha256"],
          "true_producer_approval_rehash":ob["trueProducerApprovalRehash"],"privately_preserved":True,"producer_normal_cleanup":True}]
        obs[k]=ob;deps[k]=(depraw,pr,ar)
    case["provider_inputs"]=deps
    case["frame_raw"]=t.raw(f);fsha=builder.sha(case["frame_raw"])
    a["candidate_input_manifest_sha256"]=fsha;case["approval_raw"]=t.raw(a);ash=builder.sha(case["approval_raw"])
    case["genuine_approval_sha"]=ash
    case["record"].update(run=str(run),artifactId=str(artifact))
    def update(d):
        d["run"]=str(run)
        s=d["stage"];p=s["preflight"];s["candidateInputManifestSha256"]=fsha;s["sdkIntakeReceiptSha256"]=sdsha;s["providerInputs"]=obs
        p["approvalRecordSha256"]=ash
        p["sdkPreflight"]=f"v1:{f['scope']}:{f['workflow']['head']}:{a['recorded_epoch']}:{ash}:{f['sdk']['sha256']}"
    t.replace_readback(case,update)
    rr=builder.review(bc,**case)
    with zipfile.ZipFile(io.BytesIO(case["outer"])) as z:pr=z.read("readback.json")
    assert rr["readbackSha256"]==builder.sha(pr)
    return case,pr
def fixtures(ids,extra_map=None):
    # First two provider build observations are independently verified by #622.
    a,apr=build_case(cron,*ids[0])
    b,bpr=build_case(slot,*ids[1],dep=(cron,apr,a["approval_raw"]))
    case=copy.deepcopy(base);pmap=case["pmap"]
    for k,bb,pr in [(cron,a,apr),(slot,b,bpr)]:
        p=pmap[k];p.update(producerReadback=builder.sha(pr),producerApproval=bb["genuine_approval_sha"],
            sdkReceiptSha256=builder.sha(bb["sdk_raw"]))
    f=case["frame"];f["sdk"]["actual_intake_receipt_sha256"]=builder.sha(a["sdk_raw"])
    f["actual_final_package"].update(actual_producer_readback_sha256=pmap[slot]["producerReadback"],
      true_producer_approval_rehash=pmap[slot]["producerApproval"])
    f["provider_inputs"][0].update(producer_readback_sha256=pmap[cron]["producerReadback"],
      true_producer_approval_rehash=pmap[cron]["producerApproval"])
    case["sdk"]=a["sdk_raw"]
    if extra_map:
        for field in extra_map:
            case["d"]["result"][field]["lib/fixture-extra.dll"]={"bytes":7,"sha256":"a"*64}
    case["d"]["run"]=str(ids[2][0])
    case["recordChanges"]={"run":ids[2][0],"artifactId":ids[2][1]}
    files,inputs,v,frraw,ar,d=rt.retie(old.__dict__,t,case)
    ps={}
    for k,bb in [(cron,a),(slot,b)]:
        label=k+"-"
        named={n:label+n for n in ("package","frame","approval","record","readback")}
        files.update({named["package"]:bb["package"],named["frame"]:bb["frame_raw"],named["approval"]:bb["approval_raw"],
            named["record"]:t.raw(bb["record"]),named["readback"]:bb["outer"]})
        receipt_paths={}
        for n,data in bb["receipt_raws"].items():
            path=label+"receipt-"+n;files[path]=data;receipt_paths[n]=path
        ps[k]={"package":named["package"],"producerFrame":named["frame"],"producerApproval":named["approval"],
          "producerRunRecord":named["record"],"producerReadbackZip":named["readback"],
          "genuineApprovalSha256":bb["genuine_approval_sha"],"receiptFiles":receipt_paths}
    inputs["providers"]=ps
    return files,inputs
def review(m,ids,extra_map=None,swap_cron_package=None):
    files,inputs=fixtures(ids,extra_map)
    if swap_cron_package is not None:files[inputs["providers"][cron]["package"]]=swap_cron_package
    saved=m.read;compread=comp.read;m.read=lambda p,limit:files[str(p)];comp.read=lambda p,limit:files[str(p)]
    try:
        cb=m.connected_reviewer(c,builder,bc,inputs)
        out=m.final_review(c,inputs,cb)
        return {"edges":out["actualFinalReviewableEdges"],"provider":{k:out["providerInputs"][k]["status"] for k in (cron,slot)},
          "consumer":out["consumerReceipts"][slot]["status"],"reason":out["consumerReceipts"][slot].get("reason"),
          "providerReasons":{k:out["providerInputs"][k].get("reason") for k in (cron,slot)},
          "formal":out["formalBindingCount"]}
    finally:m.read=saved;comp.read=compread
ids=[("101","201"),("102","202"),("103","203")]
cases={"separate_producer_and_runtime":ids,
      "producer_and_runtime_run_reuse":[("101","201"),("102","202"),(101,"203")],
      "producer_and_runtime_artifact_reuse":[("101","201"),("102","202"),("103",201)],
      "provider_run_reuse":[("101","201"),("101","202"),("103","203")],
      "provider_artifact_reuse":[("101","201"),("102","201"),("103","203")],
      "record_build_and_own_runtime_run_reuse":[("101","201"),("102","202"),("102","203")],
      "record_build_and_own_runtime_artifact_reuse":[("101","201"),("102","202"),("103","202")]}
old_results={k:review(old,v) for k,v in cases.items()}
assert old_results["separate_producer_and_runtime"]["edges"]==2
assert all(x["edges"]==2 and x["formal"]==0 for x in old_results.values())
extra_cases={"extra_member_before_after":["installedBefore","installedAfter"],"extra_member_before_only":["installedBefore"],"extra_member_after_only":["installedAfter"]}
old_extra={k:review(old,ids,v) for k,v in extra_cases.items()}
assert all(x["edges"]==2 and x["formal"]==0 for x in old_extra.values())
# Actual existing historical map boundary inspection; report counts only.
hist_maps={}
for key,h in hist.items():
    d,_=comp.read_receipt(pathlib.Path(actual["consumers"][key]),h)
    before=comp.norm(d["result"]["installedBefore"]);after=comp.norm(d["result"]["installedAfter"]);own=comp.norm(d["stage"]["installedMembers"])
    expected=dict(own);cs=consumers[key]
    for pk in cs["central_provider_keys"]:expected.update(bridge["actualRetainedProviderInstallMembers"][pk])
    hist_maps[key]={"before":len(before),"after":len(after),"own_and_provider_expected":len(expected),
      "before_extra":len(set(before)-set(expected)),"after_extra":len(set(after)-set(expected)),
      "before_missing":len(set(expected)-set(before)),"after_missing":len(set(expected)-set(after))}
assert len(hist_maps)==12 and all(v["before_extra"]==v["after_extra"]==0 for v in hist_maps.values())
assert all(v["before_missing"]==v["after_missing"]==0 for k,v in hist_maps.items() if k.startswith("pgfr_"))
# Exact #628 local pg_cron slice, actual retained #590 provider bytes,
# and synthetic reassembled candidates: not an actual producer/receipt.
ng=copy.deepcopy(next(g for g in notice_spec["groups"] if g["extension"]=="pg_cron"));ng["majors"]=[15]
nr=[notice_index[cron]]
spec={"groups":[ng]}
raw_old=pkg[cron];members=notice.read_zip_entries(raw_old)
delta={s["destination"]:(q.notice_source_dir/("pg_cron__"+s["destination"].replace("/","__"))).read_bytes() for s in ng["sources"] if 15 in s["majors"]}
overlap=set(notice_index)&(set(providers)|set(consumers))
assert overlap=={"pg_cron|15","pg_cron|16","pg_cron|17","pg_cron|18"}
notice.Path=nt.VPath
root=nt.VPath("/virtual");nt.VPath.files={};nt.VPath.dirs={"/virtual"}
dirs=[root/x for x in ("base","sel","src","zip","retained")]
for p in dirs:p.mkdir()
B,S,D,Z,R=dirs
(B/"pg_cron.json").write_bytes(q.notice_baseline_manifest.read_bytes());(S/"pg_cron.json").write_bytes(q.notice_selected_manifest.read_bytes())
for n,v in delta.items():(D/("pg_cron__"+n.replace("/","__"))).write_bytes(v)
# Re-read pinned selected manifest and source byte identities; use official
# #617 reference digest, not the #590 old archive as #617 release.
name="pg_cron-pg15.zip";zp=Z/name;sh=Z/(name+".sha256");sp=Z/"pg_cron-pg15.spdx.json"
def sidecar(raw):
    h=notice.sha256_bytes(raw);doc={"spdxVersion":"SPDX-2.3","dataLicense":"CC0-1.0","SPDXID":"SPDXRef-DOCUMENT",
        "documentNamespace":"urn:fixture:notice","creationInfo":{"creators":["Tool: syft-1.54.1"]},
        "documentDescribes":["SPDXRef-fixture"],"packages":[{"SPDXID":"SPDXRef-fixture","name":"pg_cron-pg15",
         "versionInfo":"1.6.8","supplier":"Organization: pgextwin","checksums":[{"algorithm":"SHA256","checksumValue":h}]}]}
    sh.write_text(h+"  "+name+"\n");sp.write_bytes(t.raw(doc))
def ncheck(raw,side_raw=None,ref=None,retained=False):
    zp.write_bytes(raw);sidecar(raw if side_raw is None else side_raw)
    su,rr=notice.verify_all_slots(spec,B,S,D,Z,mode="final-closure",fixture_reference=nr if ref is None else ref,retained_zip_dir=R if retained else None)
    assert su["governance"]["fixtureOnly"] and su["counts"]["finalProductionZipClosedSlots"]==0 and notice.exit_for("final-closure",su["governance"]["status"])==2
    return {"component":su["counts"]["finalNoticeComponentMatchedSlots"],"final":su["counts"]["finalProductionZipClosedSlots"],
      "fixture":su["governance"]["fixtureOnly"],"exit":notice.exit_for("final-closure",su["governance"]["status"]),
      "proof":rr[0]["closureProof"]["unchangedByteProof"]["state"],"zipSha256":rr[0]["zip"]["outer"]["sha256"]}
restored=notice.make_deterministic_zip({**members,**delta})
installkey=next(k for k in members if k.startswith("lib/") and k.endswith(".dll"))
mutated=notice.make_deterministic_zip({**members,**delta,installkey:members[installkey]+b"fixture-mismatch"})
nres={"actual_590_retained_package_against_617":ncheck(raw_old),"notice_repacked":ncheck(restored),
      "same_notice_changed_install_bytes":ncheck(mutated),
      "wrong_package_sidecars":ncheck(restored,mutated)}
fnr=copy.deepcopy(nr);fnr[0]["zip"]["outer"]=notice.desc_bytes(raw_old)
(R/name).write_bytes(raw_old)
removed=notice.make_deterministic_zip({k:v for k,v in members.items() if k not in delta})
fixture_cases={"same_notice_deltas":ncheck(restored,ref=fnr,retained=True),"different_package_same_notices":ncheck(mutated,ref=fnr,retained=True),"wrong_package_true_sidecar":ncheck(restored,mutated,ref=fnr,retained=True),"retained_590_package":ncheck(raw_old,ref=fnr,retained=True),"missing_deltas":ncheck(removed,ref=fnr,retained=True)}
# #590 provider original differs from the exact #617 public release:
# retain this real distinction; do not manufacture an official old reference.
assert notice.desc_bytes(raw_old)!=nr[0]["zip"]["outer"]
assert sum(members.get(k)==v for k,v in delta.items())==3
assert all(x["final"]==0 and x["exit"]==2 for x in nres.values())
assert nres["wrong_package_sidecars"]["component"]==0
assert fixture_cases["same_notice_deltas"]["component"]==1
assert fixture_cases["different_package_same_notices"]["component"]==1
assert fixture_cases["wrong_package_true_sidecar"]["component"]==0
assert fixture_cases["missing_deltas"]["component"]==0
def mixed(m):
    return {"bridge_swap_package":review(m,ids,swap_cron_package=mutated),
            "bridge_swap_repacked_same_members":review(m,ids,swap_cron_package=restored),
            "bridge_own_original":review(m,ids)}
old_mixed=mixed(old);fixed_mixed=mixed(fixed)
for vv in (old_mixed,fixed_mixed):
    assert vv["bridge_swap_package"]["edges"]==vv["bridge_swap_repacked_same_members"]["edges"]==0
    assert vv["bridge_own_original"]["edges"]==2
fixed_results={k:review(fixed,v) for k,v in cases.items()}
assert fixed_results["separate_producer_and_runtime"]["edges"]==2
assert all(x["edges"]==0 and x["formal"]==0 for k,x in fixed_results.items() if k!="separate_producer_and_runtime")
fixed_extra={k:review(fixed,ids,v) for k,v in extra_cases.items()}
assert all(x["edges"]==0 and x["reason"]=="RUNTIME_INSTALLED_MEMBER_PATH_SET_MISMATCH" for x in fixed_extra.values())
notice.tempfile=types.SimpleNamespace(TemporaryDirectory=nt.VT)
prior_notice=notice.run_self_test()
assert prior_notice["selfTest"]=="PASS" and len(prior_notice["componentCases"])==25 and len(prior_notice["negativeCases"])==7
out={"schema":"pgextwin.bridge-batch-identity-counterexamples/v1","fixtureOnly":True,
 "reproducedAcceptedThenHeld":9,"identityCollisions":6,"extraInstalledPathCases":3,
 "oldIdentity":old_results,"newIdentity":fixed_results,"oldExtraMaps":old_extra,"newExtraMaps":fixed_extra,
 "actualHistoricalMapCounts":hist_maps,"noticeOriginalComparison":nres,
 "noticeSeparatePackageFixtureComponents":fixture_cases,"noticeAndBridgeOverlapKeys":sorted(overlap),
 "actual617OriginalSameAs590":False,"actual590DeltaMemberMatches":3,
 "oldMixed":old_mixed,"newMixed":fixed_mixed,"priorNoticeComponents":25,"priorNoticeNegativeCases":7,
 "actualFinalEdges":0,"actualFinalNoticeClosure":0,"formalBindingCount":0,"dispatches":0}
print(json.dumps(out,sort_keys=True,indent=2))
