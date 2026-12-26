#!/usr/bin/env python3
"""Local transport assembly fixture only; no GET and no genuine approval creation."""
import base64, contextlib, importlib.util, io, pathlib, tempfile, types, zipfile
from unittest.mock import patch
BASE=pathlib.Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("bundle",BASE/"prepare-runtime14-bundle.py")
b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
q=b.q
def deny(fn):
    try:fn()
    except (ValueError,KeyError,OSError):return
    raise AssertionError("unexpected accepted wrong transport fixture")
def fixture(bundle,slot):
    t,name,c,run,artifact,head=b.contract(slot)
    files={k:b.packet({"fixtureOnly":True,"name":k}) for k in q.fields_for(slot)}
    payload={"slot":slot,"expected_commit":head,"mode":"build_compare",
             "private_input_envelope":q.canonical({k:base64.b64encode(v).decode("ascii") for k,v in files.items()}).decode("ascii")}
    (bundle/"producer-dispatch.json").write_bytes(b.packet(payload))
    (bundle/"producer-approval.sha256").write_text(q.sha(files["approval.json"])+"\n")
    buf=io.BytesIO();rb=b.packet({"fixtureOnly":True,"slot":slot})
    with zipfile.ZipFile(buf,"w") as z:
        z.writestr("unsigned-inner.zip",b"NOT A REAL PACKAGE");z.writestr("readback.json",rb)
    outer=buf.getvalue();(bundle/"producer-outer.zip").write_bytes(outer)
    locator={"repository":t.REPO,"ref":t.REF,"slot":slot,"head":head,"run":run,"artifactId":artifact,
             "attempt":1,"status":"completed","conclusion":"success","outerBytes":len(outer),
             "outerSha256":q.sha(outer),"readbackSha256":q.sha(rb)}
    (bundle/"producer-run.json").write_bytes(b.packet({"id":run,"head_sha":head,"head_branch":"candidate/final-296-v1",
        "run_attempt":1,"status":"completed","conclusion":"success","repository":{"full_name":t.REPO}}))
    (bundle/"producer-artifact.json").write_bytes(b.packet({"id":artifact,"name":f"single-slot-final-{run}-a1",
        "workflow_run":{"id":run,"head_sha":head},"size_in_bytes":len(outer),"digest":"sha256:"+q.sha(outer)}))
    return files,payload,outer,locator
def main():
    count=0
    for slot in b.SLOTS:
        t,name,c,run,artifact,head=b.contract(slot)
        inv=b.inventory_row(slot)
        assert inv["producerRun"]==run and inv["producerArtifactId"]==artifact and inv["actualOuterSha256"] is None;count+=1
        with tempfile.TemporaryDirectory() as tmp:
            root=pathlib.Path(tmp);bundle=root/"bundle";bundle.mkdir()
            files,payload,outer,loc=fixture(bundle,slot)
            fr,ar,notice,rehash=b.original_dispatch(bundle,slot,head)
            assert fr==files["private-frame.json"] and ar==files["approval.json"] and notice==files["receipts/notice.json"] and rehash==q.sha(ar);count+=1
            assert b.measured_locator(bundle,slot,t,run,artifact,head,outer)==loc;count+=1
            (bundle/"locator.json").write_bytes(b.packet(loc))
            assert b.measured_locator(bundle,slot,t,run,artifact,head,outer)==loc;count+=1
            (bundle/"producer-approval.sha256").write_text("0"*64)
            deny(lambda:b.original_dispatch(bundle,slot,head));count+=1
            (bundle/"producer-approval.sha256").write_text(q.sha(ar)+"\n")
            (bundle/"producer-dispatch.json").write_bytes(b.packet(dict(payload,slot="other|15")))
            deny(lambda:b.original_dispatch(bundle,slot,head));count+=1
            (bundle/"producer-dispatch.json").write_bytes(b.packet(payload))
            # No authentic artifacts/tickets here. Verify the transport adapter
            # forwards the exact unchanged input bytes to the reviewed verifier
            # and delegates frame/pack to the correct reviewed runtime helper.
            sentinel={"slot_key":slot,"producer_run":run,"producer_artifact_id":artifact,"producer_head":head,
                      "producer_outer_bytes":len(outer),"producer_outer_sha256":q.sha(outer),"fixtureOnly":True}
            calls=[]
            def output_reference(r,sl,o,l,f,a,h):
                assert r==b.ROOT and sl==slot and o==outer and l==loc and f==fr and a==ar and h==q.sha(ar)
                calls.append("reviewed-output-reference");return sentinel
            fake_head="f"*40
            def frame(args):
                assert args.slot==slot and args.expected_commit==fake_head
                assert args.producer_frame.read_bytes()==fr and args.producer_approval.read_bytes()==ar and args.notice.read_bytes()==notice
                assert args.producer_output.read_bytes()==t.packet(sentinel)
                assert args.sdk==root/"sdk.json" and args.isolation==root/"isolation.json" and args.live_preflight==root/"live.json"
                args.out.mkdir()
                (args.out/"private-frame.json").write_bytes(b.packet({"slot_key":slot,"workflow":{"head":fake_head,"repository_id":123},"fixtureOnly":True}))
                calls.append("reviewed-frame")
            def pack(args):
                assert args.expected_commit==fake_head and args.inputs==root/"out"/"frame"
                assert args.approval==root/"separate-fixture-ticket.json" and args.output==root/"dispatch.json"
                calls.append("reviewed-pack")
            m=types.SimpleNamespace(frame=frame,pack=pack)
            out=root/"out"
            with patch.object(t,"output_reference",side_effect=output_reference),patch.object(b,"mod",return_value=m),contextlib.redirect_stdout(io.StringIO()):
                b.prepare(types.SimpleNamespace(slot=slot,bundle=bundle,expected_commit=fake_head,out=out,sdk=root/"sdk.json",
                    isolation=root/"isolation.json",live_preflight=root/"live.json"))
                req=q.parse((out/"approval-request.json").read_bytes())
                assert req["status"]=="NEEDS_SEPARATELY_ISSUED_GENUINE_APPROVAL" and "approved" not in req["binding_values"] and "recorded_epoch" not in req["binding_values"]
                assert req["binding_values"][inv["artifactGrantKey"]]==t.grant(sentinel);count+=1
                assert not (out/"approval.json").exists() and not (out/"dispatch.json").exists()
                b.pack(types.SimpleNamespace(slot=slot,prepared=out,expected_commit=fake_head,
                       approval=root/"separate-fixture-ticket.json",output=root/"dispatch.json"))
                assert calls==["reviewed-output-reference","reviewed-frame","reviewed-pack"];count+=1
    deny(lambda:b.inventory_row("http|16"));count+=1
    deny(lambda:b.inventory_row("pgmq|15"));count+=1
    print(f"PASS {count}/{count}: 14/14 local transport routes, raw bytes/locator and separate ticket forwarding; mocked verifier/frame/pack, no real Run evidence/GET/dispatch")
if __name__=="__main__":main()
