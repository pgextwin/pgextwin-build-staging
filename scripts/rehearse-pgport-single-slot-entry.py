#!/usr/bin/env python3
"""Rehearse the existing PGPORT policy at a single-slot private worker entry.

Never launches a process, reserves/binds a port, queries a host, writes env or
workflow files, produces dispatch inputs, or performs an actual admission.
This is the post-publication PGPORT implementation rehearsal; not a new
pre-publication build prerequisite. An actual approved route and independent
fresh host/ownership/isolation observations remain separate.
"""
import argparse
import hashlib
import json
import pathlib
import platform
import re
import stat
import types

PIN = {
    "check-pgport-policy.py": "2272249f128ec74d360bd839117b07a5d6feda2f",  # #609
    "slot-plan.json": "829a4e2331f26d4f00a71cef145713c5495e11e5",  # #592
    "review-final-private-build-output.py": "bd7b9ff6a7cf853db6a64ff1156067842a393314",  # #622
}
RAW_PIN = {
    "check-pgport-policy.py": [4006,"166945958ea963ecf9121fd37e272372131a07bf4855566015e7720243eaf87e"],
    "slot-plan.json": [308663,"bf0adbee37d54c3b7003dc15a52a83e924c83f40174eb878b2c67042cda332fa"],
    "review-final-private-build-output.py": [21466,"f18d5ced499c3f2b3d1976c0077fa89191e8c2780526c280d646c6e1a7b2b89f"],
}
READ_ROLES = {"dynamicport", "excludedportrange", "localTcpPorts"}
MAJORS = {15,16,17,18,19}
# Only the reviewed exact branches; synchronization remains actual route work.
STRICT_SMOKE = {"ip4r","pguint","q3c"}
FORMER_LOCAL_FALLBACK = {"pg_qualstats","pg_store_plans","pg_variables"}
MAX_INPUT = 16*1024*1024

class Hold(ValueError): pass
def need(ok, reason):
    if not ok: raise Hold(reason)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def git_blob(raw): return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
    def pairs(xs):
        d={}
        for key,value in xs:
            need(key not in d,"DUPLICATE_JSON_KEY")
            d[key]=value
        return d
    def invalid(_): raise Hold("NONFINITE_JSON")
    return json.loads(raw.decode("utf-8-sig"),object_pairs_hook=pairs,parse_constant=invalid)
def port(value):
    need(type(value) is int and 1024<=value<=65535,"PORT_INTEGER_RANGE")
    return value
def exact_read(path,empty_ok=False):
    need(path.is_absolute(),"ABSOLUTE_LOCAL_FILE_REQUIRED")
    if platform.system()=="Windows":
        need(re.fullmatch(r"[A-Za-z]:[\\/][^:]+",str(path)) is not None,"LOCAL_DRIVE_PATH_REQUIRED")
    for p in (path,*path.parents):
        d=p.lstat()
        need(not stat.S_ISLNK(d.st_mode) and not getattr(d,"st_file_attributes",0)&0x400,
             "LOCAL_REPARSE_OR_LINK")
    d=path.lstat()
    need(stat.S_ISREG(d.st_mode) and (0 if empty_ok else 1)<=d.st_size<=MAX_INPUT,"BOUNDED_LOCAL_FILE")
    with path.open("rb") as file:
        import os
        before=os.fstat(file.fileno())
        raw=file.read(MAX_INPUT+1)
        after=os.fstat(file.fileno())
    facts=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns)
    need(facts(d)==facts(before)==facts(after)==facts(path.lstat()) and len(raw)==d.st_size,
         "LOCAL_FILE_CHANGED")
    return raw
def verify_object(name,raw):
    need(git_blob(raw)==PIN[name] and [len(raw),sha(raw)]==RAW_PIN[name],"FIXED_PUBLIC_HELPER_OR_PLAN_MISMATCH")
    return raw
def module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name,"exec"),m.__dict__);return m
def load_contract(directory):
    raws={n:verify_object(n,exact_read(directory/n)) for n in PIN}
    return (module("reviewed_pgport_policy",raws["check-pgport-policy.py"]),
            module("reviewed_static_receipt_boundary",raws["review-final-private-build-output.py"]),
            parse(raws["slot-plan.json"]))
def common_output(status,slot=None,reason=None):
    return {"status":status,"slot_key":slot,"reason":reason,"rehearsalOnly":True,
            "activationPhase":"POST_FORMAL_PUBLICATION_EXISTING_ORDER",
            "actualHostObservationIndependentlyProved":False,"actualBindPerformed":False,
            "actualPortReservation":False,"actualPostgresStarted":False,
            "actualWorkflowApplied":False,"dispatchAllowed":False,"actualDispatchPerformed":False,
            "formalBindingCount":0}
def validate_scope(plan,frame):
    need(plan["schema"]=="pgextwin.final-candidate-dispatch-preparation/v1","LOCKED_PRIORITY_PLAN")
    rows=plan["actions"]
    need(len(rows)==len({r["slot_key"] for r in rows})==45,"LOCKED_45_PRIORITY_ROWS")
    need(frame["schema"]=="pgextwin.final-candidate-private-frame/v1","ORIGINAL_592_FRAME_REQUIRED")
    found=[r for r in rows if r["slot_key"]==frame["slot_key"]]
    # The 251 ordinary rows do not declare a reviewed priority dispatch scope.
    # Future actual approved regular routes must bind their own exact frame.
    need(len(found)==1,"NO_LOCKED_PRIORITY_FRAME_SCOPE")
    row=found[0]
    mode=frame["mode"]
    if mode=="BUILD_COMPARE":
        need(row["kind"]=="BUILD_COMPARE" and frame["scope"]==row["planned_scope"],"LOCKED_BUILD_SCOPE")
    elif mode=="BOUNDED_RUNTIME_WITNESS":
        need(row["kind"]=="BUILD_COMPARE" and frame["scope"]==row["planned_runtime_scope"],"LOCKED_RUNTIME_SCOPE")
    elif mode=="BRIDGE_WITNESS":
        need(row["kind"]=="BRIDGE_WITNESS" and frame["scope"]==row["planned_scope"],"LOCKED_BRIDGE_SCOPE")
    else:
        raise Hold("LOCKED_FRAME_MODE")
    return row,mode
def metadata_value(metadata,major,version):
    need(type(metadata["schemaVersion"]) is int and metadata["schemaVersion"]==1,"METADATA_SCHEMA")
    rows=metadata["postgresql"]
    need(isinstance(rows,list) and all(type(r["major"]) is int for r in rows),"METADATA_MAJOR_TYPES")
    majors=[r["major"] for r in rows]
    need(len(majors)==len(set(majors)) and set(majors) in (MAJORS,MAJORS|{14}),"METADATA_CENTRAL_ROSTER")
    row=next(r for r in rows if r["major"]==major)
    need(row["minor"]==version,"METADATA_SLOT_VERSION")
    # Never validate unrelated archive PG14's port as an active port.
    return port(row["testPort"])
def route_candidates(ext,route,metadata_port):
    entry=route["entry"]
    need(route["consumerPortPolicy"]=="USE_EXACT_CALLER_PORT_NO_FALLBACK","EXPLICIT_CALLER_PORT_CONTRACT_REQUIRED")
    declared=route["declaredPorts"]
    need(isinstance(declared,list) and declared,"DECLARED_PORT_LIST_REQUIRED")
    declared=[port(p) for p in declared]
    need(len(declared)==len(set(declared)),"DUPLICATE_DECLARED_PORT")
    others=route["otherOwnedPorts"]
    need(isinstance(others,list),"OTHER_OWNED_PORTS_REQUIRED")
    others=[port(x) for x in others]
    strict=route["strictPort"]
    if strict is not None:
        strict=port(strict)
    if entry=="COMMON_SMOKE":
        need(route["argumentName"]=="PgPort" and declared==[metadata_port],"COMMON_SMOKE_FIXED_METADATA_PORT")
        if ext in STRICT_SMOKE:
            need(strict is not None,"REVIEWED_STRICT_SMOKE_PORT_SYNC_REQUIRED")
        need(strict is None or strict==metadata_port,"STRICT_SMOKE_PORT_MISMATCH")
    elif entry=="OWNED_CLUSTER":
        # Extra cluster candidates come only from an explicitly reviewed
        # ordered list. No automatic dynamic bind(0), range scan or port
        # reassignment after creating configuration.
        need(route["argumentName"]=="selectedLoopbackPort","OWNED_CLUSTER_PORT_ARGUMENT")
        need(strict is None or declared==[strict],"STRICT_CLUSTER_PORT_MISMATCH")
    else:
        raise Hold("UNKNOWN_ENTRY")
    return declared,others
def actual_observation_shape(boundary,obs,frame_sha,raws):
    need(obs["schema"]=="pgextwin.pgport-local-observation-rehearsal/v1" and obs["frameSha256"]==frame_sha,
         "SAME_FRAME_OBSERVATION_ENVELOPE_REQUIRED")
    need(obs["normalizedObservationIndependentlyReviewed"] is True,"REVIEWED_NORMALIZED_HOST_OBSERVATION_REQUIRED")
    snapshot=obs["snapshot"]
    need(isinstance(snapshot,dict),"HOST_SNAPSHOT_REQUIRED")
    reads=obs["readbacks"]
    need(isinstance(reads,dict) and set(reads)==set(raws)==READ_ROLES,"EXACT_THREE_OBSERVATION_READBACK_ROLES")
    for key in sorted(READ_ROLES):
        r=reads[key]; raw=raws[key]
        need(r["status"]=="completed" and type(r["exitCode"]) is int and r["exitCode"]==0 and
             r["formatReviewed"] is True and type(r["bytes"]) is int and r["bytes"]==len(raw) and
             r["sha256"]==sha(raw),"OBSERVATION_READBACK_SUCCESS_AND_RAW_IDENTITY")
        # Not a text-pattern detector. Known standalone static PGPORT reports
        # are explicitly a different evidence type, as #622 already proves.
        try:boundary.reject_static_pgport_isolation(raw)
        except ValueError:raise Hold("STATIC_PGPORT_REPORT_NOT_HOST_READBACK") from None
        if not raw:
            # A successful, reviewed empty exclusion/connection enumeration
            # can be legitimate. Empty dynamic range command cannot be.
            need((key=="excludedportrange" and snapshot.get("excludedIntervals")==[]) or
                 (key=="localTcpPorts" and snapshot.get("localTcpPorts")==[]),"EMPTY_UNOBSERVED_HOST_READBACK")
    # Raw hash/status do not prove the semantic interpretation or actual host.
    # Existing authorized actual host reviewer verifies these independently.
    return snapshot
def rehearse(contract,frame_raw,metadata_raw=None,route_raw=None,observation_raw=None,raw_reads=None):
    policy,boundary,plan=contract
    frame=parse(frame_raw);row,mode=validate_scope(plan,frame);key=row["slot_key"]
    if mode=="BUILD_COMPARE":
        # Never add a port/host/PG startup gate to build-only mode.
        return common_output("NOT_APPLICABLE_BUILD_ONLY",key)
    need(all(x is not None for x in (metadata_raw,route_raw,observation_raw,raw_reads)),
         "ACTUAL_ROUTE_METADATA_AND_HOST_OBSERVATION_NOT_SUPPLIED")
    metadata=parse(metadata_raw);route=parse(route_raw);obs=parse(observation_raw)
    fsha=sha(frame_raw);msha=sha(metadata_raw)
    need(route["schema"]=="pgextwin.pgport-worker-entry-rehearsal/v1" and route["frameSha256"]==fsha and
         route["metadataSha256"]==msha and route["slot_key"]==key and route["mode"]==mode and
         route["scope"]==frame["scope"],"SAME_FRAME_AND_METADATA_ROUTE_CONTRACT")
    metadata_port=metadata_value(metadata,row["pg_major"],row["pg_version"])
    candidates,others=route_candidates(row["extension"],route,metadata_port)
    snap=actual_observation_shape(boundary,obs,fsha,raw_reads)
    try:result=policy.select(candidates,snap,others)
    except (ValueError,KeyError,TypeError,AttributeError) as e:raise Hold("INVALID_WINDOWS_IPV4_TCP_OBSERVATION") from None
    candidate=result["candidate"]
    if candidate is None:
        out=common_output("HOLD_NO_ELIGIBLE_DECLARED_PG_PORT",key,"EXISTING_DEFAULT_OR_OBSERVED_PORT_EXCLUSION")
        out["checked"]=result["checked"]
        return out
    # Numeric policy result is a planned explicit local argument, not an
    # actual reservation or authorization. A real owned listener still
    # performs exclusive bind, identical config/pgpass/client/port/PID and
    # data-dir checks under the existing isolation/ownership protections.
    out=common_output("REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED",key)
    out.update({"scope":frame["scope"],"mode":mode,"entry":route["entry"],
                "plannedLocalArgument":{"name":route["argumentName"],"value":candidate},
                "candidateFrameSha256":fsha,"metadataSha256":msha,
                "checked":result["checked"],"actualRouteAndHostProof":"SEPARATE_EXISTING_REVIEW_REQUIRED"})
    return out
def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    a.add_argument("--frame",type=pathlib.Path,required=True)
    for n in ("metadata","route","observation","bound-readbacks"):
        a.add_argument("--"+n,type=pathlib.Path)
    q=a.parse_args();key=None
    try:
        c=load_contract(q.reviewed_inputs);raw=exact_read(q.frame)
        row,mode=validate_scope(c[2],parse(raw));key=row["slot_key"]
        if mode=="BUILD_COMPARE":
            r=rehearse(c,raw)
        else:
            need(all(getattr(q,n) is not None for n in ("metadata","route","observation","bound_readbacks")),
                 "ACTUAL_ROUTE_METADATA_AND_HOST_OBSERVATION_NOT_SUPPLIED")
            # Check exact role set before any associated raw file read.
            paths=parse(exact_read(q.bound_readbacks))
            need(isinstance(paths,dict) and set(paths)==READ_ROLES,"EXACT_THREE_OBSERVATION_READBACK_ROLES")
            reads={k:exact_read(pathlib.Path(v),empty_ok=True) for k,v in paths.items()}
            r=rehearse(c,raw,exact_read(q.metadata),exact_read(q.route),exact_read(q.observation),reads)
        print(json.dumps(r,sort_keys=True))
        return 0 if r["status"] in ("NOT_APPLICABLE_BUILD_ONLY","REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED") else 2
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration,OSError,RuntimeError) as exc:
        print(json.dumps(common_output("HOLD_PGPORT_ENTRY_REHEARSAL",key,str(exc) if isinstance(exc,Hold) else type(exc).__name__),sort_keys=True))
        return 2
if __name__=="__main__":raise SystemExit(main())
