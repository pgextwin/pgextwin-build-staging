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
    # Source-level regression of the real #773 MSVC_LINK path failure:
    # the three observed paths must be the same paths embedded in actual
    # native invocations, not a fresh Get-Command discovery after the build.
    source=path.read_text(encoding="utf-8")
    assert "Get-Command -Name $key -CommandType Application" not in source
    assert "$vs=Initialize-MsvcEnvironment -RequiredTools @('cl.exe', 'link.exe', 'dumpbin.exe')" in source
    assert "Join-Path $vc 'bin\\Hostx64\\x64'" in source
    assert "Join-Path $bin 'link.exe'" in source and "Test-Path -LiteralPath $link -PathType Leaf" in source
    assert source.index('$msvcBefore=[ordered]@{')<source.index('$output = @(& cmd.exe /d /c $cmd)')<source.index('$tools=[ordered]@{')
    assert source.count("Get-HttpBuildFileFact -Path $link -Member 'MSVC_LINK'")==2
    assert "        $curlLibPath,\n        $link))" in source and "        $objPath,\n        $cl))" in source
    assert source.count("$dump + '\" /nologo /") == 2
    assert "$msvcBefore[$key].sha256 -cne $tools[$key].sha256" in source
    assert h.captured(emit(dict(missing,adapterPhase="NATIVE_COMMAND_PREPARATION",reason="MSVC_X64_TOOLS"))) is not None
    assert h.captured(emit(dict(missing,reason="MSVC_TOOLCHAIN_CHANGED"))) is not None
    for role in ("CL","LINK","DUMPBIN"):
        reason="MSVC_X64_"+role+"_NOT_FOUND"
        assert h.captured(emit(dict(missing,adapterPhase="NATIVE_COMMAND_PREPARATION",reason=reason))) is not None
    for member in h.OBSERVATION_MEMBERS:
        for kind in h.PATH_KINDS:
            assert h.captured(emit(dict(missing,reason="HTTP_MEMBER_PATH_NOT_FOUND_"+member+"_"+kind))) is not None
    # Reproduce actual #777 retry evidence: both prior exception labels were
    # OTHER; the Get-Item lookup itself must still retain member and path kind.
    prior=dict(missing,reason="UNCLASSIFIED_HTTP_EXCEPTION",exceptionType="OTHER",errorId="OTHER",scriptLine=357)
    assert h.captured(emit(prior))==prior and "errorCategory" not in prior
    unknown=dict(missing,reason="HTTP_MEMBER_GET_ITEM_FAILED_CMAKE_EXE_EMPTY",exceptionType="OTHER",errorId="OTHER",errorCategory="InvalidArgument")
    assert h.captured(emit(unknown))==unknown
    assert outer({"adapterExitCode":1,"httpAdapterDetailObserved":True,"httpAdapterDetail":unknown,"httpAdapterParseObservation":"NOT_REQUIRED"})["httpAdapterDetail"]==unknown
    assert h.captured(emit(dict(unknown,errorCategory="private raw message"))) is None
    assert h.captured(emit(dict(unknown,reason="UNCLASSIFIED_HTTP_EXCEPTION"))) is None
    assert h.captured(emit(dict(unknown,adapterPhase="CMAKE_BUILD"))) is None
    assert h.captured(emit(dict(unknown,reason="HTTP_MEMBER_GET_ITEM_FAILED_UNKNOWN_FULL_PATH"))) is None
    assert h.captured(emit(dict(unknown,reason="HTTP_MEMBER_GET_ITEM_FAILED_CMAKE_EXE_C:\\Users\\private"))) is None
    assert source.index("$script:httpObservationOperation='GET_ITEM'")<source.index("$item=Get-Item -LiteralPath $Path -ErrorAction Stop")<source.index("$script:httpObservationOperation='NONE'",source.index("$item=Get-Item -LiteralPath $Path -ErrorAction Stop"))
    assert "elseif ($kind -ceq 'ItemNotFoundException')" in source
    for member in h.OBSERVATION_MEMBERS:
        for kind in h.PATH_KINDS:
            assert h.captured(emit(dict(unknown,reason="HTTP_MEMBER_GET_ITEM_FAILED_"+member+"_"+kind))) is not None
    # Reproduce the observed CONTROL_CHAR collision without raw MSVC output.
    # #780 assigned the joined dumpbin stdout to the same variable as exe path;
    # the synthetic joined output necessarily contains CR/LF, not a file path.
    import re
    dummy_path="C:\\fixed-toolset\\Hostx64\\x64\\dumpbin.exe"
    synthetic_output=["dummy export line","dummy import line"]
    overwritten="\r\n".join(synthetic_output)
    assert re.search(r"[\x00-\x1f\x7f]",overwritten) and not re.search(r"[\x00-\x1f\x7f]",dummy_path)
    assert len(re.findall(r"(?m)^\s*\$dump\s*=",source))==1 and "$dump=[IO.Path]::GetFullPath" in source
    assert "$dumpText = $output -join [Environment]::NewLine" in source
    assert "$dumpText -notmatch" in source and "[regex]::Matches($dumpText," in source
    assert source.count("Get-HttpBuildFileFact -Path $dump -Member 'MSVC_DUMPBIN'")==2
    print(f"54/54 bounded HTTP observation and source-binding fixtures + {2*len(h.OBSERVATION_MEMBERS)*len(h.PATH_KINDS)} fixed reason combinations; no actual Windows, GET, approval or dispatch")
if __name__=="__main__":main()
