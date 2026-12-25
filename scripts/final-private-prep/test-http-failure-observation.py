#!/usr/bin/env python3
"""Offline receipt boundary tests for actual failed HTTP adapter observation."""
import importlib.util,json,pathlib,subprocess
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def module(name,path):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
h=module("http_failure",ROOT/"build/scripts/http-failure-observation.py")
w=module("single_slot",BASE/"single-slot-final.py")
d={"adapterPhase":"CMAKE_PROFILE","reason":"CMAKE_PROFILE_CURL_USE_SCHANNEL_ON","exceptionType":"RuntimeException","errorId":"OTHER","scriptClass":"adapter.ps1","scriptLine":184,"nativeStage":None,"nativeExitCode":None}
native=dict(d,adapterPhase="NATIVE_COMPILE_LINK",reason="NATIVE_NONZERO_EXIT",nativeStage="MSVC_LINK",nativeExitCode=2)
def emit(obj):return h.PREFIX+json.dumps(obj,separators=(",",":"))+"\n"
def outer(marker):
    out=b"PGEXTWIN_ADAPTER_FAILURE_V1 "+json.dumps(marker,separators=(",",":")).encode()+b"\n"
    p=subprocess.CompletedProcess([],1,out,b"raw error/private path")
    o=w.driver_failure_observation(p)["adapterFailure"]
    assert o["adapterExitCode"]==1 and "private path" not in json.dumps(o)
    return o
def main():
    assert h.captured("ignored raw stderr/paths\n"+emit(d))==d
    assert h.captured(emit(native))==native
    assert h.captured("no marker") is None
    assert h.captured(emit(d)+emit(d)) is None
    assert h.captured(emit(dict(d,reason="arbitrary raw message"))) is None
    assert h.captured(emit(dict(d,scriptClass="C:\\Users\\private"))) is None
    assert h.captured(emit(dict(d,scriptLine=True))) is None
    assert h.captured(emit(dict(d,adapterPhase=[]))) is None
    assert h.captured(emit(dict(d,extra="private"))) is None
    assert h.captured(emit(dict(native,nativeExitCode=0))) is None
    assert h.captured(emit(dict(native,nativeExitCode=True))) is None
    assert h.captured(emit(dict(native,nativeStage=None))) is None
    assert h.captured(h.PREFIX+'{"adapterPhase":"CURL_COPYING","adapterPhase":"CMAKE_BUILD"}') is None
    assert h.captured(h.PREFIX+"x"*1025) is None
    obj={"adapterExitCode":1,"httpAdapterDetailObserved":True,"httpAdapterDetail":native,"httpAdapterParseObservation":"NOT_REQUIRED"}
    assert outer(obj)["httpAdapterDetail"]==native
    assert outer(dict(obj,httpAdapterDetail=dict(d,errorId="private")))["httpAdapterDetailObserved"] is False
    assert outer({"adapterExitCode":1,"httpAdapterDetailObserved":False,"httpAdapterParseObservation":"PARSE_OK_NO_INNER_MARKER"})["httpAdapterParseObservation"]=="PARSE_OK_NO_INNER_MARKER"
    path=ROOT/"build/extensions/http/adapter.ps1"
    def parser(code,stdout):
        def run(args,**kw):
            assert args[:4]==["pwsh","-NoLogo","-NoProfile","-NonInteractive"] and kw["input"]==path.read_bytes() and kw["capture_output"] is True
            # Local synthetic process output, not actual Windows parser result.
            return subprocess.CompletedProcess(args,code,stdout,b"raw parser message/private")
        return run
    assert h.parse_after_failure(path,parser(0,b"HTTP_PARSE_OK\n"))==("PARSE_OK_NO_INNER_MARKER",None)
    status,detail=h.parse_after_failure(path,parser(1,b"HTTP_PARSE_FAILED 24\n"))
    assert status=="PARSE_FAILED" and detail["adapterPhase"]=="PARSE_ADAPTER" and detail["scriptLine"]==24
    assert outer({"adapterExitCode":1,"httpAdapterDetailObserved":True,"httpAdapterDetail":detail,"httpAdapterParseObservation":status})["httpAdapterDetail"]==detail
    assert h.parse_after_failure(path,parser(1,b"HTTP_PARSE_FAILED private"))==("PARSE_UNAVAILABLE",None)
    missing=dict(d,adapterPhase="BUILD_OBSERVATION",reason="HTTP_MEMBER_PATH_NOT_FOUND_CMAKE_MAKE_PROGRAM_BARE_NINJA",exceptionType="ItemNotFoundException",errorId="PathNotFound,Microsoft.PowerShell.Commands.GetItemCommand")
    assert h.captured(emit(missing))==missing
    assert outer({"adapterExitCode":1,"httpAdapterDetailObserved":True,"httpAdapterDetail":missing,"httpAdapterParseObservation":"NOT_REQUIRED"})["httpAdapterDetail"]==missing
    assert h.captured(emit(dict(missing,reason="HTTP_MEMBER_PATH_NOT_FOUND_CMAKE_MAKE_PROGRAM_C:\\Users\\private"))) is None
    assert h.captured(emit(dict(missing,reason="HTTP_MEMBER_PATH_NOT_FOUND_UNDECLARED_FULL_PATH"))) is None
    for member in h.OBSERVATION_MEMBERS:
        for kind in h.PATH_KINDS:
            assert h.captured(emit(dict(missing,reason="HTTP_MEMBER_PATH_NOT_FOUND_"+member+"_"+kind))) is not None
    print(f"25/25 bounded HTTP inner/outer/parse-observation fixtures + {len(h.OBSERVATION_MEMBERS)*len(h.PATH_KINDS)} fixed reason combinations; no actual Windows, GET, approval or dispatch")
if __name__=="__main__":main()
