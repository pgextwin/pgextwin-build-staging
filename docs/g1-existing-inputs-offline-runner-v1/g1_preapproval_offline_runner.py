"""Offline orchestration of existing G1 input fixtures; not an execution gate.

Supply local snapshots of the fixed commits under BUNDLE/<full HEAD>/<path>.
Only the manifest's pinned files are copied into an isolated temporary tree.
The runner has no fetch, installation, real-approval or cutover mode.
"""
import argparse
import collections
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
MANIFEST=HERE/"fixed-source-manifest.json"
MANIFEST_SHA="aa6e93fe09a899a5c1868b850cd79b2c746b422f514f53d8751f1a7d61b44cd9"
PHASE_HEAD="048c55ff904b30248ecfcfc6ac2cb1cbee0c264b"
ARCHIVE_HEAD="58da24f8c1da08f45dcdbcaaa99d1a734679d120"
CLI_HEAD="c1b2c203c5735770d57bcd15128af510e7b2b3dc"
CLI_BASE="cb69dec71895e6d49288a3dcc39a8495f72a3394"
STAGING="pgextwin/pgextwin-build-staging"
CATALOG="pgextwin/catalog-clean-candidate"
FIXED_GROUPS={
    "phase_b":(STAGING,PHASE_HEAD,1638),
    "archive":(STAGING,ARCHIVE_HEAD,1650),
    "patch_1640":(STAGING,"1ebc15769f007a8e8526087045b993d984ae01e4",1640),
    "patch_1644":(STAGING,"99444f52c4444f3845d78941d63b742450b97f03",1644),
    "patch_1646":(STAGING,"d932d298d0d85c401bbd19d9ca6ba2c2bb74eb97",1646),
    "cli":(CATALOG,CLI_HEAD,None)
}
ROLE_IDS={"legacy_build":1405931353,"clean_build":1512723678,
          "legacy_catalog":1405939279,"clean_catalog":1512723737}
C2="legacy_catalog.existing_pages_stop_observed"
CATEGORIES=("owner_batch_approval","pre_approval_measurable","phase_b_execution_time_observed")
JOIN_DIR="docs/g1-settings-action-join-v1"

class DiagnosticError(ValueError):
    pass

def require(condition,message):
    if not condition:raise DiagnosticError(message)

def digest(raw):return hashlib.sha256(raw).hexdigest()

def load_manifest(path=MANIFEST):
    raw=path.read_bytes()
    require(digest(raw)==MANIFEST_SHA,"manifest bytes changed")
    obj=json.loads(raw)
    require(obj["schema"]=="pgextwin.g1-preapproval-offline-runner-input/v1" and
            obj["purpose"]=="existing_input_integration_diagnostic_only","manifest scope")
    groups=obj["sources"]
    require(len(groups)==len(FIXED_GROUPS),"source group count")
    require({x["key"]:(x["repository"],x["head"],x["pr"]) for x in groups}==FIXED_GROUPS,
            "fixed source HEAD/PR mismatch")
    require(obj["existingFixtureDependency"]=={"name":"cryptography","version":"50.0.0","installByRunner":False},
            "existing fixture dependency changed")
    return obj

def checked_relative(root,relative):
    # Explicit paths only. Do not read arbitrary symlinks or outside the bundle.
    require(isinstance(relative,str) and re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*",relative)
            and not set(relative.split("/"))&{".",".."},"invalid pinned relative path")
    p=root
    for part in relative.split("/"):
        p=p/part
        require(not p.is_symlink(),"symlink is not a fixed source file")
    return p

def verify_bytes(raw,row):
    require(len(raw)==row["bytes"] and digest(raw)==row["sha256"],"fixed source bytes changed")
    # Verify the Git blob ID independently of the SHA256.
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest()
    require(blob==row["blobSha"],"fixed Git blob differs")

def materialize(bundle,isolated,manifest):
    roots={};count=0
    require(bundle.is_dir(),"local source bundle not supplied")
    for g in manifest["sources"]:
        source=checked_relative(bundle,g["head"])
        dest=isolated/g["key"]
        paths=set()
        for row in g["files"]:
            rel=row["path"]
            require(rel not in paths,"duplicate manifest file")
            paths.add(rel)
            raw=checked_relative(source,rel).read_bytes()
            verify_bytes(raw,row)
            target=checked_relative(dest,rel)
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(raw);count+=1
        roots[g["key"]]=dest
    return roots,count

def json_at(root,relative):return json.loads(checked_relative(root,relative).read_bytes())

def verify_partition(bound,manifest):
    # #1626 already classified the actual #1595 plan. Check the materialized
    # #1631 output against that mapping, not a second invented classification.
    tri=bound["existingPlannerTriageBinding"];owner=bound["ownerBatchDirectInput"]
    b=manifest["ownerBinding"]
    require(b["pr"]==1631 and b["head"]=="b351ed61431a55ae6ecf2234768ac5f664c22f1d" and
            b["triagePR"]==1626 and b["triageHead"]=="33f5c5a1701fa3d5300c9a4f53836f7026178e2a",
            "existing owner binding mismatch")
    require((b["freshnessRepositories"],b["freshnessFieldsMatch"],b["freshnessDrift"],b["freshnessNotSupplied"])==(4,186,0,0)
             and b["phaseBCurrentFreshnessSource"]=="Muse_2026-12-28_10:53_JST_existing_detector_result",
            "historical freshness receipt differs")
    require(tri["actualPlannerSha256"]==bound["existingPlanSha256"],"planner binding differs")
    require(bound["existingPhaseBInputConvergence"]==owner["existingG1InputConvergence"]=="1/1" and bound["g1ActualOwnerConfirmation"]=="0/1"
            and bound["phaseBActualCutover"]=="0/2" and bound["existingPlannerSettingsReady"] is False
            and bound["ownerSelection"] is None and owner["actualApproval"] is None,"actual state changed")
    targets=owner["exactTargets"]
    require({r["role"]:r["repositoryId"] for r in targets}==ROLE_IDS and len(targets)==4,"four targets differ")
    pending=bound["existingPlannerUnsupplied"]
    rows=tri["mappedRows"]
    require(len(pending)==len(set(pending))==len(rows)==17 and {x["key"] for x in rows}==set(pending),
            "existing missing-item coverage differs")
    counts=collections.Counter(r["category"] for r in rows)
    counts={k:counts.get(k,0) for k in CATEGORIES}
    require(counts==tri["existingCategoryCounts"]==dict(zip(CATEGORIES,(16,0,1))) and
            tri["existingUnsuppliedBefore"]==tri["existingUnsuppliedAfter"]==17 and
            tri["newlySuppliedKeys"]==[] and tri["actualKeyMatches"]==17 and tri["ownerApprovedTargetCount"]==0,
            "existing triage partition differs")
    require(all(tri["g1ExactTargetPresentationMaterials"].values()),"existing presentation materials differ")
    slots=owner["ownerValueInputTemplate"]
    require(set(slots)==set(pending)-{C2} and all(r=={"supplied":False,"value":None} for r in slots.values())
            and owner["ownerValueSlotCount"]==16 and owner["ownerValuesDecided"]==0,"owner values not null")
    runtime=owner["runtimeObservation"]
    require(runtime=={"key":C2,"step":"C-2","currentPagesEnabled":True,"value":None,
                      "executed":False,"notIncludedInOwnerValueTemplate":True},"C-2 observation not pending")
    actions=[a for line in bound["lines"] for a in line["actionInputs"]]
    used=set()
    for row in rows:
        require(row["currentObservationAvailable"] is True and row["targetPayloadSupplied"] is False
                and row["ownerApprovedValue"] is None and row["canResolveFromPreApprovalMeasurement"] is False,
                "missing target was incorrectly promoted")
        role,_=row["key"].split(".",1)
        require(ROLE_IDS[role]==row["repositoryId"],"triage target identity differs")
        matching=[a for a in actions if (a["repositoryId"],a["step"],a["kind"],a["role"])==
                  (row["repositoryId"],row["existingPlannerStep"],row["existingPlannerActionKind"],role)]
        require(len(matching)==1,"pending action reference differs")
        a=matching[0]
        require(a["existingPlannerConditionalPayload"] is None and a["existingPlannerActionReady"] is False and
                a["existingPlannerComparison"]=="pending" and a["executed"] is False,"action already supplied/executed")
        used.add((a["repositoryId"],a["step"],a["kind"]))
    require(len(used)==tri["uniqueMappedPendingActions"]==14,"existing action coverage differs")
    # No other pending action remains unrepresented in the actual generated plan.
    all_pending={(a["repositoryId"],a["step"],a["kind"]) for a in actions
                 if a["existingPlannerComparison"]=="pending"}
    require(used==all_pending,"unmapped pending action")
    return {"existingUnsuppliedKeys":pending,"existingCategoryCounts":counts,
            "existingPendingRows":rows,"existingPendingActionCount":len(used),
            "preApprovalMeasurableAmongExistingInputs":counts["pre_approval_measurable"],
            "currentC2PagesEnabled":True,"actualC2StopObserved":None,
            "G1Actual":"0/1","phaseBActual":"0/2","existingG1InputConvergence":"1/1",
            "ownerApprovedValues":0,"settingsReady":False,
            "historicalFreshnessReceipt":{"source":b["phaseBCurrentFreshnessSource"],
                "matchedRepositories":b["freshnessRepositories"],"matchedFields":b["freshnessFieldsMatch"],
                "drift":b["freshnessDrift"],"notSupplied":b["freshnessNotSupplied"],"reexecutedByRunner":False}}

def verify_patch_chain(roots,manifest):
    patch_info={};final={}
    for n in (1640,1644,1646):
        key="patch_"+str(n);g=next(x for x in manifest["sources"] if x["key"]==key)
        p=next(x["path"] for x in g["files"] if x["path"].endswith("/candidate.patch"))
        spec=next(x["path"] for x in g["files"] if x["path"].endswith("/execution-input.json"))
        d=json_at(roots[key],spec);raw=checked_relative(roots[key],p).read_bytes()
        target=d["target"]
        require(target["repository"]==CATALOG and target["branch"]=="cli-v1-integrated-candidate" and
                (target.get("head") or target.get("baseHead"))==CLI_BASE,"patch target mismatch")
        require(d["patch"]["sha256"]==digest(raw) and d["patch"]["bytes"]==len(raw),"patch byte binding differs")
        if n==1644:
            dep=d["prerequisite"];require((dep["pr"],dep["head"],dep["patchSha256"])==
                (1640,FIXED_GROUPS["patch_1640"][1],patch_info[1640]["patchSha256"]),"1644 dependency mismatch")
        if n==1646:
            require([(x["pr"],x["head"],x["patchSha256"]) for x in d["prerequisites"]]==
              [(k,FIXED_GROUPS["patch_"+str(k)][1],patch_info[k]["patchSha256"]) for k in (1640,1644)],
              "1646 dependency mismatch")
        for item in d["files"]:
            path=item["path"]
            if path in final:require(item["preimageSha256"]==final[path],"patch post/preimage chain differs")
            final[path]=item["postSha256"]
        patch_info[n]={"head":g["head"],"patchSha256":d["patch"]["sha256"],"source":d}
    require(len(final)==8,"final unique candidate patch file count differs")
    for p,want in final.items():
        require(digest(checked_relative(roots["cli"],p).read_bytes())==want,"current CLI postimage differs")
    r=patch_info[1640]["source"]["test"]["observed"]
    e=patch_info[1644]["source"]["observed"]
    require((r["fullRoster"],r["tests"],r["passed"])==(296,6,6) and
            (e["fixtureRows"],e["revisions"],e["tests"],e["passed"])==(6,3,7,7),"fixture count provenance differs")
    require(e["representativeSlots"]==["vector|15","h3|16"],"fixture representative scope differs")
    return {"finalPostimagesMatched":len(final),"candidateHead":CLI_HEAD,"sourcePRs":[1640,1644,1646],
            "syntheticRosterSlots":296,"syntheticBridgeRows":6,"separateProductionScope":True}

def verify_windows(manifest):
    w=manifest["windowsEvidence"]
    require(w["source"]=="GitHub_connector_commit_filtered_metadata" and w["repositoryId"]==ROLE_IDS["clean_catalog"]
            and w["repository"]==CATALOG and w["head"]==CLI_HEAD,"Windows evidence identity differs")
    runs={x["id"]:x for x in w["runs"]}
    require(len(w["runs"])==len(runs)==3 and set(runs)=={52210804858,52210804860,52210817055} and
            all(x["status"]=="completed" and x["conclusion"]=="success" for x in runs.values()),"Windows run evidence differs")
    require(runs[52210817055]["eventSelector"]=="workflow_dispatch" and
            all(runs[i]["eventSelector"]=="pull_request" for i in (52210804858,52210804860)),"run event differs")
    require({rid:r["role"] for rid,r in runs.items()}=={52210804858:"Muse_reported_feed_dry_run",
            52210804860:"single_file_candidate_build",52210817055:"windows_contract_fixtures"} and
            w["branch"]=="cli-v1-integrated-candidate","run interpretation or branch differs")
    a=w["artifact"];r=a["workflow_run"]
    require((a["id"],a["size_in_bytes"],a["digest"])==(18015008772,1496,
          "sha256:6f8e17b8b56449e5eb18fee9163d083162b798f0d4fdd48130d5a76ee19130f7") and
          r["id"]==52210817055 and r["repository_id"]==r["head_repository_id"]==w["repositoryId"]
          and r["head_sha"]==CLI_HEAD and r["head_branch"]==w["branch"],"artifact Run/HEAD binding differs")
    n=w["nativeReceipt"]
    require(n["source"]=="Muse_supplied_native_fixture_receipt_observation" and
            n["artifactBytesIndependentlyDownloadedByDot"] is False and
            n["sourcePinsMatched"]==n["sourcePinsExpected"]==33 and
            n["pgModes"]==[{"pgMajor":15,"checks":52,"status":"pass"},{"pgMajor":16,"checks":52,"status":"pass"}] and
            n["networkBlocked"] is True and n["cleanup"] is True and
            n["contractChecks"]=={"installPlanTrue":302,"installPlanFalse":1091} and
            n["signatureFixtureChecks"]==5,"owner-supplied native fixture observation differs")
    require(w["scopeLimitations"]=={"nativeFixtureOnly":True,"productionPgApplyCredited":False,
        "genuineSignatureCredited":False,"formalBindingCredited":False,"artifactOriginalPubliclyIncluded":False},
        "native fixture scope changed")
    return {"runMetadataMatches":3,"head":CLI_HEAD,"fixtureArtifactMetadataMatches":True,
            "artifactId":a["id"],"artifactOriginalDownloadedByDot":False,
            "nativeFixtureEvidenceSource":n["source"],"nativeFixtureModes":n["pgModes"],
            "nativeWindowsReexecutedByRunner":False,"genuineRegistryCredited":False,
            "genuineSignatureCredited":False,"actualPgApplyCredited":False,"formalReleaseCredited":False}

# No credentials are inherited by children. Python's audit hook refuses
# network activity; only fixed source files are present in the isolated tree.
# The original #1650 CLI subprocess is pure local Python and uses the same
# pinned input; it is not an Actions dispatch or transport.
SUITE_WRAPPER=r"""
import importlib
import json
import os
import sys
import unittest
def audit(event,args):
    if event in ("socket.connect","socket.bind","socket.getaddrinfo","socket.gethostbyname","socket.sendto"):
        raise RuntimeError("network forbidden in offline fixture runner")
sys.addaudithook(audit)
sys.path.insert(0,os.getcwd())
suite=unittest.defaultTestLoader.loadTestsFromName(sys.argv[1])
result=unittest.TextTestRunner(verbosity=0).run(suite)
summary={"tests":result.testsRun,"passed":result.testsRun-len(result.failures)-len(result.errors)
         -len(result.skipped)-len(result.expectedFailures)-len(result.unexpectedSuccesses),
         "success":result.wasSuccessful() and not result.skipped and not result.expectedFailures}
if sys.argv[1]=="test_phase_b_integrated_dry_run":
    from test_phase_b_integrated_dry_run import IntegratedDryRunTests as T
    actions=len(T.plan["steps"]);writes=len(T.write_steps)
    summary["phaseStats"]={"orderedActions":actions,"mockWriteBoundaries":writes,"failureCases":actions+2*writes}
print(json.dumps(summary))
"""
ARCHIVE_WRAPPER=r"""
import json,os,sys
sys.path.insert(0,os.getcwd())
import archive27_pushed_at_join
a=archive27_pushed_at_join.generate()["archive27"]
print(json.dumps({"rows":[{k:r[k] for k in ("repositoryId","fullName","visibility","archived","pushed_at")} for r in a["rows"]],
                  "policy":a["conditionalLaterArchiveHandling"],"source":a["pushedAtReadback"]}))
"""
def child(cwd,wrapper,*args):
    env={"PATH":os.defpath}
    if os.name=="nt" and "SystemRoot" in os.environ:env["SystemRoot"]=os.environ["SystemRoot"]
    result=subprocess.run([sys.executable,"-I","-B","-c",wrapper,*args],cwd=cwd,env=env,
                          capture_output=True,text=True,timeout=180,check=False)
    require(result.returncode==0,"offline fixture subprocess failed")
    # Never publish temporary feed/fixture content or arbitrary test logs.
    return json.loads(result.stdout)

def suite(cwd,name,count):
    r=child(cwd,SUITE_WRAPPER,name)
    stats=r.pop("phaseStats",None)
    require(r=={"tests":count,"passed":count,"success":True},"offline fixture test result differs")
    if name=="test_phase_b_integrated_dry_run":
        require(stats=={"orderedActions":23,"mockWriteBoundaries":15,"failureCases":53},"Phase B observed fixture counts differ")
        r["phaseStats"]=stats
    return r

def run(bundle,manifest_path=MANIFEST):
    m=load_manifest(manifest_path)
    require(importlib.metadata.version("cryptography")==m["existingFixtureDependency"]["version"],
            "existing pinned fixture dependency unavailable; runner does not install it")
    with tempfile.TemporaryDirectory(prefix="g1-existing-fixture-only-") as temp:
        roots,files=materialize(bundle,Path(temp),m)
        bpath=roots["phase_b"]/JOIN_DIR/"g1-settings-action-input.json"
        require(digest(bpath.read_bytes())==m["ownerBinding"]["existingInputSha256"],"existing G1 input SHA differs")
        bound=json.loads(bpath.read_bytes())
        partition=verify_partition(bound,m)
        cli=verify_patch_chain(roots,m)
        windows=verify_windows(m)
        results={}
        results["phaseBMock1638"]=suite(roots["phase_b"]/"docs/phase-b-integrated-mock-dry-run-v1","test_phase_b_integrated_dry_run",8)
        results["archive1650"]=suite(roots["archive"]/JOIN_DIR,"test_archive27_pushed_at_join",10)
        archive=child(roots["archive"]/JOIN_DIR,ARCHIVE_WRAPPER)
        ids=lambda rows:{(r["repositoryId"],r["fullName"],r["visibility"],r["archived"]) for r in rows}
        require(len(archive["rows"])==27 and ids(archive["rows"])==ids(bound["archive27"]["rows"])
                and not ({r["repositoryId"] for r in archive["rows"]}&set(ROLE_IDS.values())),
                "archive scope does not match current G1 input")
        require(archive["policy"]==bound["archive27"]["conditionalLaterArchiveHandling"]
                and archive["source"]["exactIdentityAndUtcTimestampMatches"]==27,"archive policy/readback differs")
        results["fullRoster1640"]=suite(roots["cli"]/"tools/registry-v1","test_full_roster_offline",6)
        # #1644 imports the existing #1640 suite; execute only its additional
        # bridge test, so the six roster tests are not counted twice.
        results["nativeBridge1644Additional"]=suite(roots["cli"]/"tools/registry-v1","test_full_roster_native_bridge.BridgeInputTests",1)
        return {"mode":"offline_existing_inputs_only","sourceGroupsMatched":len(roots),"sourceFilesMatched":files,
                "phaseBFixtureActions":results["phaseBMock1638"]["phaseStats"]["orderedActions"],
                "phaseBMockFailureCases":results["phaseBMock1638"]["phaseStats"]["failureCases"],"archivePushedAtMatched":27,
                "localFixtureTestResults":results,"cli":cli,"windows":windows,
                "existingPlanner":partition,"actualExecutionAuthorized":False,
                "actualSettingsChanged":False,"actualPublication":False,"newFormalConditionsOrDenominatorsAdded":0}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--bundle-root",type=Path,required=True)
    a=p.parse_args(argv)
    try:
        print(json.dumps(run(a.bundle_root),ensure_ascii=False,indent=2))
    except DiagnosticError as error:
        print(json.dumps({"mode":"offline_existing_inputs_only","status":"incomplete_or_mismatched_input",
                          "reason":str(error),"actualExecutionAuthorized":False}))
        return 2
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError,importlib.metadata.PackageNotFoundError):
        print(json.dumps({"mode":"offline_existing_inputs_only","status":"incomplete_or_mismatched_input",
                          "actualExecutionAuthorized":False}))
        return 2
    return 0

if __name__=="__main__":raise SystemExit(main())
