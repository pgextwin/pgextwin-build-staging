#!/usr/bin/env python3
"""Render the existing #1424 NOTICE W1 delta; stdout only, no GitHub writes."""
import argparse
import copy
import json
import re
from pathlib import Path

BASE_INDEX_HEAD = "7d719b1ad47a9eb4ca92f5b862f1a99732a226e4"
BASE_G1_HEAD = "400ad58cd5209a3c42910f5f7c53665f9fb4ee3a"
FINAL_INPUT_HEAD = "6f35394f8626fc47e8d0f59d905782cc80522b8c"
PASS = "PASS_INDEPENDENT_ROUTE_A"

def require(ok, msg):
    if not ok:
        raise ValueError(msg)

def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def render(base_g1, original_index, immediate, final_index=None, final_head=None):
    old = original_index["rows"]
    require(base_g1["evidence"]["noticeIndex"]["head"] == BASE_INDEX_HEAD, "wrong #1424 index preimage")
    require(immediate["baseIndex"]["head"] == BASE_INDEX_HEAD, "wrong #1426 index preimage")
    require(len(old) == 83 and len({r["slot"] for r in old}) == 83, "roster identity")
    require(len(base_g1["existingWorkItemIds"]) == 7 and len(set(base_g1["existingWorkItemIds"])) == 7, "existing work items")
    require(base_g1["conditionalUpdate"]["replaceWorkItem"]["workItemId"] == "W1_NOTICE_FORMAL_CLOSURE", "W1 only")
    replacements = {x["ordinal"]: x["replacement"] for x in immediate["replacements"]}
    require(set(replacements) == {79,80}, "two measured replacements")
    prepared = [replacements.get(r["ordinal"],r) for r in old]
    require(all(r["verdict"] == PASS for r in prepared[:80]), "actual 80 prior passes")
    require(all(r["packageArtifact"] is None and r["receiptArtifact"] is None and r["licenseEvidence"] is None for r in prepared[80:]), "pending evidence")
    rows = prepared
    completed = final_index is not None
    if completed:
        require(isinstance(final_head,str) and re.fullmatch(r"[0-9a-f]{40}",final_head) and final_head != BASE_INDEX_HEAD, "final #1423 readback commit required")
        require(final_index["scope"] == original_index["scope"], "same existing scope")
        rows = final_index["rows"]
        require(len(rows) == 83 and rows[:80] == prepared[:80], "existing measured rows unchanged")
        require(final_index["status"]["formalNoticeClosure"] == "83/83", "actual final index verdict")
        require(all(r["verdict"] == PASS for r in rows), "actual final passes")
    else:
        require(final_head is None, "final head without final index")
    require(all((r["ordinal"],r["slot"],r["run"],r["head"]) == (o["ordinal"],o["slot"],o["run"],o["head"]) for r,o in zip(rows,old)), "same slot/run/head")
    verified = [r for r in rows if r["verdict"] == PASS]
    require(len(verified) == (83 if completed else 80), "actual count")
    ids = []
    for r in verified:
        p, q, lic = r["packageArtifact"], r["receiptArtifact"], r["licenseEvidence"]
        require(p and q and lic and lic["artifactId"] == q["id"] and lic["packageArtifactId"] == p["id"], "existing index evidence references")
        ids.extend([p["id"],q["id"]])
    require(len(ids) == len(set(ids)), "duplicate artifact reference")
    out = copy.deepcopy(base_g1)
    out["currentActual"]["NOTICE"] = f"{len(verified)}/83"
    ev = out["evidence"]["noticeIndex"]
    ev["verifiedRows"] = len(verified)
    ev["pendingRows"] = 83-len(verified)
    ev["pendingSlots"] = [{"slot":r["slot"],"run":r["run"],"verdict":r["verdict"]} for r in rows if r["verdict"] != PASS]
    ev["immediateInput"] = {"pr":1426,"head":FINAL_INPUT_HEAD}
    if completed:
        ev["head"] = final_head
        out["conditionalUpdate"]["status"] = "ACTUAL_NOTICE_COMPLETE_PENDING_G1_CONFIRMATION"
        out["conditionalUpdate"]["futureValuesNotCurrentFacts"] = False
        out["conditionalUpdate"]["noticeIndexFinalHead"] = final_head
        w1 = out["conditionalUpdate"]["replaceWorkItem"]
        w1["currentState"] = "83/83枠 完了"
        w1["externalOwnerOrTeamNote"] = "set_user最終5枠の実物検収完了・G1承認別確認"
    out["mechanicalChecks"] = {
        "sameSeven": True, "w1Only": True, "actualNotice": len(verified),
        "pending": 83-len(verified), "ownerConfirmationUnchanged": True,
        "actualActionsUnchanged": True
    }
    require(out["currentActual"]["g1OwnerConfirmed"] == "0/1" and out["numeratorImpact"]["ownerConfirmation"] == "0/1", "G1 unchanged")
    require(out["governance"] == base_g1["governance"], "governance unchanged")
    for k in base_g1:
        if k not in {"currentActual","evidence","conditionalUpdate","mechanicalChecks"}:
            require(out[k] == base_g1[k], "non-W1 data changed")
    require({k:v for k,v in out["currentActual"].items() if k != "NOTICE"} == {k:v for k,v in base_g1["currentActual"].items() if k != "NOTICE"}, "other counts unchanged")
    require({k:v for k,v in out["evidence"].items() if k != "noticeIndex"} == {k:v for k,v in base_g1["evidence"].items() if k != "noticeIndex"}, "other evidence unchanged")
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base-g1",required=True,help="#1424 delta.json at documented HEAD")
    p.add_argument("--original-index",required=True,help="#1423 initial index.json")
    p.add_argument("--immediate-input",required=True,help="#1426 input.json")
    p.add_argument("--final-index",help="actual completed #1423 index.json, optional until all 83 pass")
    p.add_argument("--final-index-head",help="verified #1423 updated commit")
    a=p.parse_args()
    out=render(read(a.base_g1),read(a.original_index),read(a.immediate_input),read(a.final_index) if a.final_index else None,a.final_index_head)
    print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__ == "__main__":
    main()
