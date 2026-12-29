#!/usr/bin/env python3
"""Offline verification for Step 5 upstream outreach reintegration direct input."""
from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSON_PATH = HERE / "step5-upstream-outreach-reintegration-input.json"
MD_PATH = HERE / "STEP5-UPSTREAM-OUTREACH-REINTEGRATION-INPUT.md"
EXPECTED_OUTCOMES = {"include", "defer", "out-of-scope"}
EXPECTED_BUCKETS = {"defer": 1, "watch": 6, "hold": 48}
EXPECTED_DOT_RUNS = {
    "pg_graphql": 52436396402,
    "wrappers": 52436587459,
    "vectorscale": 52433379047,
}


def need(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


def verify(data: dict, md_text: str) -> None:
    need(data["candidateOnly"] is True, "must remain candidateOnly")
    need(data["targetPr"] == 1889, "targetPr drift")
    need(data["internalProgress"]["before"] == "0/1" and data["internalProgress"]["after"] == "1/1", "internal progress drift")

    parent = data["parentNumeratorsUnchanged"]
    need(parent["upstreamApproved"] == "24/79" and parent["upstreamSent"] == "24/79", "parent numerator drift")
    need(parent["newDenominatorsOrGatesAdded"] is False, "cannot add new denominators or gates")

    c = data["counts"]
    need(c["total"] == 79 and c["readySentCompleted"] == 24 and c["remainingTotal"] == 55, "top-level count drift")
    need(c["readySentCompleted"] + c["remainingTotal"] == c["total"], "24 + 55 must equal 79")
    rb = c["remainingBreakdown"]
    need(set(rb) == set(EXPECTED_BUCKETS), "remaining bucket keys drift")
    for k, expected_total in EXPECTED_BUCKETS.items():
        need(rb[k]["approved"] == 0 and rb[k]["total"] == expected_total, f"bucket {k} count drift")
    need(sum(v["total"] for v in rb.values()) == c["remainingTotal"], "bucket sum must equal 55")

    b = data["boundaries"]
    need(b["existingFinalDraftsCount"] == 79, "existing drafts count drift")
    need(b["existingFinalDraftsPolicy"] == "reference-only-no-redraft-or-transcription", "draft policy drift")
    need(b["ready24ExcludedFromResend"] is True, "ready 24 must be excluded from resend")
    need(b["upstreamReplyHandlingOutOfScope"] is True and "set_user" in b["upstreamReplyExamples"], "reply scope drift")
    need(b["privateDetailsRedacted"] is True, "private details must be redacted")

    matrix = data["decisionConditionMatrix"]
    need(len(matrix) == 3, "matrix must cover 3 remaining buckets")
    seen_buckets = {}
    for row in matrix:
        bk = row["bucket"]
        seen_buckets[bk] = row["bucketTotal"]
        need(set(row["outcomes"]) == EXPECTED_OUTCOMES, f"{bk} outcomes set drift")
        for oc_name, oc in row["outcomes"].items():
            for field in ("advanceToApprovalCondition", "keepOnHoldCondition", "copyReplacementCondition"):
                need(isinstance(oc.get(field), str) and len(oc[field].strip()) >= 8, f"{bk}.{oc_name}.{field} empty")
    need(seen_buckets == EXPECTED_BUCKETS, "matrix bucket totals drift")

    runs = {r["extension"]: r for r in data["inFlightDotRunsReferenceOnly"]}
    need(set(runs) == set(EXPECTED_DOT_RUNS), "dot runs set drift")
    for ext, rid in EXPECTED_DOT_RUNS.items():
        r = runs[ext]
        need(r["runId"] == rid, f"{ext} runId drift")
        need(r["status"] == "in_progress" and r["conclusion"] is None, f"{ext} must remain in_progress/unconfirmed")
        need(r["countedAsSuccess"] is False and r["codeTouched"] is False, f"{ext} cannot be counted as success or modified")

    sg = data["safetyGuards"]
    for k, v in sg.items():
        need(v is False, f"safetyGuard {k} must be False")

    cp = data["copyPolishDirectInput"]
    need(cp["bucketTemplatesCount"] == 3 and cp["coveredRemainingTotal"] == 55, "copyPolishDirectInput count drift")
    need(cp["coveredBreakdown"] == EXPECTED_BUCKETS, "copyPolishDirectInput breakdown drift")
    need("未確認" in cp["individualItemToBucketMapping"], "individual mapping must be marked unconfirmed")

    tpls = data["polishedOutreachTemplates"]
    need(len(tpls) == 3, "must have 3 bucket polished templates")
    tpl_buckets = {}
    for t in tpls:
        bk = t["bucket"]
        tpl_buckets[bk] = t["bucketTotal"]
        need(len(t["allowedChannelTypes"]) >= 2, f"{bk} allowedChannelTypes missing")
        for f in ("subjectJa", "subjectEn", "bodyJa", "bodyEn"):
            need(isinstance(t.get(f), str) and len(t[f].strip()) >= 15, f"{bk}.{f} empty")
        need(len(t["preSendChecklist"]) >= 3, f"{bk} preSendChecklist too short")
        need(len(t["doNotSendConditions"]) >= 3, f"{bk} doNotSendConditions too short")
        need(t["individualMappingStatus"] == "unconfirmed-not-transcribed-to-public-staging", f"{bk} mapping status drift")
    need(tpl_buckets == EXPECTED_BUCKETS and sum(tpl_buckets.values()) == 55, "template bucket sum must equal 55")

    for required_token in ("24/79", "0/1", "0/6", "0/48", "set_user", "52436396402", "52436587459", "52433379047", "本文清書", "送信前確認事項", "送信しない条件", "未確認"):
        need(required_token in md_text, f"markdown missing {required_token}")

    forbidden = ["hold" + "48", "private" + "-prep", "private" + "_prep", "/working" + "_dir/", "T" + "BD", "[In" + "sert", "\ufffd"]
    raw_json = json.dumps(data, ensure_ascii=False)
    for tok in forbidden:
        need(tok not in md_text and tok not in raw_json, f"forbidden token {tok!r} detected")


class TestStep5UpstreamOutreachReintegrationInput(unittest.TestCase):
    def test_current_files_pass(self) -> None:
        data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        md_text = MD_PATH.read_text(encoding="utf-8")
        verify(data, md_text)

    def test_negative_mutations_rejected(self) -> None:
        base = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        md_text = MD_PATH.read_text(encoding="utf-8")
        mutations = [
            lambda d: d["parentNumeratorsUnchanged"].update(upstreamSent="25/79"),
            lambda d: d["counts"]["remainingBreakdown"]["hold"].update(total=47),
            lambda d: d["boundaries"].update(ready24ExcludedFromResend=False),
            lambda d: d["inFlightDotRunsReferenceOnly"][0].update(countedAsSuccess=True),
            lambda d: d["safetyGuards"].update(upstreamSentInThisInput=True),
        ]
        for fn in mutations:
            mutated = copy.deepcopy(base)
            fn(mutated)
            with self.assertRaises(ValueError):
                verify(mutated, md_text)


if __name__ == "__main__":
    unittest.main()
