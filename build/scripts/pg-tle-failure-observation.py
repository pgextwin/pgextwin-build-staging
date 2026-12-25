#!/usr/bin/env python3
"""Bounded observation of the exact pg_tle adapter failure; not an acceptance gate."""
import json
PREFIX="PGEXTWIN_PG_TLE_ADAPTER_FAILURE_V1 "
STAGES={"LOAD_MSVC_HELPER","UPSTREAM_IDENTITY","SDK_VERSION","VERSION_AND_CONTROL_TEMPLATE","LOCKED_SDK_INPUTS","WINFLEX_ARCHIVE_IDENTITY","PATCH_EXACT","WINFLEX_EXTRACT_AND_INPUT","WINFLEX_GENERATE","WINFLEX_VERIFY","WINFLEX_CLEANUP","PATCHED_SOURCE_VERIFY","NATIVE_COMPILE_AND_LINK","CONTROL_AND_REPORT"}
REASONS={"INVALID_UPSTREAM_IDENTITY","PINNED_PG_TLE_VERSION","MISSING_SQL_VERSION","MAKEFILE_SCHEMA","HOLD_WIN_FLEX_ORIGINAL_PROVISIONING","WINFLEX_MEMBER_ROSTER","PREGENERATED_SCANNER","GENERATED_SCANNER_SIZE","LOCKED_RECIPE_ROSTER","NONFRESH_CONTROL","FIXED_MEMBER_MISSING","REPARSE_INPUT","FIXED_RAW_BYTES","LOCKED_SOURCE_IDENTITY","MISSING_SDK_LOCK","SDK_VERSION_MISMATCH","AMBIENT_COMPILER_FLAGS","MSVC_X64_TOOLS","NONFRESH_BUILD_OUTPUT","NONFRESH_OBJECT","OBJECT_SIZE","DLL_SIZE","DLL_EXPORT_ROSTER","DLL_MACHINE","POSTGRES_IMPORT_EXPORT","TOOLCHAIN_CHANGED","NONFRESH_REPORT","UNCLASSIFIED_PG_TLE_EXCEPTION"}
TYPES={"RuntimeException","CmdletInvocationException","ActionPreferenceStopException","ParameterBindingException","CommandNotFoundException","ItemNotFoundException","IOException","UnauthorizedAccessException","InvalidOperationException","ArgumentException","FileNotFoundException","DirectoryNotFoundException","NativeCommandExitException","MethodInvocationException","PropertyNotFoundException","ParseException","OTHER"}
IDS={"PropertyNotFoundStrict","MethodNotFound","PropertyAssignmentException","ParameterBindingFailed","ParameterBindingValidationException","ParameterBindingException","CommandNotFoundException","NativeCommandExitException","RuntimeException","InvalidOperation","ItemNotFoundException","PathNotFound","PathNotFound,Microsoft.PowerShell.Commands.GetContentCommand","PathNotFound,Microsoft.PowerShell.Commands.ResolvePathCommand","PathNotFound,Microsoft.PowerShell.Commands.GetItemCommand","PathNotFound,Microsoft.PowerShell.Commands.RemoveItemCommand","OTHER"}
SCRIPT_CLASSES={"adapter.ps1","final-ten-msvc.ps1","msvc-direct-build.ps1","OTHER"}
def detail(obj):
    if not isinstance(obj,dict) or set(obj)!={"adapterPhase","reason","exceptionType","errorId","scriptClass","scriptLine"}:return None
    for k,allowed in (("adapterPhase",STAGES),("reason",REASONS),("exceptionType",TYPES),("errorId",IDS),("scriptClass",SCRIPT_CLASSES)):
        if type(obj[k]) is not str or obj[k] not in allowed:return None
    if type(obj["scriptLine"]) is not int or not 0<=obj["scriptLine"]<=100000:return None
    return dict(obj)
def captured(stdout):
    # The central adapter runner already holds raw output locally. Return only
    # one strict marker made of fixed labels/line number; never return text.
    if not isinstance(stdout,str):return None
    hits=[s[len(PREFIX):] for s in stdout.splitlines() if s.startswith(PREFIX)]
    if len(hits)!=1 or len(hits[0])>1024:return None
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError("duplicate observation")
            d[k]=v
        return d
    try:return detail(json.loads(hits[0],object_pairs_hook=pairs))
    except (ValueError,TypeError):return None
