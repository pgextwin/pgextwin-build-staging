#!/usr/bin/env python3
"""Offline type/JSON boundary regression for exact #647.

Generated worksheets are synthetic local fixtures only. No real approval,
private input, account, host, external action, dispatch or formal operation.
"""
import argparse
import ast
import copy
import hashlib
import json
import pathlib
import types

PARENT_BLOB="0622607f614aa56a052dd8ec88b290c8c0ec54fc"
PLAN_BLOB="829a4e2331f26d4f00a71cef145713c5495e11e5"
HARNESS_BLOB="6199bf661af7029bffbcb68b84bfac96fea6b584"
def sha(raw): return hashlib.sha256(raw).hexdigest()
def blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(obj): return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def module(name,raw):
    m=types.ModuleType(name)
    exec(compile(raw,name+".py","exec"),m.__dict__)
    return m
def fixture(h,plan,row,mode):
    raw,approval=h.synthetic_frame(plan,row,mode)
    f=json.loads(raw);a=json.loads(approval);p="a"*64
    f["provider_inputs"]=[{"provider_slot_key":k,"actual_final_inner_sha256":p,
        "actual_final_install_roster_sha256":p,"producer_readback_sha256":p,
        "true_producer_approval_rehash":p,"privately_preserved":True,
        "producer_normal_cleanup":True} for k in row["depends_on_provider_slots"]]
    if mode!="BUILD_COMPARE":
        f["actual_final_package"]={"actual_inner_sha256":p,"actual_install_roster_sha256":p,
          "actual_producer_readback_sha256":p,"true_producer_approval_rehash":p,"privately_preserved":True}
    if row["extension"]=="pg_hint_plan":
        f["host"].update(hint_separate_local_intake_wired=True,hint_flex_version_expected="2.6.4")
    if row["extension"]=="http" and mode=="BUILD_COMPARE":
        e=plan["sourceExtras"]["httpCurl"]
        f["curl_source"]={"sha256":e["sha256"],"bytes":1234,"copying_sha256":e["licenseSha256"],
          "trusted_local_intake_wired":True,"receipt_sha256":p}
    raw=js(f);a["candidate_input_manifest_sha256"]=sha(raw)
    return f,a
def call(h,code,plan_raw,row,mode,fraw,araw):
    arguments=["--plan","root","--slot",row["slot_key"],"--private-frame","frame","--genuine-approval-file","approval"]
    if mode=="BOUNDED_RUNTIME_WITNESS":arguments.append("--followup-runtime-witness")
    return h.invoke(code,{"root":plan_raw,"frame":fraw,"approval":araw},arguments)
def prepared(result):
    return (result["exit"]==0 and
         result["result"]["status"]=="PREPARED_FOR_MUSE_FINAL_LIVE_PREFLIGHT_ONLY_NOT_DISPATCHED"
         and result["result"]["actualDispatchPerformed"] is False and
         result["result"]["formalBindingCount"]==0)
def held(result):
    return (result["exit"]==2 and result.get("result",{}).get("status")=="HOLD_NO_DISPATCH_INPUTS"
            and "input_values" not in result["result"])
def set_path(obj,parts,value):
    for key in parts[:-1]: obj=obj[key]
    obj[parts[-1]]=value
def run(parent,new,plan_raw,harness_raw):
    assert blob(parent)==PARENT_BLOB and blob(plan_raw)==PLAN_BLOB and blob(harness_raw)==HARNESS_BLOB
    h=module("prior_root_harness",harness_raw);p=json.loads(plan_raw);groups={}
    def check(group,case,ok):
        assert ok,(group,case)
        groups.setdefault(group,[]).append(case)
    def pair(row,mode,frame,approval,raw_f=None,transform_approval=None):
        fb=js(frame) if raw_f is None else raw_f
        a=copy.deepcopy(approval);a["candidate_input_manifest_sha256"]=sha(fb)
        ab=js(a)
        if transform_approval is not None: ab=transform_approval(ab)
        return (call(h,parent,plan_raw,row,mode,fb,ab),call(h,new,plan_raw,row,mode,fb,ab))
    for row in p["actions"]:
        modes=[row["kind"]]+(["BOUNDED_RUNTIME_WITNESS"] if row["kind"]=="BUILD_COMPARE" else [])
        for mode in modes:
            f,a=fixture(h,p,row,mode)
            x,y=pair(row,mode,f,a)
            check("validSyntheticWorksheets",row["slot_key"]+" "+mode,prepared(x) and x==y)
    row=next(x for x in p["actions"] if x["kind"]=="BUILD_COMPARE" and not x["depends_on_provider_slots"])
    selected=next(x for x in p["actions"] if x["selected_SDK_edge"] and x["kind"]=="BUILD_COMPARE")
    mode="BUILD_COMPARE";f,a=fixture(h,p,row,mode)
    # JSON numeric equivalence is not the integer wire representation.
    mutations=[]
    for key in ("active_or_queued_runs","branch_prior_runs","secrets","variables","environments"):
        for v in (False,0.0): mutations.append((row,"frame",("live_preflight_record",key),v))
    for v in (True,1.0):
        mutations.append((row,"frame",("live_preflight_record","attempt"),v))
        mutations.append((row,"approval",("attempt",),v))
    for key in ("bytes","entry_count"):mutations.append((row,"frame",("sdk",key),float(f["sdk"][key])))
    for key in ("winflex_archive_bytes","winflex_exe_bytes"):
        mutations.append((row,"frame",("host",key),float(f["host"][key])))
    mutations.append((row,"approval",("repository_id",),float(a["repository_id"])))
    sf,sa=fixture(h,p,selected,mode)
    mutations.append((selected,"frame",("sdk","selected_member_count"),float(sf["sdk"]["selected_member_count"])))
    names=f["workflow"]["verified_dispatch_input_names"]
    mutations.extend([(row,"frame",("workflow","verified_dispatch_input_names"),names+[names[0]]),
                      (row,"frame",("workflow","verified_dispatch_input_names"),{n:True for n in names})])
    for target,side,keys,value in mutations:
        ff,aa=fixture(h,p,target,mode)
        set_path(ff if side=="frame" else aa,keys,value)
        x,y=pair(target,mode,ff,aa)
        label=target["slot_key"]+" "+side+"."+".".join(keys)+" as "+type(value).__name__
        check("oldNoncanonicalWireAccepted",label,prepared(x))
        check("correctedWireRefusal",label,held(y))
    f,a=fixture(h,p,row,mode);fb=js(f)
    cases=[
      ("duplicate frame key",b'{"scope":"not-the-fixture",'+fb[1:],None),
      ("duplicate nested SDK key",fb.replace(b'"sdk":{',b'"sdk":{"sha256":"not-the-fixture",',1),None),
      ("duplicate approval key",fb,lambda raw:b'{"attempt":false,'+raw[1:]),
      ("nonfinite JSON frame token",b'{"fixture_extra":NaN,'+fb[1:],None),
      ("nonfinite JSON approval token",fb,lambda raw:b'{"fixture_extra":Infinity,'+raw[1:]),
      ("overflowing JSON float",b'{"fixture_extra":1e999,'+fb[1:],None)]
    for label,raw,patch in cases:
        x,y=pair(row,mode,f,a,raw,patch)
        check("oldAmbiguousJsonAccepted",label,prepared(x))
        check("correctedJsonRefusal",label,held(y))
    # Already rejected nonzero counts, stale approval and bad digest stay HOLD.
    existing=[("frame",("live_preflight_record","active_or_queued_runs"),1),
      ("frame",("live_preflight_record","attempt"),2),("approval",("attempt",),2),
      ("approval",("recorded_epoch",),1699998000),
      ("frame",("sdk","entry_count"),-1),
      ("frame",("workflow","verified_dispatch_input_names"),names[:-1]),
      ("frame",("host","windows_x64"),False)]
    for side,keys,value in existing:
        ff,aa=fixture(h,p,row,mode);set_path(ff if side=="frame" else aa,keys,value)
        x,y=pair(row,mode,ff,aa)
        check("existingRefusal",side+"."+".".join(keys),held(x) and held(y))
    # The existing set semantics permit reordered unique names and finite
    # unrelated metadata. Do not impose new field order or no-extra policy.
    ff,aa=fixture(h,p,row,mode);ff["workflow"]["verified_dispatch_input_names"]=list(reversed(names))
    ff["fixture_extra"]=0.25
    x,y=pair(row,mode,ff,aa)
    check("validCompatibility","reordered exact unique names; finite auxiliary JSON",prepared(x) and x==y)
    old=module("old_prep",parent);fix=module("new_prep",new)
    check("unchangedContract","exact reviewed root and plan inventory",
          old.REVIEWED_ROOT_BYTES==fix.REVIEWED_ROOT_BYTES and old.REVIEWED_ROOT_SHA256==fix.REVIEWED_ROOT_SHA256 and
          old.REVIEWED_ROOT_BLOB==fix.REVIEWED_ROOT_BLOB and old.validate_plan(p)==fix.validate_plan(p))
    def functions(src):
        return {node.name:ast.dump(node,include_attributes=False) for node in ast.parse(src).body
                if isinstance(node,ast.FunctionDef)}
    u,v=functions(parent),functions(new)
    check("unchangedContract","only local JSON reader and existing worksheet validator modified",
          set(v)-set(u)=={"strict_private_json","exact_int"} and
          {k for k in u if u[k]!=v[k]}=={"read_private_json","validate_future"})
    assert len(groups["validSyntheticWorksheets"])==82
    return {"status":"PASS_OFFLINE_WORKSHEET_WIRE_ONLY","passed":sum(map(len,groups.values())),
      "counts":{k:len(v) for k,v in groups.items()},"cases":groups,
      "priorityRows":45,"syntheticWorksheetModes":82,"actualPreparedDispatchInputs":0,
      "actualPriorityDecisions":0,"actualDispatchPerformed":False,"formalBindingCount":0,
      "syntheticFramesOnly":True}
def main():
    q=argparse.ArgumentParser(description=__doc__)
    for name in ("prior","corrected","root","prior-harness"):q.add_argument("--"+name,type=pathlib.Path,required=True)
    a=q.parse_args();print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.root.read_bytes(),a.prior_harness.read_bytes()),sort_keys=True,indent=2))
if __name__=="__main__": main()
