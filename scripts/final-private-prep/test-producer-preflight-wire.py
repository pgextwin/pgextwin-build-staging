#!/usr/bin/env python3
"""Known producer preflight readback gap only; no actual Run/Windows or new gate."""
import argparse, ast, pathlib, types

BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]

def value(n,env):
    return eval(compile(ast.fix_missing_locations(ast.Expression(n)),"<actual-field-expression>","eval"),{"__builtins__":{}},env)

def need(ok,code):
    if not ok:raise ValueError(code)
def refuse(fn):
    try:fn()
    except (ValueError,KeyError,TypeError):return
    raise AssertionError("expected original guard/capsule mismatch")

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--wrapper",type=pathlib.Path,default=BASE/"single-slot-final.py")
    a.add_argument("--driver",type=pathlib.Path,default=ROOT/"build/scripts/invoke-final-private-diagnostic.ps1")
    args=a.parse_args()
    source=args.wrapper.read_text(encoding="utf-8")
    ps=args.driver.read_text(encoding="utf-8")
    tree=ast.parse(source)
    run=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
    # Capture must be after the *actual same Run* full frame_inputs validation
    # and before any SDK retrieval/build. The prior PGPORT time is not copied.
    guards=[n for n in ast.walk(run) if isinstance(n,ast.Assign) and
            any(isinstance(t,ast.Name) and t.id=="guard_epoch" for t in n.targets)]
    assert len(guards)==1
    guard=guards[0]
    assert ast.unparse(guard.value)=="int(time.time())"
    line=source.splitlines()
    assert "fr,ar,q,m,fh,ah,prior_sdk=frame_inputs(" in line[guard.lineno-4]
    n=1
    prepared=[d for d in ast.walk(run) if isinstance(d,ast.Dict) and
              any(isinstance(k,ast.Constant) and k.value=="actualGuardObservedEpoch" for k in d.keys)]
    assert len(prepared)==1
    fields={k.value:v for k,v in zip(prepared[0].keys,prepared[0].values) if isinstance(k,ast.Constant)}
    cap="v1:fixture-scope:"+"a"*40+":100:"+"b"*64+":"+"c"*64
    env={"guard_epoch":101,"q":{"input_values":{"sdk_preflight":cap}}}
    assert value(fields["actualGuardObservedEpoch"],env)==101
    assert value(fields["actualSdkPreflight"],env)==cap;n+=1
    # Execute the exact new outer echo check with synthetic values only.
    matches=[v for v in ast.walk(run) if isinstance(v,ast.If) and
             any(isinstance(x,ast.Constant) and x.value=="ACTUAL_BUILD_PREFLIGHT_READBACK_BINDING" for x in ast.walk(v))]
    echo=min(matches,key=lambda x:x.end_lineno-x.lineno)
    assert ast.unparse(echo.test)=="mode == 'BUILD_COMPARE'"
    compiled=compile(ast.fix_missing_locations(ast.Module(body=[echo],type_ignores=[])),"<actual-outer-echo>","exec")
    def check(preflight,mode="BUILD_COMPARE"):
        exec(compiled,{"__builtins__":{"type":type,"int":int},"mode":mode,"result":{"stage":{"preflight":preflight}},
                       "guard_epoch":101,"args":types.SimpleNamespace(sdk_preflight=cap),"q":env["q"],
                       "parse":lambda _:{"recorded_epoch":100},"local_read":lambda _:b"fixture","ar":"fixture","need":need})
    exact={"guardObservedEpoch":101,"sdkPreflight":cap,"issuedEpoch":100}
    check(exact);n+=1
    for wrong in ({},dict(exact,guardObservedEpoch=100),dict(exact,guardObservedEpoch=True),
                  dict(exact,sdkPreflight=cap+"changed"),dict(exact,issuedEpoch=101)):
        refuse(lambda:check(wrong));n+=1
    check({},"BRIDGE_WITNESS");n+=1
    # Static inter-language wiring check: the driver outputs the original
    # observed guard and already validated capsule, not a re-created clock.
    begin=ps.index("$producerPreflight=@{approvalRecordSha256=$i.actualApprovalSha256}")
    end=ps.index("Need ($SlotKey -cmatch",begin)
    block=ps[begin:end]
    assert "if ($Mode -ceq 'BUILD_COMPARE')" in block
    assert "$guard=$i.actualGuardObservedEpoch" in block and "$capsule=$i.actualSdkPreflight" in block
    assert "$capsule -ceq $i.semanticInputs.sdk_preflight" in block
    assert "$capsule -ceq $expectedCapsule" in block
    assert "$producerPreflight.guardObservedEpoch=$guard" in block and "$producerPreflight.sdkPreflight=$capsule" in block
    assert "Get-Date" not in block and "DateTime" not in block
    assert "stage=@{candidateInputManifestSha256=$i.actualFrameSha256;preflight=$producerPreflight;" in ps
    assert ps.count("$producerPreflight.guardObservedEpoch=")==1 and ps.count("$producerPreflight.sdkPreflight=")==1;n+=1
    print(f"{n}/{n} exact new Python wiring/echo and PowerShell static output binding checks; synthetic fixtures only; no Windows or Run")
if __name__=="__main__":main()
