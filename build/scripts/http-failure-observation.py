#!/usr/bin/env python3
"""Bounded actual HTTP failure observation only; no raw diagnostics returned."""
import json,subprocess
from pathlib import Path
PREFIX="PGEXTWIN_HTTP_ADAPTER_FAILURE_V1 "
STAGES={"LOAD_MSVC_HELPER","UPSTREAM_IDENTITY","SDK_VERSION","VERSION_AND_CONTROL","CURL_WORKSPACE","CURL_LOCAL_ORIGINAL","CURL_EXTRACT","CURL_COPYING","MSVC_ENVIRONMENT","CMAKE_DISCOVERY","CMAKE_CONFIGURE","CMAKE_PROFILE","CMAKE_BUILD","CMAKE_INSTALL","CURL_STATIC_OUTPUT","PATCH_EXACT","HTTP_SOURCE_EXPORTS","NATIVE_COMMAND_PREPARATION","NATIVE_COMPILE_LINK","DLL_EXPORT_CHECK","BUILD_OBSERVATION","CURL_CLEANUP","PARSE_ADAPTER"}
REASONS={"UNCLASSIFIED_HTTP_EXCEPTION","INVALID_UPSTREAM_IDENTITY","PINNED_HTTP_VERSION","MISSING_SQL_VERSION","HOLD_HTTP_CURL_LOCAL_ORIGINAL","CMAKE_NOT_FOUND","HTTP_PATCH_FAILED","HTTP_SOURCE_MISSING","HTTP_MAGIC_INIT_FINI_MISSING","HTTP_BUILD_FILE_REQUIRED","HTTP_CMAKE_TOOL_OBSERVATION_REQUIRED","HTTP_OWNED_CURL_WORK_CLEANUP_FAILED","MSVC_ENVIRONMENT_NOT_FOUND","UPSTREAM_COMMIT_MISMATCH","CONTROL_VERSION_MISMATCH","CURL_COPYING_SHA_MISMATCH","CURL_SHA_MISMATCH","CURL_STATIC_LIBRARY_MISSING","HTTP_REQUIRED_EXPORT_MISSING","NATIVE_NONZERO_EXIT","HTTP_ADAPTER_PARSE_FAILED","MSVC_X64_TOOLS","MSVC_X64_CL_NOT_FOUND","MSVC_X64_LINK_NOT_FOUND","MSVC_X64_DUMPBIN_NOT_FOUND","MSVC_TOOLCHAIN_CHANGED"}
# Only the eight fixed build fact inputs and bounded reference shape labels.
# No cache value, host path or alternate executable is serialized.
OBSERVATION_MEMBERS={"CMAKE_C_COMPILER","CMAKE_MAKE_PROGRAM","MSVC_CL","MSVC_LINK","MSVC_DUMPBIN","CMAKE_EXE","CURL_STATIC_LIB","HTTP_DLL"}
PATH_KINDS={"EMPTY","CONTROL_CHAR","QUOTED","EDGE_WHITESPACE","FULL_PATH","BARE_CL","BARE_NINJA","BARE_NMAKE","BARE_CMAKE","BARE_LINK","BARE_DUMPBIN","BARE_OTHER","RELATIVE","OTHER"}
REASONS.update("HTTP_MEMBER_PATH_NOT_FOUND_"+member+"_"+kind for member in OBSERVATION_MEMBERS for kind in PATH_KINDS)
REASONS.update("HTTP_MEMBER_GET_ITEM_FAILED_"+member+"_"+kind for member in OBSERVATION_MEMBERS for kind in PATH_KINDS)
GET_ITEM_CATEGORIES={"ObjectNotFound","InvalidArgument","InvalidData","InvalidOperation","PermissionDenied","SecurityError","ResourceUnavailable","ReadError","OpenError","NotSpecified","InvalidType","MetadataError","LimitsExceeded","OperationStopped","OTHER"}
REASONS.update("CMAKE_PROFILE_"+k+"_ON" for k in ("BUILD_STATIC_LIBS","CURL_USE_SCHANNEL","USE_WIN32_IDN"))
REASONS.update("CMAKE_PROFILE_"+k+"_OFF" for k in ("BUILD_SHARED_LIBS","CURL_USE_OPENSSL","CURL_USE_MBEDTLS","CURL_USE_WOLFSSL","CURL_USE_GNUTLS","CURL_USE_RUSTLS","CURL_USE_GSASL","CURL_USE_GSSAPI","ENABLE_ARES","USE_QUICHE","USE_LIBIDN2","CURL_USE_LIBPSL","CURL_USE_LIBSSH2","CURL_USE_LIBSSH","USE_NGHTTP2"))
TYPES={"ParserError","RuntimeException","CmdletInvocationException","ActionPreferenceStopException","ParameterBindingException","CommandNotFoundException","ItemNotFoundException","IOException","UnauthorizedAccessException","InvalidOperationException","ArgumentException","FileNotFoundException","DirectoryNotFoundException","NativeCommandExitException","MethodInvocationException","PropertyNotFoundException","ParseException","OTHER"}
IDS={"PropertyNotFoundStrict","MethodNotFound","PropertyAssignmentException","ParameterBindingFailed","ParameterBindingValidationException","ParameterBindingException","CommandNotFoundException","NativeCommandExitException","RuntimeException","InvalidOperation","ItemNotFoundException","PathNotFound","PathNotFound,Microsoft.PowerShell.Commands.GetContentCommand","PathNotFound,Microsoft.PowerShell.Commands.ResolvePathCommand","PathNotFound,Microsoft.PowerShell.Commands.GetItemCommand","PathNotFound,Microsoft.PowerShell.Commands.RemoveItemCommand","OTHER"}
SCRIPT_CLASSES={"adapter.ps1","msvc-direct-build.ps1","final-local-tar-original.ps1","OTHER"}
NATIVE_STAGES={"GIT_HEAD","PG_CONFIG","TAR_EXTRACT","CMAKE_CONFIGURE","CMAKE_BUILD","CMAKE_INSTALL","GIT_PATCH","CMD_WRAPPER","MSVC_COMPILE","MSVC_LINK","DLL_EXPORTS","DLL_IMPORTS"}
PARSE_STATUS={"PARSE_OK_NO_INNER_MARKER","PARSE_FAILED","PARSE_UNAVAILABLE","NOT_REQUIRED"}
def detail(obj):
    keys={"adapterPhase","reason","exceptionType","errorId","scriptClass","scriptLine","nativeStage","nativeExitCode"}
    if not isinstance(obj,dict) or set(obj) not in (keys,keys|{"errorCategory"}):return None
    for k,allowed in (("adapterPhase",STAGES),("reason",REASONS),("exceptionType",TYPES),("errorId",IDS),("scriptClass",SCRIPT_CLASSES)):
        if type(obj[k]) is not str or obj[k] not in allowed:return None
    if "errorCategory" in obj:
        if (obj["adapterPhase"] not in ("NATIVE_COMMAND_PREPARATION","BUILD_OBSERVATION")
            or not obj["reason"].startswith(("HTTP_MEMBER_GET_ITEM_FAILED_","HTTP_MEMBER_PATH_NOT_FOUND_"))
            or type(obj["errorCategory"]) is not str or obj["errorCategory"] not in GET_ITEM_CATEGORIES):return None
    if type(obj["scriptLine"]) is not int or not 0<=obj["scriptLine"]<=100000:return None
    stage,code=obj["nativeStage"],obj["nativeExitCode"]
    if stage is None:
        if code is not None:return None
    elif type(stage) is not str or stage not in NATIVE_STAGES or type(code) is not int or code==0 or not -2147483648<=code<=4294967295:return None
    return dict(obj)
def pairs(xs):
    d={}
    for k,v in xs:
        if k in d:raise ValueError("duplicate observation")
        d[k]=v
    return d
def captured(stdout):
    if not isinstance(stdout,str):return None
    hits=[s[len(PREFIX):] for s in stdout.splitlines() if s.startswith(PREFIX)]
    if len(hits)!=1 or len(hits[0])>1024:return None
    try:return detail(json.loads(hits[0],object_pairs_hook=pairs))
    except (ValueError,TypeError):return None
def parse_after_failure(adapter,run=subprocess.run):
    # Only parse the actual fixed local script if the adapter returned nonzero
    # without a bounded inner marker. Never execute it or print parse messages.
    # Source is passed via stdin; no private path in output. This observation
    # cannot change the adapter's original exit status.
    cmd="$source=[Console]::In.ReadToEnd();$tokens=$null;$errors=$null;[void][System.Management.Automation.Language.Parser]::ParseInput($source,[ref]$tokens,[ref]$errors);if($errors.Count -eq 0){[Console]::Out.WriteLine('HTTP_PARSE_OK')}else{[Console]::Out.WriteLine('HTTP_PARSE_FAILED '+[int]$errors[0].Extent.StartLineNumber);exit 1}"
    try:
        p=Path(adapter)
        raw=p.read_bytes()
        if not 0<len(raw)<=262144:return "PARSE_UNAVAILABLE",None
        q=run(["pwsh","-NoLogo","-NoProfile","-NonInteractive","-Command",cmd],input=raw,capture_output=True,timeout=20)
        if q.returncode==0 and q.stdout.strip()==b"HTTP_PARSE_OK":return "PARSE_OK_NO_INNER_MARKER",None
        import re
        m=re.fullmatch(rb"HTTP_PARSE_FAILED ([0-9]{1,6})",q.stdout.strip())
        if q.returncode==1 and m:
            d=detail({"adapterPhase":"PARSE_ADAPTER","reason":"HTTP_ADAPTER_PARSE_FAILED","exceptionType":"ParserError","errorId":"OTHER",
                "scriptClass":"adapter.ps1","scriptLine":int(m.group(1)),"nativeStage":None,"nativeExitCode":None})
            if d is not None:return "PARSE_FAILED",d
    except (OSError,ValueError,TypeError,subprocess.TimeoutExpired):pass
    return "PARSE_UNAVAILABLE",None
