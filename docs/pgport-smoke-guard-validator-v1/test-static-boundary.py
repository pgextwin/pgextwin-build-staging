#!/usr/bin/env python3
"""Offline static PGPORT scanner boundary regression.

All scripts in the rejection/normal fixtures are inert text in an in-memory
repository. No PowerShell, Windows API, bind, server, workflow or real
metadata edit is carried out. An optional retained source tree scan is
read-only and reports only aggregate facts, never private source lines.
"""
import argparse
import contextlib
import copy
import fnmatch
import hashlib
import json
from pathlib import Path, PurePosixPath
import types
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"scripts/validate-pgport-smoke-guard.py"
VROOT="/fixture"
CENTRAL=[{"major":i,"minor":v,"testPort":15432} for i,v in (
    (15,"15.20"),(16,"16.16"),(17,"17.12"),(18,"18.7"),(19,"19.0"))]
GUARD="param([int]$TestPort)\nif ($TestPort -ge 49152 -and $TestPort -le 65535) { throw 'dynamic' }\n\"PGPORT=$TestPort\"\n"
SMOKE="param([int]$PgPort)\nWrite-Host $PgPort\n"


def need(ok,reason):
    if not ok:raise AssertionError(reason)


def module(name,data):
    m=types.ModuleType(name);exec(compile(data,name,"exec"),m.__dict__);return m


class MemoryRepo:
    def __init__(self):
        self.files={}
        self.dirs={VROOT}

    def path(self,value):
        repo=self
        class VPath:
            def __init__(self,v):self.p=PurePosixPath(str(v))
            def __str__(self):return str(self.p)
            def __lt__(self,b):return str(self)<str(b)
            def __truediv__(self,x):return VPath(self.p/x)
            def relative_to(self,x):return self.p.relative_to(x.p)
            def exists(self):return str(self) in repo.files or str(self) in repo.dirs
            def is_dir(self):return str(self) in repo.dirs
            def mkdir(self,parents=False,exist_ok=False):
                repo.dirs.add(str(self))
                if parents:repo.dirs.update(str(i) for i in self.p.parents)
            def write_text(self,s,encoding="utf-8"):
                repo.files[str(self)]=s.encode(encoding)
            def read_bytes(self):return repo.files[str(self)]
            def glob(self,pat):
                parts=PurePosixPath(pat).parts
                for key in sorted(repo.files):
                    try:rel=PurePosixPath(key).relative_to(self.p).parts
                    except ValueError:continue
                    if len(rel)==len(parts) and all(fnmatch.fnmatchcase(x,y) for x,y in zip(rel,parts)):
                        yield VPath(key)
        return VPath(value)

    @contextlib.contextmanager
    def for_module(self,m):
        with patch.object(m,"Path",side_effect=self.path),patch.object(
                m.tempfile,"TemporaryDirectory",side_effect=lambda:contextlib.nullcontext(VROOT)):
            yield

    def fixture(self,rows,entry=GUARD,smoke=SMOKE,schema=1):
        root=self.path(VROOT)
        for name in ("metadata","scripts","extensions/demo/tests"):
            (root/name).mkdir(parents=True)
        meta={"postgresql":rows}
        if schema is not None:meta["schemaVersion"]=schema
        (root/"metadata/postgresql.json").write_text(json.dumps(meta))
        if entry is not None:(root/"scripts/install.ps1").write_text(entry)
        if smoke is not None:(root/"extensions/demo/tests/smoke-test.ps1").write_text(smoke)
        return root


def scan(m,rows,entry=GUARD,smoke=SMOKE,schema=1):
    repo=MemoryRepo()
    root=repo.fixture(rows,entry,smoke,schema)
    baseline=dict(repo.files)
    with repo.for_module(m):
        s,d=m.validate_repository(root)
    need(repo.files==baseline,"virtual repository mutated")
    return s,d


def hold(summary):
    need(summary["governance"]["repositoryGuardReadiness"]=="HOLD_NOT_YET_APPLIED"
         and summary["governance"]["actualGuardProved"] is False
         and summary["governance"]["validatorExecutionStatus"]=="PASS_VALIDATOR_EXECUTED_FINDINGS_RECORDED"
         and summary["governance"]["formalBindingSlots"]==0
         and summary["policy"]["windowsHostObserved"] is False
         and summary["policy"]["liveNetshExecuted"] is False,
         "static findings promoted to actual guard")


def self_test(m):
    repo=MemoryRepo()
    with repo.for_module(m):
        r=m.run_self_test()
    need(r["selfTest"]=="PASS" and len(r["cases"])==8,"existing scanner self-tests")


def run_tests(m,prior=None,retained_root=None,boundary=None):
    self_test(m)
    if prior:self_test(prior)
    float_major=copy.deepcopy(CENTRAL);float_major[0]["major"]=15.0
    comment_guard="param([int]$TestPort)\n# reject 49152 through 65535\n\"PGPORT=$TestPort\"\n"
    string_guard="param([int]$TestPort)\nWrite-Host '49152 through 65535'\n\"PGPORT=$TestPort\"\n"
    unrelated_guard="param([int]$TestPort)\n$first=49152; $last=65535\n\"PGPORT=$TestPort\"\n"
    comment_smoke="# $PgPort\nWrite-Host 'no port use'\n"
    reversed_fallback="param([int]$PgPort)\nif ($PgPort -le 65535 -and $PgPort -ge 49152) { $PgPort = 15432 }\n"
    false_cases=[
        ("empty_scan",[],None,None,1,False),
        ("duplicate_major",CENTRAL+[CENTRAL[0]],GUARD,SMOKE,1,False),
        ("missing_major",CENTRAL[:-1],GUARD,SMOKE,1,False),
        ("float_major",float_major,GUARD,SMOKE,1,False),
        ("missing_schema",CENTRAL,GUARD,SMOKE,None,False),
        ("comment_guard",CENTRAL,comment_guard,SMOKE,1,True),
        ("string_guard",CENTRAL,string_guard,SMOKE,1,True),
        ("unrelated_constants",CENTRAL,unrelated_guard,SMOKE,1,True),
        ("comment_smoke",CENTRAL,GUARD,comment_smoke,1,True),
        ("no_entry_or_smoke",CENTRAL,None,None,1,True),
        ("reversed_fallback",CENTRAL,GUARD,reversed_fallback,1,True),
    ]
    for name,rows,entry,smoke,schema,coverage in false_cases:
        if prior:
            old,_=scan(prior,rows,entry,smoke,schema)
            need(old["governance"]["repositoryGuardReadiness"]=="PASS",
                 "prior unsupported readiness not reproduced: "+name)
        s,d=scan(m,rows,entry,smoke,schema)
        hold(s)
        need(s["counts"]["metadataCentralMajorCoverageComplete"] is coverage,"wrong coverage: "+name)
        need(s["governance"]["staticFindingClassification"]=="LEXICAL_FINDINGS_OR_INCOMPLETE_COVERAGE"
             or name in ("string_guard","unrelated_constants"),"qualified lexical state: "+name)
        if name=="comment_guard":
            need(s["counts"]["entryScriptsMissingDynamicGuard"]==1
                 and d["entryScripts"][0]["hasDynamicRangeGuard"] is False,"comment guard")
        if name in ("string_guard","unrelated_constants"):
            need(s["counts"]["entryScriptsBoundaryTextUnverified"]==1
                 and d["entryScripts"][0]["hasDynamicRangeGuard"] is False,"text is not guard")
        if name=="comment_smoke":
            need(s["counts"]["smokeFilesWithoutPgPortReference"]==1,"comment is not proof of port reference")
        if name=="reversed_fallback":
            need(s["counts"]["smokeFilesWithLocalFallback"]==1,"reversed lexical fallback")

    multiline="param([int]$TestPort)\nif (($TestPort -ge 49152) -and\n ($TestPort -le 65535)) { throw 'dynamic' }\n"
    s,d=scan(m,CENTRAL,multiline)
    hold(s)
    need(s["counts"]["entryScriptsMissingDynamicGuard"]==0
         and s["counts"]["entryScriptsBoundaryTextUnverified"]==1
         and d["entryScripts"][0]["hasDynamicRangeGuard"] is False,
         "multiline markers not mislabelled as absent or proved")
    if prior:
        old,_=scan(prior,CENTRAL,multiline)
        need(old["counts"]["entryScriptsMissingDynamicGuard"]==1,"old multiline lexical false absence")
    lowercase="param([int]$pgport)\nWrite-Host $pgport\n"
    s,_=scan(m,CENTRAL,GUARD,lowercase);hold(s)
    need(s["counts"]["smokeFilesWithPgPortReference"]==1,"case-insensitive reference")
    if prior:
        old,_=scan(prior,CENTRAL,GUARD,lowercase)
        need(old["counts"]["smokeFilesWithPgPortReference"]==0,"old case-sensitive false absence")
    archived=[{"major":14,"minor":"14.24","testPort":55432},*CENTRAL]
    s,_=scan(m,archived);hold(s)
    need(s["counts"]["metadataCentralMajorCoverageComplete"] is True
         and s["counts"]["metadataCentralActiveRowsFailed"]==0
         and s["counts"]["metadataRowsFailedDynamicRange"]==1
         and s["governance"]["staticFindingClassification"]=="NO_MATCHED_LEXICAL_FINDINGS_NOT_PROOF",
         "archive PG14 not a central readiness claim")
    s,d=scan(m,CENTRAL);hold(s)
    need(s["governance"]["staticFindingClassification"]=="NO_MATCHED_LEXICAL_FINDINGS_NOT_PROOF"
         and s["counts"]["entryScriptsBoundaryTextUnverified"]==1
         and s["counts"]["smokeFilesNoMatchedLexicalFindings"]==1
         and d["entryScripts"][0]["passed"] is False
         and d["smokeFiles"][0]["actualGuardProved"] is False,
         "clean lexical finding state without real guard assertion")
    actual=None
    if retained_root is not None:
        new_s,_=m.validate_repository(retained_root);hold(new_s)
        old_s,_=prior.validate_repository(retained_root) if prior else (None,None)
        # No source lines, paths or arbitrary metadata are published.
        actual={
            "newCounts":new_s["counts"],"newGuardReadiness":new_s["governance"]["repositoryGuardReadiness"],
            "oldCounts":old_s["counts"] if old_s else None,
            "oldGuardReadiness":old_s["governance"]["repositoryGuardReadiness"] if old_s else None,
            "realSourceFilesWritten":0,
        }
        if old_s:
            need(old_s["candidatePortChecks"]==new_s["candidatePortChecks"]
                 and old_s["counts"]["metadataRowsTotal"]==new_s["counts"]["metadataRowsTotal"]
                 and old_s["counts"]["metadataRowsFailedDynamicRange"]==new_s["counts"]["metadataRowsFailedDynamicRange"],
                 "actual static port criteria changed")
    cross=0
    if boundary is not None:
        # Preserve the existing #622 rejection of both standalone schemas.
        # Only synthetic scan output is used; no new actual receipt is read.
        fresh_s,fresh_d=scan(m,CENTRAL)
        for value in (fresh_s,fresh_d):
            try:
                boundary.reject_static_pgport_isolation(json.dumps(value).encode())
            except ValueError as e:
                need(str(e)=="STATIC_PGPORT_REPORT_IS_NOT_ACTUAL_ISOLATION_RECEIPT",
                     "unexpected existing integration boundary result")
            else:raise AssertionError("static scan promoted to actual isolation")
            cross+=1
    return {"oldUnsupportedReadinessCasesReproduced":len(false_cases) if prior else None,
            "correctedUnsupportedReadinessCasesHeld":len(false_cases),
            "knownLexicalFalseAbsenceCorrections":2,
            "archiveAndCleanStaticBoundaryCases":2,
            "originalSelfTestGroupsPassed":8,
            "fixedChecksPassed":len(false_cases)+2+2+8+int(actual is not None)+cross,
            "existing622StaticIsolationBoundaryDenials":cross,
            "oldSelfTestGroupsPassed":8 if prior else None,
            "actualRetainedReadOnlyScan":actual,
            "guardActuallyApplied":0,"actualWindowsObservations":0,
            "formalBindingCount":0}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script",type=Path,default=SCRIPT)
    p.add_argument("--prior-script",type=Path)
    p.add_argument("--retained-root",type=Path)
    p.add_argument("--reviewed-622",type=Path)
    a=p.parse_args()
    m=module("current",a.script.read_bytes())
    prior=module("prior",a.prior_script.read_bytes()) if a.prior_script else None
    boundary=None
    if a.reviewed_622:
        b=a.reviewed_622.read_bytes()
        need(hashlib.sha256(b).hexdigest()=="f18d5ced499c3f2b3d1976c0077fa89191e8c2780526c280d646c6e1a7b2b89f",
             "not exact #622 isolation boundary")
        boundary=module("reviewed_622",b)
    print(json.dumps(run_tests(m,prior,a.retained_root,boundary),sort_keys=True))


if __name__=="__main__":main()
