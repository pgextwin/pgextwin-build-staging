#!/usr/bin/env python3
"""Offline #616 component identity and archive-boundary regression.
Uses the exact #599 retained originals, never modifies them. All intentionally
altered archives and current-shaped identities are synthetic memory fixtures;
the ordinary package validator, genuine producer and final admission remain
separate. No extraction/network/runtime/writes.
"""
import argparse
import copy
import contextlib
import hashlib
import io
import json
import pathlib
import stat
import sys
import types
import unittest
from unittest.mock import patch as mock_patch
import zipfile

PARENT_BLOB="76e0474a97e95bb456405f0c6962680ae04b68a4"
UNIT_BLOB="49b71cff0e0ec6afe9ba901e1cbdf67eb0bedcba"
REVIEW_BLOB="565465046135bdf66a9599688ad96f2b9b2c3269"

def blob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()

def module(name,raw):
    m=types.ModuleType(name)
    exec(compile(raw,name+".py","exec"),m.__dict__)
    return m

class MemoryZip:
    def __init__(self,raw):self.raw=raw
    def open(self,mode):
        assert mode=="rb"
        return io.BytesIO(self.raw)

def archive(files,modes=None):
    modes=modes or {}
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w",compression=zipfile.ZIP_DEFLATED) as z:
        for name,content in files.items():
            if name in modes:
                info=zipfile.ZipInfo(name)
                info.create_system=3
                info.external_attr=modes[name]<<16
                z.writestr(info,content)
            else:z.writestr(name,content)
    return b.getvalue()

def run(old_raw,new_raw,unit_raw,review_raw,paths):
    assert blob(old_raw)==PARENT_BLOB and blob(unit_raw)==UNIT_BLOB and blob(review_raw)==REVIEW_BLOB
    old=module("old616",old_raw);new=module("corrected616",new_raw)
    assert set(paths)=={"15","16","17","18","19"}
    fixtures={};old_labels=0;normal=0;changed=0;missing=0;prior_denials=0
    actual_count=0;members=0
    for pg in (15,16,17,18,19):
        row=old.read_locked_review(review_raw,pg)
        assert row==new.read_locked_review(review_raw,pg)
        path=pathlib.Path(paths[str(pg)])
        assert path.is_absolute() and path.is_file() and not path.is_symlink()
        outer=path.read_bytes()
        supply=row["historicalSupply"]
        assert old.describe_bytes(outer)=={"bytes":supply["bytes"],"sha256":supply["sha256"]}
        with zipfile.ZipFile(io.BytesIO(outer)) as z:
            assert z.testzip() is None and len(z.namelist())==3
            inner=z.read(f"plpgsql_check-v2.12.1-pg{pg}-windows-x64.zip")
        assert old.describe_bytes(inner)==row["oldInner"]
        with zipfile.ZipFile(io.BytesIO(inner)) as z:
            assert z.testzip() is None and len(z.namelist())==7
            files={n:z.read(n) for n in z.namelist()}
        assert all(old.describe_bytes(files[k])==v for k,v in row["unchangedMembers"].items())
        assert old.describe_bytes(files["PACKAGE-INFO.txt"])==row["originalText"]
        meta=json.loads(files["PACKAGE-INFO.json"])
        identity={"packagingCommit":meta["source"]["packagingCommit"],
                  "buildCommit":meta["buildInfrastructure"]["commit"],
                  "packagingRepository":meta["source"]["packagingRepository"],
                  "buildRepository":meta["buildInfrastructure"]["repository"],
                  "testedVersion":meta["postgresql"]["testedVersion"],
                  "run":meta["workflowRun"]["id"],"attempt":meta["workflowRun"]["attempt"]}
        def inspect(m,raw,pg=pg,identity=identity):
            d=m.describe_bytes(raw)
            return m.inspect(MemoryZip(raw),pg,row,{**identity,"zipBytes":d["bytes"],"zipSha256":d["sha256"]})
        # Old artifact still not a corrected package. Repack changed label
        # solely in scratch fixture; retain its historical identity.
        for m in (old,new):
            try:inspect(m,inner)
            except ValueError:pass
            else:raise AssertionError("historic label accepted")
        old_labels+=1
        before=files["PACKAGE-INFO.txt"]
        old_line=b"License:             BSD 3-Clause; see LICENSE"
        assert before.count(old_line)==1
        files["PACKAGE-INFO.txt"]=before.replace(old_line,new.PLPGSQL_DISPLAY.encode())
        assert old.describe_bytes(files["PACKAGE-INFO.txt"])==row["rehearsalText"]
        scratch=archive(files)
        for m in (old,new):
            x=inspect(m,scratch)
            assert x["status"]=="MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE" and x["formalBindingCount"]==0
            assert x["installComparisonToHistoricalReference"]=="SAME_MEMBER_PATHS_AND_BYTES"
        normal+=1
        prior_denials+=1  # the old label already tested for both implementations
        previous_cases=[
            (archive({**files,"LICENSE":files["LICENSE"]+b"fixture-delta"}),{}),
            (archive({k:v for k,v in files.items() if k!="UPSTREAM-README.md"}),{}),
            (archive({**files,"PACKAGE-INFO.txt":files["PACKAGE-INFO.txt"]+new.PLPGSQL_DISPLAY.encode()+b"\r\n"}),{}),
            (scratch,{"run":identity["run"]+1}),
            (scratch,{"zipSha256":"0"*64}),
        ]
        for raw,overrides in previous_cases:
            for m in (old,new):
                d=m.describe_bytes(raw)
                try:m.inspect(MemoryZip(raw),pg,row,{**identity,"zipBytes":d["bytes"],"zipSha256":d["sha256"],**overrides})
                except ValueError:pass
                else:raise AssertionError("prior component negative accepted")
            prior_denials+=1
        name=next(n for n in files if n.startswith("lib/"))
        modified=archive({**files,name:files[name]+b"fixture-change"})
        absent=archive({k:v for k,v in files.items() if k!=name})
        for m in (old,new):
            assert inspect(m,modified)["installComparisonToHistoricalReference"]=="CHANGED_REVIEW_EXISTING_RETEST_RULE"
            assert inspect(m,absent)["installComparisonToHistoricalReference"]=="MISSING_REQUIRED_INSTALL_MEMBER_RETURN_TO_PACKAGE_VALIDATOR"
        changed+=1;missing+=1
        assert path.read_bytes()==outer
        fixtures[pg]=(row,files,identity,meta);actual_count+=1;members+=len(files)
    row,files,identity,meta=fixtures[15]
    results=[]
    def review(m,raw,idchange=None,pg=15):
        fact=m.describe_bytes(raw)
        ident={**identity,"zipBytes":fact["bytes"],"zipSha256":fact["sha256"]}
        if idchange:ident.update(idchange(fact))
        return m.inspect(MemoryZip(raw),pg,row,ident)
    def reject(label,raw,idchange=None,pg=15):
        prior=review(old,raw,idchange,pg)
        assert prior["status"]=="MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE" and prior["formalBindingCount"]==0,label
        try:review(new,raw,idchange,pg)
        except ValueError as e:
            results.append({"case":label,"old":"COMPONENT_MATCH","fixed":"REJECT","reason":str(e)})
        else:raise AssertionError("corrected reader accepted "+label)
    def rewrote(fn):
        m=copy.deepcopy(meta);fn(m)
        return archive({**files,"PACKAGE-INFO.json":json.dumps(m).encode()})
    def label_add(line):
        return archive({**files,"PACKAGE-INFO.txt":files["PACKAGE-INFO.txt"]+b"\r\n"+line+b"\r\n"})
    good=archive(files)
    reject("embedded PG major float",rewrote(lambda m:m["postgresql"].update(major=15.0)))
    reject("embedded run ID float",rewrote(lambda m:m["workflowRun"].update(id=float(identity["run"]))))
    reject("embedded attempt boolean true",rewrote(lambda m:m["workflowRun"].update(attempt=True)))
    reject("embedded attempt float",rewrote(lambda m:m["workflowRun"].update(attempt=1.0)))
    reject("programmatic PG key float",good,pg=15.0)
    reject("programmatic ZIP size float",good,lambda f:{"zipBytes":float(f["bytes"])})
    reject("programmatic run ID float",good,lambda f:{"run":float(identity["run"])})
    reject("programmatic attempt boolean",good,lambda f:{"attempt":True})
    reject("programmatic zero run agrees with malformed package",rewrote(lambda m:m["workflowRun"].update(id=0)),lambda f:{"run":0})
    reject("programmatic malformed tested version agrees with malformed package",rewrote(lambda m:m["postgresql"].update(testedVersion=15.2)),lambda f:{"testedVersion":15.2})
    reject("empty build repository agrees with malformed package",rewrote(lambda m:m["buildInfrastructure"].update(repository="")),lambda f:{"buildRepository":""})
    reject("nonfinite package JSON NaN",rewrote(lambda m:m.update(fixtureExtra=float("nan"))))
    reject("nonfinite package JSON Infinity",rewrote(lambda m:m.update(fixtureExtra=float("inf"))))
    reject("contradictory lower-case license label",label_add(b"license: BSD fixture"))
    reject("contradictory indented license label",label_add(b" License: BSD fixture"))
    reject("contradictory label with space before colon",label_add(b"License : BSD fixture"))
    for name,label in (
        ("../fixture.dll","archive traversal alias"),
        ("lib\\fixture.dll","backslash runtime alias"),
        ("fixture:stream","alternate-stream path"),
        ("fixture. ","Windows trailing space/dot")):
        reject(label,archive({**files,name:b"fixture"}))
    reject("file-directory case alias",archive({**files,"duplicate/":b"","Duplicate":b"fixture"}))
    reject("file-parent prefix collision",archive({**files,"parent":b"fixture","parent/child":b"fixture"}))
    reject("source LICENSE special symlink mode",archive(files,{"LICENSE":stat.S_IFLNK|0o777}))
    reject("extra special FIFO mode",archive({**files,"fixture-fifo":b"fixture"},{"fixture-fifo":stat.S_IFIFO|0o600}))
    # Writer normalizes a NUL path, so change only two fixed-length fixture
    # file-name occurrences (local+central ZIP header) after writing.
    nul=archive({**files,"fixtureNULZZ":b"fixture"})
    assert nul.count(b"fixtureNULZZ")==2
    nul=nul.replace(b"fixtureNULZZ",b"fixture\0ULZZ")
    reject("NUL-truncated ZipInfo filename",nul)
    routes=[]
    for name in ("LIB/unmodeled.dll","share/Extension/unmodeled.sql","bin/unmodeled.dll"):
        raw=archive({**files,name:b"fixture"})
        before=review(old,raw);after=review(new,raw)
        assert before["installComparisonToHistoricalReference"]=="SAME_MEMBER_PATHS_AND_BYTES"
        assert after["installComparisonToHistoricalReference"]=="CHANGED_REVIEW_EXISTING_RETEST_RULE"
        assert after["additionalRuntimeMemberPaths"]==[name] and after["formalBindingCount"]==0
        routes.append({"case":name,"old":"SAME_MEMBER_PATHS_AND_BYTES","fixed":"CHANGED_REVIEW_EXISTING_RETEST_RULE"})
    # Valid explicit ordinary directory entry must not be mistaken for an
    # installed runtime file. No stricter declaration is added.
    directory=archive({**files,"lib/":b""})
    assert review(new,directory)["installComparisonToHistoricalReference"]=="SAME_MEMBER_PATHS_AND_BYTES"
    # Exercise the actual command-line entry, not an alternate algorithm.
    # Only replace Path with in-memory fixture files; argparse, locked review
    # SHA, embedded identity, actual ZIP comparison, exit/output all execute.
    def cli(m,raw,missing_input=None):
        fact=m.describe_bytes(raw)
        class Receipt:
            def read_bytes(self):
                if missing_input=="receipt":raise FileNotFoundError("fixture receipt absent")
                return review_raw
        class Package(MemoryZip):
            def open(self,mode):
                if missing_input=="package":raise FileNotFoundError("fixture package absent")
                return super().open(mode)
        prior_path=m.Path;stdout=io.StringIO();stderr=io.StringIO()
        m.Path=lambda p:{"fixture-receipt":Receipt(),"fixture-package":Package(raw)}[p]
        args=["verify-plpgsql-check-final-metadata.py","--pg","15","--review-receipt","fixture-receipt",
              "--zip","fixture-package","--zip-bytes",str(fact["bytes"]),"--zip-sha256",fact["sha256"],
              "--packaging-repository",identity["packagingRepository"],"--build-repository",identity["buildRepository"],
              "--packaging-commit",identity["packagingCommit"],"--build-commit",identity["buildCommit"],
              "--tested-version",identity["testedVersion"],"--run",str(identity["run"]),"--attempt",str(identity["attempt"])]
        try:
            with mock_patch.object(sys,"argv",args),contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
                code=m.main()
        finally:m.Path=prior_path
        return code,json.loads(stdout.getvalue()) if stdout.getvalue() else None
    cli_rejections=0
    for raw in (
        rewrote(lambda m:m["postgresql"].update(major=15.0)),
        rewrote(lambda m:m["workflowRun"].update(id=float(identity["run"]))),
        rewrote(lambda m:m["workflowRun"].update(attempt=True)),
        rewrote(lambda m:m["workflowRun"].update(attempt=1.0)),
    ):
        before_code,before=cli(old,raw);after_code,after=cli(new,raw)
        assert before_code==0 and before["status"]=="MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE"
        assert after_code==1 and after is None
        cli_rejections+=1
    raw=archive({**files,"LIB/unmodeled.dll":b"fixture"})
    b,prior=cli(old,raw);a,later=cli(new,raw)
    assert b==a==0 and prior["installComparisonToHistoricalReference"]=="SAME_MEMBER_PATHS_AND_BYTES"
    assert later["installComparisonToHistoricalReference"]=="CHANGED_REVIEW_EXISTING_RETEST_RULE" and later["formalBindingCount"]==0
    assert cli(new,good)[0]==0
    assert cli(new,good,"receipt")==cli(new,good,"package")== (1,None)
    # Existing synthetic 16-unit suite, same exact source; substitute only
    # its runpy file loader in this read-only environment, not test logic.
    unit=types.ModuleType("original_unit_replay")
    unit.__file__="/fixture/test-verify-plpgsql-check-final-metadata.py"
    code=unit_raw.decode()
    original='M = runpy.run_path(str(Path(__file__).with_name("verify-plpgsql-check-final-metadata.py")))'
    assert code.count(original)==1
    unit.M=new.__dict__
    exec(compile(code.replace(original,"# exact verifier loaded in memory"),"unit.py","exec"),unit.__dict__)
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(unit.ComponentTests)
    log=io.StringIO();out=unittest.TextTestRunner(stream=log).run(suite)
    assert out.wasSuccessful() and out.testsRun==16,log.getvalue()
    # No raw old ZIP or fixture bytes, originals/identity content or local
    # paths emitted; only case counts and statuses.
    return {"schema":"pgextwin.plpgsql-check-component-boundary-review/v1","fixtureOnly":True,
       "reproducedHardRejections":len(results),"reproducedRetestRoutingCorrections":len(routes),
       "hardRejections":results,"routingCorrections":routes,"actualHistoricalOriginalZipCount":actual_count,
       "actualHistoricalInnerMembersCompared":members,"historicalOldLabelDenied":old_labels,"existingFiveSlotNegativeDenials":prior_denials,
       "correctedScratchPositive":normal,"existingChangedRoutes":changed,"existingMissingRoutes":missing,
       "validDirectoryFixture":1,"existingUnitTestsPassed":out.testsRun,
       "cliRechecksOfSameDefects":cli_rejections,"cliRetestRouteRecheck":1,"cliValidFixture":1,"cliMissingInputsDenied":2,"actualFinalMetadataBindings":0,
       "formalBindingCount":0,"dispatches":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("old-script","fixed-script","parent-unit","review-receipt","historical-map"):
        p.add_argument("--"+name,type=pathlib.Path,required=True)
    q=p.parse_args()
    print(json.dumps(run(q.old_script.read_bytes(),q.fixed_script.read_bytes(),q.parent_unit.read_bytes(),
        q.review_receipt.read_bytes(),json.loads(q.historical_map.read_bytes())),indent=2,sort_keys=True))
if __name__=="__main__":main()
