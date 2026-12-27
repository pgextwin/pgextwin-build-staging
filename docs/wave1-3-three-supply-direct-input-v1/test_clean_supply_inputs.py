"""Offline real-preimage and direct-argv checks: no original GET or Windows run."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent


def git_blob(raw):
    b = raw.encode("utf-8")
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()


def source_checks(document, extension, manifest_raw, adapter_raw):
    pin = next(x for x in document["sourcePreimages"] if x["extension"] == extension)
    assert git_blob(manifest_raw) == pin["manifestBlob"]
    assert git_blob(adapter_raw) == pin["adapterBlob"]
    d = json.loads(manifest_raw)
    assert d["build"]["toolchain"]["kind"] == pin["kind"]
    rows = [r for r in document["slots"] if r["extension"] == extension]
    assert {r["pgMajor"] for r in rows} == set(d["postgresql"]["majors"])
    for row in rows:
        actual = d["upstream"].get("perPostgresql", {}).get(str(row["pgMajor"]), d["upstream"])
        assert row["source"] == {"repository": d["upstream"]["repository"],
            "ref": actual["ref"], "version": actual["version"], "commit": actual["commit"]}
        assert row["adapterExtra"] in adapter_raw
    return len(rows)


def pin_checks(document, lock_raw, receipt_raw, runner_raw):
    assert git_blob(lock_raw) == document["hostLockBlob"]
    assert git_blob(receipt_raw) == document["hostReceiptEvidenceBlob"]
    specs = {r["key"]:r for r in json.loads(lock_raw)["hostOriginalSpecs"]}
    evidence = json.loads(receipt_raw)
    assert evidence["sourceRun"]["runId"] == str(document["hostRun"])
    assert evidence["sourceRun"]["artifactId"] == str(document["hostArtifact"])
    recs = {r["key"]:r for r in evidence["hostOriginals"]}
    for row in document["slots"]:
        spec, rec = specs[row["supplyKey"]], recs[row["supplyKey"]]
        assert row["origin"] == {"filename":spec["filename"], "url":spec["officialOrigin"],
                                "bytes":spec["bytes"], "sha256":spec["sha256"]}
        assert row["hostReceipt"] == {"filename":rec["receiptFilename"],
            "bytes":rec["receiptBytes"], "sha256":rec["receiptSha256"]}
        assert rec["archive"]["bytes"] == spec["bytes"]
        assert rec["archive"]["sha256"] == spec["sha256"]
        assert row["runnerParameter"] == "-" + spec["hostArgument"] and row["adapterExtra"] == spec["adapterExtra"]
        assert "$" + spec["hostArgument"] in runner_raw
        prefix = "pg_core" if row["supplyKey"].startswith("pg-core:") else row["supplyKey"]
        grant = {"allow_pinned_" + prefix + "_get": True,
                 prefix + "_url":spec["officialOrigin"], prefix + "_sha256":spec["sha256"]}
        if prefix == "pg_core": grant["pg_core_bytes"] = spec["bytes"]
        assert row["requiredGrantValues"] == grant
    assert document["reviewOnly"] and not document["createsApproval"]
    assert len({r["slot"] for r in document["slots"]}) == len(document["slots"])
    return len(document["slots"])


def caller_checks(m, document):
    head = "a" * 40
    for row in document["slots"]:
        args = ["-ExtensionName",row["extension"], "-MatrixJson",json.dumps({
            "major":row["pgMajor"], "upstreamCommit":row["source"]["commit"]}),
            "-UpstreamRepository",row["source"]["repository"],
            "-BuildCommit",head,"-BuildMode","normal"]
        assert m.select(row["slot"],document)==row
        cmd = m.central_command(row,"runner.ps1",args,head)
        assert cmd == ["pwsh","-NoProfile","-File","runner.ps1",*args]
        # Synthetic prior receipt fits this test document only, never production.
        d = copy.deepcopy(document)
        modified = m.select(row["slot"],d)
        raw = json.dumps({"fixtureOnly":True}).encode()
        modified["hostReceipt"] = {"filename":"fixture.json","bytes":len(raw),
                                   "sha256":hashlib.sha256(raw).hexdigest()}
        calls = []
        def dispatch(**kw):
            assert kw["slot"] == row["slot"]
            assert kw["prior_host_receipt"] == {"fixtureOnly":True}
            result = kw["invoke"](row["runnerParameter"],"/virtual/original")
            return result, {"fixtureOnly":True}
        def process(argv,check):
            assert check and argv==[*cmd,row["runnerParameter"],"/virtual/original"]
            calls.append(argv)
            return types.SimpleNamespace(returncode=0)
        kw = dict(slot=row["slot"],document=d,actual_head=head,
            original_verified_approval={"workflow_head":head},original_host_receipt_raw=raw,
            host=None,owned_run_root="/virtual",supply=types.SimpleNamespace(invoke_with_supply=dispatch),
            actual_clean_runner="runner.ps1",actual_central_args=args,run_process=process)
        result, _ = m.run(**kw)
        assert result == 0 and len(calls)==1
        try: m.run(**{**kw,"original_host_receipt_raw":b"wrong"})
        except ValueError: pass
        else: raise AssertionError("wrong receipt accepted")
        try: m.central_command(row,"runner.ps1",args+["-PinnedWinFlexArchivePath","other"],head)
        except ValueError: pass
        else: raise AssertionError("extra source accepted")
        assert len(calls)==1
    return len(document["slots"])


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--host-lock",type=Path,required=True)
    p.add_argument("--host-evidence",type=Path,required=True)
    p.add_argument("--staging-root",type=Path,required=True)
    args=p.parse_args()
    d=json.loads((HERE/"supply-inputs.json").read_text())
    spec=importlib.util.spec_from_file_location("caller",HERE/"clean-supply-input.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    for ext in ("pg_tle","pg_hint_plan","http"):
        root=args.staging_root/"extensions"/ext
        print(ext,source_checks(d,ext,(root/"extension.json").read_text(),(root/"adapter.ps1").read_text()))
    print("pins",pin_checks(d,args.host_lock.read_text(),args.host_evidence.read_text(),
                           (args.staging_root/"scripts/invoke-central-build.ps1").read_text()))
    print("caller",caller_checks(mod,d))


if __name__ == "__main__":
    main()
