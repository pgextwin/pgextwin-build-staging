#!/usr/bin/env python3
"""Replay only the known final-stage libpq projection omission, offline.

The input #814 files are the previously measured bounded public facts, not
original private Run readbacks; the original private ZIPs are not acquired
or rewritten by this test. No Windows, acquisition, or full review claim.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import pathlib

def blob(raw):
    return hashlib.sha1(("blob %d\0" % len(raw)).encode()+raw).hexdigest()

def read_exact(path,pin):
    raw=path.read_bytes()
    assert blob(raw)==pin
    return raw

def stage_projection(raw):
    tree=ast.parse(raw)
    run=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="run")
    found=[n.value for n in ast.walk(run) if isinstance(n,ast.Assign) and
           any(isinstance(t,ast.Name) and t.id=="readback" for t in n.targets)]
    assert len(found)==1 and isinstance(found[0],ast.Dict)
    stage=next(v for k,v in zip(found[0].keys,found[0].values)
               if isinstance(k,ast.Constant) and k.value=="stage")
    assert isinstance(stage,ast.Dict)
    return {k.value:v for k,v in zip(stage.keys,stage.values) if isinstance(k,ast.Constant)}

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--old-source",type=pathlib.Path,required=True)
    a.add_argument("--receipts",type=pathlib.Path,required=True)
    a.add_argument("--install-maps",type=pathlib.Path,required=True)
    a.add_argument("--reviewer-662",type=pathlib.Path,required=True)
    args=a.parse_args()
    src=pathlib.Path(__file__).with_name("timeseries-runtime.py").read_bytes()
    old=read_exact(args.old_source,"efc9a0d130515eda4c62c59e96b600c48237880c")
    receipts=json.loads(read_exact(args.receipts,"c6197ba426a6a426517a62207f0e23982f45d3b5"))
    maps=json.loads(read_exact(args.install_maps,"8d2b8fdb8fd1f94e1dea242d8af362453dc315b9"))
    read_exact(args.reviewer_662,"ecb1e750677303774490cf7fb634e5526532f6fa")
    s=importlib.util.spec_from_file_location("reviewed_662",args.reviewer_662)
    reviewer=importlib.util.module_from_spec(s);s.loader.exec_module(reviewer)
    # Proven minimal change. This excludes altered runtime, acquisition,
    # isolation, cleanup, expected output, or validator logic.
    needle=b'"tools":tools,"runtimePortObservation":actual["runtimePortObservation"]'
    assert old.count(needle)==1 and src==old.replace(needle,
        b'"tools":tools,"derivedLibpqZipMember":libpq,"runtimePortObservation":actual["runtimePortObservation"]')
    legacy=stage_projection(old);fixed=stage_projection(src)
    key="derivedLibpqZipMember"
    assert set(fixed)==set(legacy)|{key} and all(ast.dump(legacy[k])==ast.dump(fixed[k]) for k in legacy)
    expr=fixed[key]
    assert isinstance(expr,ast.Name) and expr.id=="libpq"
    # Evaluate the actual one added field expression for each retained
    # observed libpq byte/hash fact. Do not manufacture a whole readback,
    # a true approval, or a fake actual Run.
    missing=passed=0
    for major in (16,15,17,18):
        obs=receipts["runtime"]["timeseries|"+str(major)]
        size,digest=maps["sdk:"+str(major)]["bin/libpq.dll"]
        assert obs["status"]=="PASS_UPSTREAM_REGRESS_1_OF_3_POLICY_A"
        assert obs["libpqSha256"]==digest and obs["samePackageBindingPending"] is True
        libpq={"bytes":size,"sha256":digest}
        try:
            reviewer.strict_member(legacy[key])
            raise AssertionError("legacy stage projection unexpectedly contains the field")
        except KeyError:
            missing+=1
        field=eval(compile(ast.fix_missing_locations(ast.Expression(expr)),"<one-existing-fact>","eval"),
                   {"__builtins__":{}},{"libpq":libpq})
        reviewer.strict_member(field)
        assert field==libpq and field["sha256"]==obs["libpqSha256"]
        passed+=1
        print(f"PG{major}: observed Run {obs['identity']['run']}; old final projection missing, corrected field {size}B matches measured digest")
    assert missing==passed==4
    print("4/4 legacy projection failures reproduced, 4/4 corrected field checks; actual #814 measured facts only, no original receipt replay, final/dispatch=0")

if __name__=="__main__":
    main()
