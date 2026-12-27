#!/usr/bin/env python3
"""Read-only observation projection for the existing five pre-cutover points.

No network, source content scan, feature change, command execution for cutover,
secret retrieval, restoration, or formal acceptance. Unprovided inputs remain
unconfirmed. Structural integrity checks are input checks, not release gates.
"""
import argparse
import hashlib
import json
import pathlib
import re
import subprocess
import sys

POINT_IDS = (
    "LICENSE_NOTICE",
    "NO_SECRET_OLD_HISTORY_INTERNAL_MEMO",
    "ORG_APPEARANCE_AND_SETTING_INHERITANCE",
    "PAGES_ACTIONS_BRANCH_PROTECTION",
    "ROLLBACK_PROCEDURE",
)
REPO_IDS = (1405931353, 1405939279, 1512723678, 1512723737)
SOURCE_PRS = {1417, 1423, 1431, 1211, 1309, 1297, 1429, 1441}
PATH_CATEGORIES = {
    "credential_named_file": r"(^|/)(\.env(?:\.[^/]+)?|credentials(?:\.[^/]+)?|secrets(?:\.[^/]+)?|[^/]+\.(?:pem|pfx|p12|key))$",
    "internal_private_or_rehearsal_path": r"(^|/)(?:internal|private|rehearsal|staging|\.private)(?:/|$)",
    "memo_named_file": r"(^|/)(?:internal[-_ ]?memo|private[-_ ]?memo|work[-_ ]?notes|scratch[-_ ]?notes)(?:\.[^/]+)?$",
}

def check_input(d):
    points = d["points"]
    ids = tuple(p["id"] for p in points)
    source = d["sources"]
    pr = d["existingProgress"]
    repo = d["repositories"]
    gov = d["governance"]
    checks = {
        "existingFivePointOrder": ids == POINT_IDS,
        "unknownNotPassed": all(p["pass"] is None and p["unconfirmed"] for p in points),
        "separateObservedMethodUnconfirmed": all(p["observed"] and p["confirmationMethod"] and p["unconfirmed"] for p in points),
        "exactSourceSet": {s["pr"] for s in source} == SOURCE_PRS and len(source) == len(SOURCE_PRS),
        "pinnedPublicSourceIdentities": all(re.fullmatch("[0-9a-f]{40}", s["head"]) and re.fullmatch("[0-9a-f]{40}",s["gitBlobSha"]) for s in source),
        "fourExistingRepoIdentities": tuple(r["recorded1417"]["id"] for r in repo) == REPO_IDS,
        "publicReadbackAndPrivateUnknown": all(r["currentIdentityMatchesRecord"] is True for r in repo[:3]) and repo[3]["currentIdentityMatchesRecord"] is None and repo[3]["currentConnector"]["head"] is None,
        "existingNoticeProductionCounts": pr["formalNoticeClosure"] == "83/83" and pr["formalProduction"] == "296/296",
        "onlyInputIncreased": pr["cutoverInspectionDirectInput"] == {"before":"0/1","after":"1/1"} and pr["cutoverInspectionActual"] == "0/1" and pr["g1OwnerConfirmed"] == "0/1" and pr["phaseBActual"] == "0/2" and pr["publicDocsActual"] == "0/68",
        "noPrematureDownstream": pr["nonIncludedActual"] == "8/29" and pr["seoActual"] == "0/6" and pr["upstreamApproval"] == pr["upstreamSent"] == "0/79",
        "noMutationsOrNewCriteria": gov["draftOnly"] is True and all(v is False for k,v in gov.items() if k != "draftOnly"),
        "rollbackEndpointValuesUnresolved": all(v["value"] is None for v in next(o for o in points[4]["observed"] if o["kind"]=="EXISTING_PHASE_B_DIRECT_INPUT")["endpointResolutionValues"]),
        "oldHistoryDiscrepancyNotPassed": any(o["kind"]=="CURRENT_COMPARE_DISCREPANCY" and o["apiStatus"]==404 for o in points[1]["observed"]) and points[1]["pass"] is None,
    }
    return checks

def source_observation(ref, path):
    if path is None:
        return {"pr":ref["pr"], "state":"NOT_SUPPLIED_LOCALLY", "gitBlobMatch":None}
    try:
        data = pathlib.Path(path).read_bytes()
        digest = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\x00" + data).hexdigest()
    except OSError:
        return {"pr":ref["pr"], "state":"UNREADABLE", "gitBlobMatch":None}
    ok = digest == ref["gitBlobSha"]
    # Original source documents may contain names-only administrator inventories.
    # Only report the hash equality and original byte count; no bytes or file paths.
    return {"pr":ref["pr"], "state":"MATCH" if ok else "MISMATCH",
            "gitBlobMatch":ok, "bytes":len(data), "actualGitBlobSha":digest}

def git(root, *args):
    return subprocess.check_output(["git","-C",str(root),*args], stderr=subprocess.DEVNULL, timeout=30)

def local_observation(root, record):
    base = {"repositoryId":record["recorded1417"]["id"], "expectedRecordedHead":record["recorded1417"]["head"], "contentScanPerformed":False}
    if root is None:
        return {**base, "state":"NOT_SUPPLIED_LOCALLY", "head":None, "matchesRecordedHead":None}
    try:
        head = git(root, "rev-parse","--verify","HEAD").decode("ascii").strip()
        shallow = git(root,"rev-parse","--is-shallow-repository").decode("ascii").strip()=="true"
        names = []
        for entry in git(root,"ls-tree","-r","-z","HEAD").split(b"\x00"):
            if not entry:
                continue
            meta, name = entry.split(b"\t",1)
            if meta.split()[1] == b"blob":
                names.append(name.decode("utf-8","surrogateescape"))
        roots=git(root,"rev-list","--max-parents=0","HEAD").decode("ascii").split()
        all_roots=git(root,"rev-list","--max-parents=0","--all").decode("ascii").split()
        current_count=int(git(root,"rev-list","--count","HEAD"))
        merge_count=int(git(root,"rev-list","--count","--merges","HEAD"))
        refs_count=len(git(root,"for-each-ref","--format=%(objectname)","refs/heads","refs/tags").splitlines())
        filename_counts={k:sum(bool(re.search(p,n,re.I)) for n in names) for k,p in PATH_CATEGORIES.items()}
        ret={**base,"state":"LOCAL_METADATA_READ", "head":head, "matchesRecordedHead":head==record["recorded1417"]["head"],"trackedBlobCount":len(names),"filenameReviewCandidates":filename_counts,
            "currentHeadCommits":current_count,"currentHeadMergeCommits":merge_count,"currentHeadRoots":roots,"localAllRefRoots":all_roots,"localBranchTagRefCount":refs_count,"shallow":shallow,
            "historyCompleteness":"UNCONFIRMED_SHALLOW" if shallow else "LOCAL_GRAPH_ONLY_NOT_REMOTE_OR_PROVENANCE_VERIFIED"}
        if record["role"] == "build-clean-candidate":
            ret["recorded1297SeedIsCurrentRoot"]=None if shallow else "aadcc6230ae7fe091911a60e540c5bc1b0620034" in roots
        return ret
    except (OSError,subprocess.SubprocessError,ValueError,IndexError):
        return {**base,"state":"LOCAL_METADATA_UNREADABLE","head":None,"matchesRecordedHead":None}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input",type=pathlib.Path,default=pathlib.Path(__file__).with_name("input.json"))
    parser.add_argument("--source",action="append",default=[],metavar="PR=LOCAL_EXACT_PUBLIC_JSON",help="optional local exact already-authorized source; no new retrieval")
    parser.add_argument("--build-checkout",type=pathlib.Path)
    parser.add_argument("--catalog-checkout",type=pathlib.Path)
    args=parser.parse_args()
    d=json.loads(args.input.read_text(encoding="utf-8"))
    checks=check_input(d)
    refs={}
    for val in args.source:
        pr,path=val.split("=",1)
        pr=int(pr)
        if pr not in SOURCE_PRS or pr in refs:
            parser.error("source PR must be one listed input reference, without duplicates")
        refs[pr]=path
    source=[source_observation(ref,refs.get(ref["pr"])) for ref in d["sources"]]
    local=[local_observation(args.build_checkout,d["repositories"][2]),local_observation(args.catalog_checkout,d["repositories"][3])]
    output={"schema":"pgextwin.pre-cutover-inspection-observation/v1",
            "inputStructureChecks":checks,"inputStructureChecksPassed":sum(checks.values()),
            "sourceReadback":source,"optionalLocalCheckouts":local,
            "existingProgress":d["existingProgress"],
            "points":[{"id":p["id"],"observationState":p["observationState"],"unconfirmed":p["unconfirmed"],"pass":p["pass"]} for p in d["points"]],
            "actualInspectionAccepted":None,"actualCutoverExecuted":False,"newGate":False}
    print(json.dumps(output,ensure_ascii=True,sort_keys=True,indent=2))
    return 0 if all(checks.values()) and not any(s["gitBlobMatch"] is False for s in source) else 1

if __name__=="__main__":
    sys.exit(main())
