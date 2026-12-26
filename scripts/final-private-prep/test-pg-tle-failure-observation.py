#!/usr/bin/env python3
"""Regression for bounded inner observation after actual pg_tle adapter exit 1."""
import importlib.util,json,pathlib,subprocess
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("pg_tle_failure",ROOT/"build/scripts/pg-tle-failure-observation.py")
w=module("single_slot",BASE/"single-slot-final.py")
d={"adapterPhase":"LOCKED_SDK_INPUTS","reason":"FIXED_RAW_BYTES","exceptionType":"RuntimeException","errorId":"OTHER","scriptClass":"final-ten-msvc.ps1","scriptLine":18}
def emit(obj):return h.PREFIX+json.dumps(obj,separators=(",",":"))+"\n"
def outer(marker):
    out=b"PGEXTWIN_ADAPTER_FAILURE_V1 "+json.dumps(marker,separators=(",",":")).encode()+b"\n"
    p=subprocess.CompletedProcess([],1,out,b"raw error/path/nonpublic")
    o=w.driver_failure_observation(p)["adapterFailure"]
    assert o["adapterExitCode"]==1 and "nonpublic" not in json.dumps(o)
    return o
def main():
    assert h.captured("ignored nonpublic\n"+emit(d))==d
    assert h.captured("ignored nonpublic\n") is None
    assert h.captured(emit(d)+emit(d)) is None
    assert h.captured(emit(dict(d,reason="nonpublic"))) is None
    assert h.captured(emit(dict(d,scriptClass="C:\\Users\\nonpublic"))) is None
    assert h.captured(emit(dict(d,scriptLine=True))) is None
    assert h.captured(emit(dict(d,adapterPhase=[]))) is None
    assert h.captured(emit(dict(d,extra="nonpublic"))) is None
    assert h.captured(h.PREFIX+'{"adapterPhase":"LOCKED_SDK_INPUTS","adapterPhase":"SDK_VERSION"}') is None
    assert h.captured(h.PREFIX+"x"*1025) is None
    obj={"adapterExitCode":1,"pgTleAdapterDetailObserved":True,"pgTleAdapterDetail":d}
    assert outer(obj)["pgTleAdapterDetail"]==d
    assert outer(dict(obj,pgTleAdapterDetail=dict(d,errorId="nonpublic")))["pgTleAdapterDetailObserved"] is False
    assert outer({"adapterExitCode":1,"pgTleAdapterDetailObserved":False})["pgTleAdapterDetailObserved"] is False
    assert outer({"adapterExitCode":1,"nativeStage":"MSVC_COMPILE","nativeExitCode":2,"pgTleAdapterDetailObserved":True,"pgTleAdapterDetail":d})["nativeExitCode"]==2
    print("14/14 bounded pg_tle inner observation fixtures; no GET, approval or actual Run")
if __name__=="__main__":main()
