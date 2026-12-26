#!/usr/bin/env python3
"""Offline dispatch packet shape and renderer test. No external command execution."""
import argparse, importlib.util, pathlib, re, shlex

BASE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("render",BASE/"render-bridge-serial-command.py")
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)

def main():
    p=argparse.ArgumentParser();p.add_argument("--candidate",type=pathlib.Path,required=True);a=p.parse_args()
    edges=r.rows("edges.jsonl");ops=r.rows("runtime-operations.jsonl");prods=r.rows("producer-operations.jsonl")
    workflow=(a.candidate/".github/workflows/single-slot-final.yml").read_text()
    keys=set(re.findall(r"^      ([a-z_]+):$",workflow.split("permissions:")[0],re.M))
    assert keys=={"expected_commit","allow_pinned_get","slot","mode","sdk_preflight","private_input_envelope"}
    assert len(edges)==21 and len({x["edge"] for x in edges})==21
    assert [x["order"] for x in edges]==list(range(1,22))
    assert sum(x["dispatchThisRow"] for x in edges)==9
    assert [x["stage"] for x in edges]==["record"]*6+["analyze"]*9+["timeseries"]*6
    assert len(ops)==9 and len(prods)==9
    n=1
    def check_template(kind,key,phase):
        t=r.command(kind,key,phase)
        names=r.required(t);vals={name:"/synthetic path/"+name for name in names}
        if "actualCandidateHead" in names:vals["actualCandidateHead"]="a"*40
        resolved=r.bind(t,vals)
        assert all(isinstance(v,str) for v in resolved["argv"])
        if phase=="dispatch":
            assert resolved["argv"]==["gh","workflow","run","single-slot-final.yml","--repo","pgextwin/private-prep","--ref","candidate/final-296-v1","--json"]
            assert resolved["stdinFile"]==vals["dispatchInputFile"]
            assert r.as_shell(resolved).endswith(" < "+shlex.quote(vals["dispatchInputFile"]))
        elif phase in ("frame","pack"):
            assert "--expected-commit" in resolved["argv"] and "a"*40 in resolved["argv"]
            assert "frame" in resolved["argv"] if phase=="frame" else "pack" in resolved["argv"]
        if phase=="pack":assert vals["independentNewApprovalFile"] in resolved["argv"]
        if phase=="frame":assert vals["freshLivePreflight"] in resolved["argv"]
    for e in edges:
        row=r.command("edge",e["edge"],"describe")
        assert row["operation"]["slot"]==e["slot"] and set(e["inputs"])==keys
        if e["dispatchThisRow"]:
            for phase in ("frame","pack","dispatch"):check_template("edge",e["edge"],phase);n+=1
            if e["stage"]!="analyze":check_template("edge",e["edge"],"rollover");n+=1
        else:
            try:r.command("edge",e["edge"],"dispatch")
            except ValueError:pass
            else:raise AssertionError("duplicate owner command")
            n+=1
    for x in prods:
        key=x["producer"];assert set(x["inputs"])==keys
        assert x["oldWireState"].startswith("NOT_OBSERVED")
        for phase in ("probe","source","frame","pack","dispatch"):check_template("producer",key,phase);n+=1
        if key.startswith("pgfr_record|"):check_template("producer",key,"prepare-provider");n+=1
    print(f"{n}/{n} offline command rendering / binding / duplicate-control / workflow-key cases; no command dispatched or executed")
if __name__=="__main__":main()
