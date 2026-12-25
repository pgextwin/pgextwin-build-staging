#!/usr/bin/env python3
"""Synthetic port-entry handoff tests: no actual observations or host actions."""
import argparse
import copy
import hashlib
import io
import json
import pathlib
import types

def raw(obj):return json.dumps(obj,sort_keys=True,separators=(",",":")).encode()
def make_frame(row,mode):
    scope=row["planned_scope"] if mode in ("BUILD_COMPARE","BRIDGE_WITNESS") else row["planned_runtime_scope"]
    return raw({"schema":"pgextwin.final-candidate-private-frame/v1","slot_key":row["slot_key"],
                "scope":scope,"mode":mode,"fixtureOnly":True})
def case(m,row,mode,metadata,entry="COMMON_SMOKE",declared=None,strict=None):
    f=make_frame(row,mode);fr=json.loads(f);mr=raw(metadata)
    mp=next(r["testPort"] for r in metadata["postgresql"] if r["major"]==row["pg_major"])
    declared=[mp] if declared is None else declared
    route={"schema":"pgextwin.pgport-worker-entry-rehearsal/v1","frameSha256":m.sha(f),
           "metadataSha256":m.sha(mr),"slot_key":fr["slot_key"],"mode":fr["mode"],"scope":fr["scope"],
           "entry":entry,"argumentName":"PgPort" if entry=="COMMON_SMOKE" else "selectedLoopbackPort",
           "consumerPortPolicy":"USE_EXACT_CALLER_PORT_NO_FALLBACK","declaredPorts":declared,
           "strictPort":strict,"otherOwnedPorts":[]}
    reads={k:("SYNTHETIC_ONLY_"+k).encode() for k in m.READ_ROLES}
    obs={"schema":"pgextwin.pgport-local-observation-rehearsal/v1","frameSha256":m.sha(f),
         "normalizedObservationIndependentlyReviewed":True,
         "snapshot":{"platform":"Windows","family":"IPv4","protocol":"TCP","dynamicIntervals":[[49152,65535]],
                     "excludedIntervals":[],"localTcpPorts":[]},"readbacks":{}}
    for k,v in reads.items():
        obs["readbacks"][k]={"status":"completed","exitCode":0,"formatReviewed":True,"bytes":len(v),"sha256":m.sha(v)}
    return [f,mr,raw(route),raw(obs),reads]
def change(x,index,fn):
    d=json.loads(x[index]);fn(d);x[index]=raw(d);return x
def replace_read(m,x,role,b):
    x[4][role]=b
    return change(x,3,lambda d:d["readbacks"][role].update(bytes=len(b),sha256=m.sha(b)))
def status(m,c,x):return m.rehearse(c,*x)
def candidate(r):return r.get("plannedLocalArgument",{}).get("value")
def not_actual(r):
    assert r["rehearsalOnly"] is True and r["actualHostObservationIndependentlyProved"] is False
    assert r["actualBindPerformed"] is False and r["actualPortReservation"] is False and r["actualPostgresStarted"] is False
    assert r["actualWorkflowApplied"] is False and r["dispatchAllowed"] is False and r["actualDispatchPerformed"] is False
    assert r["formalBindingCount"]==0

def tests(m,c,base_metadata,old619=None,policy609=None):
    plan=c[2];base=json.loads(base_metadata)
    proposed=copy.deepcopy(base)
    active=0
    for row in proposed["postgresql"]:
        if row["major"] in m.MAJORS:row["testPort"]=15432;active+=1
    assert active==5 and next(r for r in proposed["postgresql"] if r["major"]==14)["testPort"]==55432
    assert all({k:v for k,v in a.items() if k!="testPort"}=={k:v for k,v in b.items() if k!="testPort"}
               for a,b in zip(base["postgresql"],proposed["postgresql"]))
    no_port=old_hold=planned=0
    for row in plan["actions"]:
        if row["kind"]=="BUILD_COMPARE":
            r=m.rehearse(c,make_frame(row,"BUILD_COMPARE"));not_actual(r)
            assert r["status"]=="NOT_APPLICABLE_BUILD_ONLY" and candidate(r) is None
            no_port+=1;mode="BOUNDED_RUNTIME_WITNESS"
        else:mode="BRIDGE_WITNESS"
        r=status(m,c,case(m,row,mode,base));not_actual(r)
        assert r["status"]=="HOLD_NO_ELIGIBLE_DECLARED_PG_PORT" and candidate(r) is None
        old_hold+=1
        r=status(m,c,case(m,row,mode,proposed));not_actual(r)
        assert r["status"]=="REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED" and candidate(r)==15432
        planned+=1
    row=next(r for r in plan["actions"] if r["kind"]=="BUILD_COMPARE")
    mode="BOUNDED_RUNTIME_WITNESS"
    good=case(m,row,mode,proposed)
    # No current standard route / real host/observation given.
    negatives=[]
    def deny(label,fn):
        try:fn()
        except (m.Hold,ValueError,TypeError,KeyError,StopIteration):
            negatives.append(label)
        else:raise AssertionError("unexpected accepted:"+label)
    deny("runtime_frame_without_actual_input_bundle",lambda:m.rehearse(c,good[0]))
    deny("duplicate_JSON",lambda:m.parse(b'{"slot_key":"one","slot_key":"two"}'))
    deny("nonfinite_JSON",lambda:m.parse(b'{"port":NaN}'))
    deny("wrong_mode",lambda:status(m,c,change(copy.deepcopy(good),0,lambda d:d.update(mode="BRIDGE_WITNESS"))))
    deny("wrong_runtime_scope",lambda:status(m,c,change(copy.deepcopy(good),0,lambda d:d.update(scope="wrong"))))
    deny("unreviewed_ordinary_slot",lambda:status(m,c,change(copy.deepcopy(good),0,lambda d:d.update(slot_key="q3c|15"))))
    deny("duplicated_metadata_major",lambda:m.metadata_value({"schemaVersion":1,"postgresql":proposed["postgresql"]+[proposed["postgresql"][1]]},row["pg_major"],row["pg_version"]))
    deny("missing_active_major",lambda:m.metadata_value({"schemaVersion":1,"postgresql":proposed["postgresql"][:-1]},row["pg_major"],row["pg_version"]))
    for p in (True,15432.0,"15432",1023,65536):
        deny("invalid_port_"+repr(p),lambda p=p:m.port(p))
    deny("unbound_frame_route",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(frameSha256="a"*64))))
    deny("unbound_metadata_route",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(metadataSha256="a"*64))))
    deny("route_has_text_only_guard",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:(d.pop("consumerPortPolicy"),d.update(guardText="if 49152 through 65535")))))
    deny("route_permits_implicit_fallback",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(consumerPortPolicy="LOCAL_FALLBACK_ALLOWED"))))
    deny("common_undeclared_alternate",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(declaredPorts=[15432,15433]))))
    deny("dynamic_bind_zero",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(declaredPorts=[0]))))
    deny("argument_injection",lambda:status(m,c,change(copy.deepcopy(good),2,lambda d:d.update(argumentName="PGPORT; run"))))
    deny("observation_unbound_frame",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d.update(frameSha256="b"*64))))
    deny("unreviewed_normalized_output",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d.update(normalizedObservationIndependentlyReviewed=False))))
    deny("missing_readback_role",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["readbacks"].pop("dynamicport"))))
    deny("nonzero_readback_exit",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["readbacks"]["dynamicport"].update(exitCode=1))))
    deny("bool_readback_exit",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["readbacks"]["dynamicport"].update(exitCode=False))))
    deny("unreviewed_output_format",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["readbacks"]["dynamicport"].update(formatReviewed=False))))
    bad=copy.deepcopy(good);bad[4]["dynamicport"]=b"changed"
    deny("raw_digest_mismatch",lambda:status(m,c,bad))
    deny("empty_dynamic_observation",lambda:status(m,c,replace_read(m,copy.deepcopy(good),"dynamicport",b"")))
    deny("unobserved_template_null",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(dynamicIntervals=None))))
    deny("null_exclusion_not_equivalent_empty",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(excludedIntervals=None))))
    deny("wrong_network_family",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(family="IPv6"))))
    deny("wrong_network_protocol",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(protocol="UDP"))))
    deny("range_reversed",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(dynamicIntervals=[[65535,49152]]))))
    deny("range_end_overflow",lambda:status(m,c,change(copy.deepcopy(good),3,lambda d:d["snapshot"].update(dynamicIntervals=[[49152,65536]]))))
    # Exact-known strict smoke ports and former local fallback paths are not
    # inferred from script comments. Their real private source changes remain
    # out of scope; review the typed caller contract only.
    r=json.loads(good[2])
    for ext in sorted(m.STRICT_SMOKE):
        deny("unsynced_strict_"+ext,lambda ext=ext:m.route_candidates(ext,{**r,"strictPort":55432},15432))
        deny("unobserved_strict_"+ext,lambda ext=ext:m.route_candidates(ext,{**r,"strictPort":None},15432))
        assert m.route_candidates(ext,{**r,"strictPort":15432},15432)==([15432],[])
    for ext in sorted(m.FORMER_LOCAL_FALLBACK):
        deny("old_fallback_"+ext,lambda ext=ext:m.route_candidates(ext,{**r,"consumerPortPolicy":"LOCAL_FALLBACK_ALLOWED"},15432))
        assert m.route_candidates(ext,r,15432)==([15432],[])
    decisions=[]
    for name,index,fn,want in [
        ("actual_dynamic_relocated",3,lambda d:d["snapshot"].update(dynamicIntervals=[[15000,16000]]),None),
        ("actual_excluded_boundary",3,lambda d:d["snapshot"].update(excludedIntervals=[[15432,15432]]),None),
        ("actual_local_occupied",3,lambda d:d["snapshot"].update(localTcpPorts=[15432]),None),
        ("other_owned_port",2,lambda d:d.update(otherOwnedPorts=[15432]),None),
        ("adjacent_range",3,lambda d:d["snapshot"].update(excludedIntervals=[[15433,15435]]),15432),
    ]:
        x=change(copy.deepcopy(good),index,fn);r=status(m,c,x);not_actual(r);assert candidate(r)==want
        decisions.append(name)
    x=replace_read(m,copy.deepcopy(good),"localTcpPorts",b"");assert candidate(status(m,c,x))==15432
    x=replace_read(m,copy.deepcopy(good),"excludedportrange",b"");assert candidate(status(m,c,x))==15432
    for role,key in (("localTcpPorts","localTcpPorts"),("excludedportrange","excludedIntervals")):
        x=replace_read(m,copy.deepcopy(good),role,b"")
        change(x,3,lambda d:d["snapshot"].update({key:[15432] if key=="localTcpPorts" else [[15432,15432]]}))
        deny("empty_raw_with_nonempty_"+role,lambda x=x:status(m,c,x))
    extra=case(m,row,mode,proposed,"OWNED_CLUSTER",[49152,15432,15433])
    change(extra,2,lambda d:d.update(otherOwnedPorts=[15432]))
    assert candidate(status(m,c,extra))==15433
    deny("duplicate_extra_candidates",lambda:status(m,c,change(copy.deepcopy(extra),2,lambda d:d.update(declaredPorts=[15432,15432]))))
    # Inclusive boundary proof with the actual locked policy. No host bind.
    boundary=[]
    for p,want in ((1024,1024),(49151,49151),(49152,None),(65535,None)):
        x=case(m,row,mode,proposed,"OWNED_CLUSTER",[p]);actual=candidate(status(m,c,x))
        assert actual==want
        boundary.append(p)
    return {"fixtureOnly":True,"buildOnlyNoPortRows":no_port,"oldActualMetadataRuntimeRowsHeld":old_hold,
            "proposedMetadataFixtureOnlyCandidates":planned,"strictSyncFixturePositive":3,"fallbackRemovalFixturePositive":3,
            "negativeCases":negatives,"declaredCandidateDecisionCases":decisions,"emptyReviewedEnumerationsAllowed":2,
            "declaredExtraSecondarySelected":1,"inclusiveBoundaryCases":len(boundary),"actualHostAdmissions":0,
            "actualBind":0,"dispatches":0,"formalBindingCount":0}

def cross_reports(m,c,g,p,good,summaries):
    results=[]
    for name,report in summaries:
        b=raw(report)
        # Even if the actual raw digest fields are syntactically linked, a
        # known standalone static scan/summary cannot supply a host reading.
        x=replace_read(m,copy.deepcopy(good),"dynamicport",b)
        try:status(m,c,x)
        except m.Hold as e:assert str(e)=="STATIC_PGPORT_REPORT_NOT_HOST_READBACK"
        else:raise AssertionError("static scan accepted:"+name)
        results.append(name)
    snapshot={"platform":"Windows","family":"IPv4","protocol":"TCP","dynamicIntervals":[[49152,65535]],"excludedIntervals":[],"localTcpPorts":[]}
    static=[g.evaluate_port(15432),g.evaluate_port(55432),g.evaluate_port(1023),p.select([15432],snapshot,[]),p.select([65535],snapshot,[])]
    for i,report in enumerate(static):
        try:status(m,c,replace_read(m,copy.deepcopy(good),"localTcpPorts",raw(report)))
        except m.Hold as e:assert str(e)=="STATIC_PGPORT_REPORT_NOT_HOST_READBACK"
        else:raise AssertionError("static candidate accepted")
    return {"staticLexicalSummarySubstitutionsDenied":len(results),"standaloneStaticCandidateSubstitutionsDenied":len(static),
            "names":results,"actualHostAdmissions":0,"actualBind":0,"dispatches":0}

def cli_boundary_tests(m,c,base_metadata):
    import sys
    import contextlib
    import io
    row=next(r for r in c[2]["actions"] if r["kind"]=="BUILD_COMPARE");mode="BOUNDED_RUNTIME_WITNESS"
    base=json.loads(base_metadata);proposed=copy.deepcopy(base)
    for r in proposed["postgresql"]:
        if r["major"] in m.MAJORS:r["testPort"]=15432
    def run(frame,bundle=None,bad_roles=False):
        files={"/fixture/frame":frame};reads=[]
        argv=["entry","--reviewed-inputs","/fixture/reviewed","--frame","/fixture/frame"]
        if bundle:
            _,metadata,route,observation,rb=bundle
            files.update({"/fixture/metadata":metadata,"/fixture/route":route,"/fixture/observation":observation})
            rolepaths={k:"/fixture/raw-"+k for k in rb}
            if bad_roles:rolepaths["unexpected"]="/fixture/unrelated"
            files["/fixture/readbacks"]=raw(rolepaths)
            for k,b in rb.items():files[rolepaths[k]]=b
            argv+=["--metadata","/fixture/metadata","--route","/fixture/route","--observation","/fixture/observation","--bound-readbacks","/fixture/readbacks"]
        def fake_read(path,empty_ok=False):
            reads.append(str(path));return files[str(path)]
        original_read=m.exact_read;original_load=m.load_contract;original_argv=sys.argv
        try:
            m.exact_read=fake_read;m.load_contract=lambda _:c;sys.argv=argv
            stdout=io.StringIO()
            with contextlib.redirect_stdout(stdout):code=m.main()
        finally:
            m.exact_read=original_read;m.load_contract=original_load;sys.argv=original_argv
        result=json.loads(stdout.getvalue());not_actual(result)
        return code,result,reads
    good=case(m,row,mode,proposed);old=case(m,row,mode,base)
    cases=[
        (make_frame(row,"BUILD_COMPARE"),None,False,0,"NOT_APPLICABLE_BUILD_ONLY"),
        (good[0],None,False,2,"HOLD_PGPORT_ENTRY_REHEARSAL"),
        (good[0],good,False,0,"REHEARSAL_CANDIDATE_ONLY_NOT_RESERVED"),
        (old[0],old,False,2,"HOLD_NO_ELIGIBLE_DECLARED_PG_PORT"),
        (good[0],good,True,2,"HOLD_PGPORT_ENTRY_REHEARSAL"),
    ]
    for f,b,bad,want,expected in cases:
        code,r,reads=run(f,b,bad)
        assert code==want and r["status"]==expected
        if bad:assert "/fixture/unrelated" not in reads and not any("/fixture/raw-" in x for x in reads)
    return {"fixtureCLIEntryCases":len(cases),"unexpectedRoleFilesNotRead":True,"actualHostAdmissions":0,"dispatches":0}

import fnmatch
class MP:
 files={};dirs=set()
 def __init__(self,a):self.p=pathlib.PurePosixPath(str(a))
 def __str__(self):return str(self.p)
 def __lt__(self,b):return str(self)<str(b)
 def __truediv__(self,x):return MP(self.p/x)
 def relative_to(self,x):return self.p.relative_to(x.p)
 def exists(self):return str(self) in MP.files or str(self) in MP.dirs
 def read_bytes(self):return MP.files[str(self)]
 def write_text(self,s,encoding='utf8'):MP.files[str(self)]=s.encode(encoding)
 def glob(self,pat):
  parts=pathlib.PurePosixPath(pat).parts
  for key in sorted(MP.files):
   try:rel=pathlib.PurePosixPath(key).relative_to(self.p).parts
   except ValueError:continue
   if len(rel)==len(parts) and all(fnmatch.fnmatchcase(x,y) for x,y in zip(rel,parts)):yield MP(key)

def lexical_fixture_summaries(g):
    g.Path=MP
    def repo(meta,entry=None,smoke=None):
     MP.files={};MP.dirs={'/virtual','/virtual/metadata','/virtual/scripts','/virtual/extensions','/virtual/extensions/demo','/virtual/extensions/demo/tests'}
     root=MP('/virtual')
     (root/'metadata/postgresql.json').write_text(json.dumps({'postgresql':meta}))
     if entry is not None:(root/'scripts/install.ps1').write_text(entry)
     if smoke is not None:(root/'extensions/demo/tests/smoke-test.ps1').write_text(smoke)
     return g.validate_repository(root)[0]
    active=[{'major':k,'testPort':15432} for k in range(15,20)]
    smoke='param([int]$PgPort)\nWrite-Host $PgPort\n'
    guard='param([int]$TestPort)\nif ($TestPort -ge 49152 -and $TestPort -le 65535) { throw "dynamic" }\n"PGPORT=$TestPort"\n'
    cases=[
     ('comment-only guard',repo(active,'param([int]$TestPort)\n# reject 49152 through 65535\n"PGPORT=$TestPort"\n',smoke)),
     ('string-only guard',repo(active,'param([int]$TestPort)\nWrite-Host "reject 49152 to 65535"\n"PGPORT=$TestPort"\n',smoke)),
     ('valid multiline guard',repo(active,'param([int]$TestPort)\nif (($TestPort -ge 49152) -and\n ($TestPort -le 65535)) { throw "dynamic" }\n"PGPORT=$TestPort"\n',smoke)),
     ('empty repository',repo([])),('archive PG14',repo([{'major':14,'testPort':55432},*active],guard,smoke)),
     ('reversed fallback',repo(active,guard,'param([int]$PgPort)\nif ($PgPort -le 65535 -and $PgPort -ge 49152) { $PgPort = 15432 }\n')),
     ('lowercase variable',repo(active,guard,'param([int]$pgport)\nWrite-Host $pgport\n')),
     ('inline comment',repo(active,guard,'param([int]$PgPort)\n$PgPort = 15432 # -p 55432\n'))]
    assert cases[0][1]['governance']['repositoryGuardReadiness']=='PASS'
    assert cases[1][1]['governance']['repositoryGuardReadiness']=='PASS'
    assert cases[2][1]['counts']['entryScriptsMissingDynamicGuard']==1
    assert cases[3][1]['governance']['repositoryGuardReadiness']=='PASS'
    assert cases[4][1]['governance']['repositoryGuardReadiness']=='HOLD_NOT_YET_APPLIED'
    assert cases[5][1]['counts']['smokeFilesWithLocalFallback']==0
    assert cases[6][1]['counts']['smokeFilesWithPgPortReference']==0
    assert cases[7][1]['counts']['smokeFilesWithHardcodedDynamicPort']==1
    return cases

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--reviewed-inputs",type=pathlib.Path,required=True)
    a.add_argument("--public-baseline-metadata",type=pathlib.Path,required=True)
    a.add_argument("--pgport-scanner-619",type=pathlib.Path,required=True)
    a.add_argument("--policy-fixture-609",type=pathlib.Path,required=True)
    q=a.parse_args()
    root=pathlib.Path(__file__).resolve().parents[2]
    def mod(name,b):
        p=types.ModuleType(name);exec(compile(b,name,"exec"),p.__dict__);return p
    m=mod("current_port_rehearsal",(root/"scripts"/"rehearse-pgport-single-slot-entry.py").read_bytes())
    c=m.load_contract(q.reviewed_inputs)
    def fixed(path,blob):
        b=m.exact_read(path);assert m.git_blob(b)==blob,"wrong fixed public test input";return b
    base=fixed(q.public_baseline_metadata,"627b36bcc16aed6bef4a6ef0a56107379c2d25b2")
    g=mod("validator619",fixed(q.pgport_scanner_619,"179cd1dd050dbefe14711ee48953d7ca37254ad1"))
    fixture=fixed(q.policy_fixture_609,"f2b3b89c5573e493ea7388b093a3e14215b2b796").decode()
    # Use exact existing #609 test body with the already fixed imported module.
    fixture=fixture.replace('m=runpy.run_path(str(Path(__file__).resolve().parents[2]/"scripts/check-pgport-policy.py"))','m=policy.__dict__')
    d={"policy":c[0]};exec(compile(fixture,"fixture609-body","exec"),d)
    a=tests(m,c,base);cli=cli_boundary_tests(m,c,base)
    meta=json.loads(base)
    for r in meta["postgresql"]:
        if r["major"] in m.MAJORS:r["testPort"]=15432
    row=next(r for r in c[2]["actions"] if r["kind"]=="BUILD_COMPARE")
    good=case(m,row,"BOUNDED_RUNTIME_WITNESS",meta)
    cross=cross_reports(m,c,g,c[0],good,lexical_fixture_summaries(g))
    for name in m.PIN:
        try:m.verify_object(name,m.exact_read(q.reviewed_inputs/name)+b" ")
        except m.Hold:pass
        else:raise AssertionError("tampered pinned input")
    print(json.dumps({"fixedInputs":3,"tamperedFixedInputsRejected":3,"test":a,"cross":cross,"cli":cli,
                      "existing609NumericCases":len(d["cases"]),"existing609NegativeCases":len(d["neg"]),
                      "actualHostAdmissions":0,"actualBind":0,"dispatches":0,"formalBindingCount":0},sort_keys=True))

if __name__=="__main__":main()
