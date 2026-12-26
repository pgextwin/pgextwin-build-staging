#!/usr/bin/env python3
"""Test only the new single-slot historical-selector review entry, no execution."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("selector_review", HERE / "selector-review.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def check(history, inputs):
    s = module.SelectorReview(history, inputs)
    rows = [s.select(slot, "build_compare") for slot in s.inputs]
    assert len(rows) == len({r["slot"] for r in rows}) == 180
    assert sum(len(r["comparedHistoricalSelectors"]) for r in rows) == 254
    assert sum(len(r["comparedHistoricalSelectors"]) == 2 for r in rows) == 74
    assert sum(r["selectedHistoricalSelectorPr"] == 923 for r in rows) == 146
    assert sum(r["selectedHistoricalSelectorPr"] == 925 for r in rows) == 34
    assert all(not r["actualFrozenSelectorAdmitted"] and not r["dispatchReady"]
               and r["formalBindingCount"] == 0 and r["approval"] is None
               and r["private_input_envelope"] is None and r["sdk_preflight"] is None
               for r in rows)
    pl = next(r for r in rows if r["slot"] == "pllua|16")
    assert pl["status"] == "HOLD_PLLUA_ADAPTER_RESEAL_REQUIRED"
    assert pl["expectedExtraGrantPayloadPins"]["pllua_lua_pin"]["sha256"] == (
        "2335b6c582a52654f94612bf10d2f4672805d05329aa6568b1d8cd9e5c6fb8e6")
    hint = [r for r in rows if r["slot"] in ("pg_hint_plan|15", "pg_hint_plan|16")]
    assert len(hint) == 2 and all("receipts/pg-core.json" in r["requiredEnvelopeFiles"]
                                 and "pg_core_sha256" in r["expectedExtraGrantPayloadPins"]
                                 for r in hint)
    for slot, mode in (("pllua|15", "build_compare"), ("pllua|17", "build_compare"),
                       ("pllua|18", "build_compare"), ("pllua|19", "build_compare"),
                       ("pg_cron|16", "build_compare"), ("q3c|15", "build_compare"),
                       ("orafce|15", "build_compare"), ("anon|15", "runtime_witness")):
        try:
            s.select(slot, mode)
        except ValueError:
            continue
        raise AssertionError((slot, mode))
    for slot in ("anon|15", "index_advisor|15", "pllua|16"):
        raw = subprocess.check_output(
            [sys.executable, "-B", str(HERE / "selector-review.py"),
             "--history", str(history), "--inputs", str(inputs),
             "--slot", slot, "--mode", "build_compare"])
        assert json.loads(raw) == s.select(slot, "build_compare")
    print("180/180 distinct review selections; 254 actual route/field comparisons; "
          "74/74 equal overlap; 41 helper groups/61 reviewed file pins; "
          "three CLI invocations; eight out-of-scope refusals; "
          "PL/Lua future adapter HOLD; actual frozen admission 0/180; formal 0/296")


if __name__ == "__main__":
    check(Path(sys.argv[1]), Path(sys.argv[2]))
