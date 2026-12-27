"""Offline same-Run caller fixtures; no network, filesystem originals or Windows run."""
import hashlib
import importlib.util
import types
import unittest
from unittest.mock import patch
from pathlib import Path

HERE = Path(__file__).resolve().parent

def load():
    spec = importlib.util.spec_from_file_location("supply", HERE / "clean-pinned-supply.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def exercises(m):
    raw = b"synthetic only"
    sha = hashlib.sha256(raw).hexdigest()
    calls = []
    facts = {"archive": {"bytes": len(raw), "sha256": sha}}
    class Temp:
        def __init__(self, **kw): pass
        def __enter__(self): calls.append("owned"); return "/virtual"
        def __exit__(self, *args): calls.append("deleted")
    class P:
        def __init__(self, path): self.name = path
        def __truediv__(self, leaf): return P(self.name + "/" + leaf)
        def __str__(self): return self.name
        def stat(self): return types.SimpleNamespace(st_size=len(raw))
        def read_bytes(self): return raw
    spec = {"filename":"fixture.zip", "bytes":len(raw), "sha256":sha,
            "officialOrigin":"https://example.invalid/fixture.zip",
            "hostArgument":"PinnedWinFlexArchivePath"}
    actual = {"status":"EXACT_STATIC_LOCAL_BYTES_ONLY","platformObserved":"Windows",
              "actual":facts, "executedOriginal":False, "key":"winflex"}
    def download(s,p): calls.append("download"); return {"bytes":len(raw),"sha256":sha}
    def intake(*a): calls.append("static"); return actual
    host = types.SimpleNamespace(contract=lambda: (types.SimpleNamespace(host_intake=intake),None,[],{"winflex":spec}), download=download)
    approval={"approved":True,"slot_key":"pg_hint_plan|17","allow_pinned_winflex_get":True,
              "winflex_url":spec["officialOrigin"],"winflex_sha256":sha}
    def callback(arg,path):
        assert arg=="-PinnedWinFlexArchivePath" and path.endswith("/fixture.zip")
        calls.append("runner"); return 0
    def run(a=approval,p=actual,cb=callback):
        return m.invoke_with_supply(slot="pg_hint_plan|17",approval=a,prior_host_receipt=p,host=host,owned_run_root="/virtual",invoke=cb)
    with patch.object(m,"TemporaryDirectory",Temp), patch.object(m,"Path",P):
        rc, receipt = run()
        assert rc==0 and receipt["originalDeleted"] and calls==["owned","download","static","runner","deleted"]
        assert "/virtual" not in str(receipt)
        for bad in ({**approval,"allow_pinned_winflex_get":False},{**approval,"slot_key":"pg_hint_plan|18"},{**approval,"winflex_sha256":"wrong"}):
            calls.clear()
            try: run(a=bad)
            except ValueError: pass
            else: raise AssertionError("wrong grant reached download")
            assert calls==[]
        calls.clear()
        try: run(p={**actual,"actual":None})
        except ValueError: pass
        else: raise AssertionError("missing prior receipt reached download")
        assert calls==[]
        calls.clear()
        def fail(*a): calls.append("runner"); raise RuntimeError("fixture")
        try: run(cb=fail)
        except RuntimeError: pass
        else: raise AssertionError("failure was swallowed")
        assert calls==["owned","download","static","runner","deleted"]
    for major in range(15,20):
        assert m.supply_key(f"pg_tle|{major}") == ("winflex","winflex")
        assert m.supply_key(f"http|{major}") == ("curl","curl")
        exp=(("pg-core:15.20","pg_core") if major==15 else
             ("pg-core:16.16","pg_core") if major==16 else ("winflex","winflex"))
        assert m.supply_key(f"pg_hint_plan|{major}")==exp
    for slot in ("http|20","rum|15"):
        try: m.supply_key(slot)
        except ValueError: pass
        else: raise AssertionError("out of scope")


class Tests(unittest.TestCase):
    def test_fixture(self): exercises(load())


if __name__ == "__main__":
    unittest.main()
