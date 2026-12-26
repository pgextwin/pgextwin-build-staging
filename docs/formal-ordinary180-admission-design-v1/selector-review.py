#!/usr/bin/env python3
"""Offline single-slot selector review. No workflow/frame/approval or execution.

Composes only the reviewed historical selector declarations while the real
frozen candidate keeps rejecting these slots. Not an admission callback.
"""
import argparse
import hashlib
import json
import runpy
from pathlib import Path

HERE = Path(__file__).resolve().parent
S = Path("scripts/final-private-prep")
FROZEN = "095ebfc6f48b97d6163b190e1e4e95f8feb2608f"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


class SelectorReview:
    def __init__(self, history, inputs):
        self.lock = json.loads((HERE / "selector-review-lock.json").read_bytes())
        design_raw = (HERE / "design.json").read_bytes()
        need(sha(design_raw) == self.lock["design"]["sha256"], "REVIEW_DESIGN_BYTES")
        self.design = json.loads(design_raw)
        raw = Path(inputs).read_bytes()
        need(sha(raw) == self.lock["inputs"]["sha256"] == self.design["inputsSha256"],
             "REVIEW_INPUT_BYTES")
        need(self.design["candidate"] == self.lock["frozenCandidate"] == FROZEN,
             "FROZEN_SUBJECT_MISMATCH")
        rows = list(map(json.loads, raw.splitlines()))
        self.inputs = {r["slot"]: r for r in rows}
        self.groups = {s: g for g in self.design["groups"] for s in g["slots"]}
        need(len(rows) == len(self.inputs) == len(self.groups) == 180
             and set(self.inputs) == set(self.groups), "EXACT_ORDINARY_REVIEW_ROSTER")
        history = Path(history).resolve()
        self.history = history
        # Only previously reviewed public file bytes, never candidate private files.
        for f in self.lock["files"]:
            file = history / str(f["selectorPr"]) / f["path"]
            need(blob(file.read_bytes()) == f["gitBlob"], "HISTORICAL_SELECTOR_SOURCE_BYTES")
        self.engines = {
            n: runpy.run_path(str(history / str(n) / S / "seq1-same-run-intake.py"))
            for n in (923, 925)
        }
        self.proofs = {g["pr"]: g for g in self.lock["helperGroupProof"]}
        self.file_pins = {(f["selectorPr"], f["path"]): f["gitBlob"]
                          for f in self.lock["files"]}

    def select(self, slot, mode):
        """One ordinary slot, one existing mode; output never permits dispatch."""
        need(mode == "build_compare", "ORDINARY_REVIEW_MODE_ONLY")
        need(slot in self.groups, "EXACT_ORDINARY_REVIEW_SLOT")
        g = self.groups[slot]
        x = self.inputs[slot]
        need(x["dispatchTarget"]["mode"] == mode
             and x["dispatchTarget"]["expected_commit"] == FROZEN
             and x["formalBindingCount"] == 0, "REVIEW_STATIC_INPUT_SCOPE")
        proof = self.proofs[g["pr"]]
        need(proof["head"] == g["head"] and proof["path"] == g["helper"]
             and proof["selectors"] == g["selectors"], "HISTORICAL_HELPER_REFERENCE")
        results = {}
        for n in g["selectors"]:
            actual = self.engines[n]
            need(slot in actual["SAME_RUN_SLOTS"] and slot not in actual["RECORD_SLOTS"]
                 and self.file_pins[(n, g["helper"])] == proof["gitBlob"],
                 "HISTORICAL_ORDINARY_SELECTION")
            route = actual["route"](slot)
            fields = sorted(actual["fields_for"](slot))
            need(route["slot"] == slot and route["mode"] == g["slots"][slot]
                 and route["source_commit"] == x["frozenRecipeAndSourcePins"]["upstreamCommit"]
                 and route["sdk_sha256"] == x["sdkExpected"]["sha256"]
                 and fields == sorted(g["envelope"]), "HISTORICAL_ROUTE_FIELDS_MISMATCH")
            results[n] = (route, fields)
        # The overlap is verified, not a fallback: one deterministic selected donor.
        selected = min(results)
        route, fields = results[selected]
        need(all(v == (route, fields) for v in results.values()), "OVERLAPPING_SELECTOR_MISMATCH")
        extra_payload = {}
        if g["extraApproval"]:
            # Fixed public grant pin values only. No approval is produced.
            helper = runpy.run_path(str(self.history / str(selected) / g["helper"]))
            if slot == "pllua|16":
                extra_payload["pllua_lua_pin"] = helper["LUA"]
            elif slot in ("pg_hint_plan|15", "pg_hint_plan|16"):
                p = helper["core_pin"](slot)
                extra_payload.update(pg_core_url=p["url"], pg_core_bytes=p["bytes"],
                                     pg_core_sha256=p["sha256"])
            else:
                raise ValueError("UNREVIEWED_EXTRA_GRANT_PAYLOAD")
        return {
            "slot": slot, "mode": mode, "scope": x["dispatchTarget"]["planned_scope"],
            "selectedHistoricalSelectorPr": selected,
            "selectedHistoricalSelectorHead": self.lock["historicalSelectorHeads"][str(selected)],
            "comparedHistoricalSelectors": sorted(results),
            "helperPr": g["pr"], "helperHead": g["head"], "helperPath": g["helper"],
            "helperGitBlob": proof["gitBlob"], "historicalRoute": route,
            "requiredEnvelopeFiles": fields,
            "requiredGrantKeys": self.design["common"]["approval"] + g["extraApproval"],
            "expectedExtraGrantPayloadPins": extra_payload,
            "frozenRecipeSha256": x["frozenRecipeAndSourcePins"]["effectiveRecipeSha256"],
            "status": ("HOLD_PLLUA_ADAPTER_RESEAL_REQUIRED" if slot == "pllua|16"
                       else "HOLD_FROZEN_SELECTOR_ABSENT_FUTURE_ADOPTION_ONLY"),
            "actualFrozenSelectorAdmitted": False, "dispatchReady": False,
            "private_input_envelope": None, "sdk_preflight": None, "approval": None,
            "formalBindingCount": 0
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", required=True, type=Path)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--slot", required=True)
    parser.add_argument("--mode", required=True, choices=["build_compare"])
    args = parser.parse_args()
    r = SelectorReview(args.history, args.inputs).select(args.slot, args.mode)
    print(json.dumps(r, sort_keys=True))


if __name__ == "__main__":
    main()
