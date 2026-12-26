#!/usr/bin/env python3
"""Local-only regression of failure observation after reproduced opaque driver exit."""
import importlib.util,json,pathlib,subprocess
BASE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("single_slot",BASE/"single-slot-final.py")
w=importlib.util.module_from_spec(spec);spec.loader.exec_module(w)
def emit(k,obj):return ("PGEXTWIN_"+k+"_FAILURE_V1 "+json.dumps(obj,separators=(",",":"))+"\n").encode("ascii")
d={"driverPhase":"ADAPTER_EXECUTION","reason":"CENTRAL_ADAPTER_FAILED","exceptionType":"RuntimeException","errorId":"CENTRAL_ADAPTER_FAILED","scriptLine":112}
a={"adapterExitCode":1,"nativeStage":"MSVC_COMPILE","nativeExitCode":2}
def test(blob,expected=None):
    p=subprocess.CompletedProcess([],1,blob,b" raw private error C:\\Users\\nonpublic")
    o=w.driver_failure_observation(p)
    assert o["driverExitCode"]==1
    assert b"nonpublic" not in json.dumps(o).encode()
    if expected is not None:assert o["driverMarkerObserved"] is expected
    return o
def main():
    raw=emit("DRIVER",d)+emit("ADAPTER",a)
    o=test(raw,True);assert o["scriptLine"]==112 and o["adapterFailure"]==a
    assert test(b"unclassified output\n",False)=={"driverExitCode":1,"driverMarkerObserved":False}
    test(emit("DRIVER",dict(d,reason="nonpublic")),False)
    test(emit("DRIVER",dict(d,errorId="C:\\Users\\nonpublic")),False)
    test(emit("DRIVER",dict(d,scriptLine=True)),False)
    test(emit("DRIVER",dict(d,driverPhase=[])),False)
    test(emit("DRIVER",dict(d,extra="nonpublic")),False)
    test(emit("DRIVER",d)+emit("DRIVER",d),False)
    test(b"PGEXTWIN_DRIVER_FAILURE_V1 "+b"x"*1025+b"\n",False)
    assert "adapterFailure" not in test(emit("DRIVER",d)+emit("ADAPTER",dict(a,nativeExitCode=True)),True)
    assert "adapterFailure" not in test(emit("DRIVER",d)+emit("ADAPTER",dict(a,nativeStage="nonpublic")),True)
    assert test(emit("ADAPTER",{"exceptionType":"TimeoutExpired"}))["adapterFailure"]=={"exceptionType":"TimeoutExpired"}
    assert test(emit("ADAPTER",{"adapterExitCode":7}))["adapterFailure"]=={"adapterExitCode":7}
    print("13/13 bounded driver-observation fixtures; no GET, real Run, approval or dispatch")
if __name__=="__main__":main()
