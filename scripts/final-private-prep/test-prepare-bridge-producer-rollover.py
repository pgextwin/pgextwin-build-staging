#!/usr/bin/env python3
"""Offline rollover tests: retained old package bytes, explicitly synthetic carrier and IDs."""
import argparse, base64, importlib.util, io, json, pathlib, subprocess, tempfile, zipfile
def module(path):
    s=importlib.util.spec_from_file_location(path.stem,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m

def reject(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError("expected refusal")
def packet(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def fixture(folder,carrier,q,slot,wire=True):
    folder.mkdir()
    outer,loc,fr,ar=carrier
    frame=q.parse(fr);a=q.parse(ar);rt=frame["sdk"];major=slot.split("|")[1]
    sdk=packet({"schema":"pgextwin.static-local-original-receipt/v1","status":"EXACT_STATIC_LOCAL_BYTES_ONLY","key":"sdk:"+major,
      "platformObserved":"Windows","originalDeleted":True,"bytesUploaded":False,"formalBindingCount":0,"actual":{}})
    iso=packet({"schema":"pgextwin.private-pgport-live/v1","status":"PGPORT_LIVE_SCOPE_OBSERVED_NOT_FORMAL","repo":"pgextwin/private-prep",
      "port":15432,"formalBindingCount":0,**{k:True for k in ("netshObserved","actualBindObserved","actualPgStarted","actualPgStopped","ownedLoopbackObserved","cleanupSafe")}})
    notice=packet({"syntheticFixtureOnly":True})
    frame["sdk"]["actual_intake_receipt_sha256"]=q.sha(sdk)
    frame["host"]["approved_isolation_preflight_sha256"]=q.sha(iso)
    frame["actual_notice_input_roster_sha256"]=q.sha(notice)
    fr=packet(frame);a["candidate_input_manifest_sha256"]=q.sha(fr);ar=packet(a)
    capsule="synthetic-fixture-only"
    with zipfile.ZipFile(io.BytesIO(outer)) as z:
        inner=z.read("unsigned-inner.zip");r=q.parse(z.read("readback.json"))
    r["stage"]["candidateInputManifestSha256"]=q.sha(fr);p=r["stage"]["preflight"]
    p["approvalRecordSha256"]=q.sha(ar)
    if wire:p.update(guardObservedEpoch=a["recorded_epoch"]+1,sdkPreflight=capsule)
    rb=packet(r);buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("unsigned-inner.zip",inner);z.writestr("readback.json",rb)
    out=buf.getvalue();loc.update(outerBytes=len(out),outerSha256=q.sha(out),readbackSha256=q.sha(rb))
    files={k:b"{}" for k in q.fields_for(slot)}
    files.update({"private-frame.json":fr,"approval.json":ar,"receipts/sdk.json":sdk,"receipts/isolation.json":iso,"receipts/notice.json":notice})
    env=packet({k:base64.b64encode(v).decode() for k,v in files.items()}).decode()
    d={"expected_commit":loc["head"],"slot":slot,"mode":"build_compare","allow_pinned_get":True,"sdk_preflight":capsule,"private_input_envelope":env}
    for n,v in (("outer.zip",out),("locator.json",packet(loc)),("dispatch.json",packet(d)),("approval.sha256",(q.sha(ar)+"\n").encode())):
        (folder/n).write_bytes(v)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--candidate",type=pathlib.Path,required=True)
    ap.add_argument("--retained-dir",type=pathlib.Path,required=True);ap.add_argument("--partman-dir",type=pathlib.Path,required=True);a=ap.parse_args()
    root=a.candidate.resolve();r=module(pathlib.Path(__file__).with_name("prepare-bridge-producer-rollover.py"))
    base=root/r.BASE;b=r.module(root,"bridge-first-inputs");q=r.module(root,"seq1-same-run-intake");old=r.module(root,"test-record-next-three-inputs");rec=r.module(root,"test-record16-runtime");ts=r.module(root,"test-timeseries-policy-a-inputs")
    count=0
    cron={16:"pg-cron-prior-17407928591.zip",15:"timeseries-dependency-retained-17408536155.zip",17:"timeseries-dependency-retained-17407954272.zip",18:"pg-cron-prior-17407849646.zip"}
    record={15:"practical2-provider-17409826256.zip",16:"practical2-provider-17409971864.zip",17:"practical2-provider-17409793013.zip",18:"practical2-provider-17410111300.zip"}
    _,gl=b.generation_comparator(root)
    for major in r.MAJORS:
        cs,rs,ps=(f"{n}|{major}" for n in ("pg_cron","pgfr_record","pg_partman"))
        ci=old.historical(a.retained_dir/cron[major],cs)
        with zipfile.ZipFile(a.retained_dir/record[major]) as z:ri=z.read(next(x for x in z.namelist() if x.endswith(".zip")))
        gr=next(x for x in gl["slots"] if x["slot_key"]==ps)
        with zipfile.ZipFile(a.partman_dir/(str(gr["artifact_id"])+".zip")) as z:pi=z.read(gr["inner_name"])
        with tempfile.TemporaryDirectory() as tmp:
            d=pathlib.Path(tmp);c,rp,p=d/"cron",d/"record",d/"partman"
            ids=((10000+major,20000+major),(30000+major,40000+major),(50000+major,60000+major))
            fixture(c,old.producer(cs,ci,*ids[0]),q,cs)
            cf=r.evidence(root,major,"cron",c);desc=q.parse(cf["provider.json"])
            assert (desc["provider_run"],desc["provider_artifact_id"])==ids[0] and "fixed-pair.patch" not in cf;count+=1
            fixture(rp,rec.fixture(rs,ri,*ids[1],desc,packet({"syntheticFixtureOnly":True})),q,rs)
            out=r.evidence(root,major,"record",c,rp)
            assert q.parse(out["record-output.json"])["actualRuntimeCertified"] is False;count+=1
            status=q.parse(out["local-input-status.json"])
            assert status["proposedPair"]==[list(x) for x in ids[:2]] and b"EXACT_APPROVED_NEW_BUILD_PAIR" not in out["fixed-pair.patch"]
            assert status["formalBindingCount"]==0 and status["dispatchReady"] is False;count+=1
            patchdir=d/"patch-root";patchdir.mkdir();target=patchdir/status["fixedPairPath"];target.parent.mkdir(parents=True);target.write_bytes((root/status["fixedPairPath"]).read_bytes())
            subprocess.run(["git","apply","--check","-"],cwd=patchdir,input=out["fixed-pair.patch"],check=True,capture_output=True)
            subprocess.run(["git","apply","-"],cwd=patchdir,input=out["fixed-pair.patch"],check=True,capture_output=True)
            assert repr(ids[:2]) in target.read_text();count+=1
            fixture(p,ts.synthetic_producer(ps,pi,ids[2]),q,ps)
            got=r.evidence(root,major,"timeseries",c,partman=p)
            assert q.parse(got["partman.json"])["provider_run"]==ids[2][0]
            assert q.parse(got["local-input-status.json"])["proposedPair"]==[list(ids[0]),list(ids[2])]
            assert b"EXACT_TIMESERIES" not in got["fixed-pair.patch"];count+=1
            target=patchdir/q.parse(got["local-input-status.json"])["fixedPairPath"];target.write_bytes((root/q.parse(got["local-input-status.json"])["fixedPairPath"]).read_bytes())
            subprocess.run(["git","apply","--check","-"],cwd=patchdir,input=got["fixed-pair.patch"],check=True,capture_output=True)
            subprocess.run(["git","apply","-"],cwd=patchdir,input=got["fixed-pair.patch"],check=True,capture_output=True)
            assert repr((ids[0],ids[2])) in target.read_text();count+=1
            olddir=d/"old";fixture(olddir,old.producer(cs,ci,*ids[0]),q,cs,wire=False)
            probe=r.original(root,b,q,cs,olddir)
            assert probe["wire"]=={"guardObservedEpochPresent":False,"sdkPreflightMatchesOriginalDispatch":False}
            reject(lambda:r.evidence(root,major,"cron",olddir));count+=1
            (c/"approval.sha256").write_text("0"*64)
            reject(lambda:r.evidence(root,major,"cron",c));count+=1
            reject(lambda:r.original(root,b,q,rs,c));count+=1
        # No weakening of conditions: single existing literal row, all other bytes untouched.
        path=("analyze-runtime.py" if major==16 else "record16-runtime.py")
        txt=(base/path).read_text()
        key=f"pgfr_analyze|{major}" if major==16 else f"pgfr_record|{major}"
        var="PAIRS" if major==16 else "NEW_BUILD_PAIRS"
        changed,pairold=r.literal_delta(txt,var,key,ids[:2])
        assert len([x for x in changed.splitlines() if repr(ids[:2]) in x])==1
        assert sum(a!=b for a,b in zip(txt.splitlines(),changed.splitlines()))==1 and len(changed.splitlines())==len(txt.splitlines())
        reject(lambda:r.literal_delta(txt,var,"pgfr_record|19",ids[:2]));count+=1
    print(f"{count}/{count} offline descriptor, exact literal patch, missing-wire and original-ticket checks; old retained member bytes and synthetic new carriers ONLY")
if __name__=="__main__":main()
