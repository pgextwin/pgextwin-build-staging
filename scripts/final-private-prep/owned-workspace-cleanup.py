#!/usr/bin/env python3
"""Remove only the just-completed diagnostic Run's owned scratch.
Windows read-only regular files get one conditional attribute-only unlink retry.
Unknown cleanup failures remain failures; no ACL or process-state changes.
"""
import os, pathlib, re, shutil, stat

WINDOWS = os.name == "nt"
READONLY = getattr(stat, "FILE_ATTRIBUTE_READONLY", 1)
REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)

def _number(v):
    return v if type(v) is int else None

def _category(path, root):
    try:
        parts = pathlib.Path(path).relative_to(root).parts
    except (TypeError, ValueError):
        return "OUTSIDE_OWNED_ROOT"
    if not parts:
        return "OWNED_ROOT"
    if parts[:3] == ("upstream", ".git", "objects"):
        return "UPSTREAM_GIT_OBJECT"
    return {"upstream":"UPSTREAM", "pgsql":"SDK_STAGE",
            "private-event-inputs":"PRIVATE_INPUT_RECEIPT",
            "diagnostic-output":"DIAGNOSTIC_OUTPUT"}.get(parts[0], "OTHER_OWNED")

def _regular_owned_file(path, root):
    p = pathlib.Path(path)
    if not p.is_absolute() or p == root:
        return None
    try:
        relative = p.relative_to(root)
        if ".." in relative.parts:
            return None
        for x in (p, *p.parents):
            if not x.is_relative_to(root):
                break
            s = x.lstat()
            if stat.S_ISLNK(s.st_mode) or getattr(s, "st_file_attributes", 0) & REPARSE:
                return None
        s = p.lstat()
        return s if stat.S_ISREG(s.st_mode) and getattr(s,"st_nlink",0)==1 else None
    except (ValueError, OSError):
        return None

def _handle_failure(func, path, exc_info, root, obs):
    error = exc_info[1]
    unlink = func in (os.unlink, os.remove)
    s = _regular_owned_file(path, root)
    readonly = bool(s is not None and getattr(s, "st_file_attributes", 0) & READONLY)
    fault = {"operation": "UNLINK" if unlink else "OTHER",
             "pathCategory": _category(path, root),
             "errorType": type(error).__name__[:80],
             "errno": _number(getattr(error, "errno", None)),
             "winerror": _number(getattr(error, "winerror", None)),
             "regularOwnedFile": s is not None,
             "readOnlyAttribute": readonly,
             "retryOutcome":"NOT_RETRIED"}
    obs["lastFault"] = fault
    if not (WINDOWS and unlink and isinstance(error, PermissionError)
            and fault["winerror"] == 5 and readonly):
        raise error
    # Windows chmod only clears the file read-only attribute; no ACL widening.
    # Retry exactly the failed regular-file unlink, never an arbitrary tree,
    # directory, link/reparse point or sharing/permission violation.
    obs["readOnlyFileRetries"] += 1
    try:
        os.chmod(path, stat.S_IWRITE)
    except OSError:
        fault["retryOutcome"] = "ATTRIBUTE_CLEAR_FAILED"
        raise
    try:
        func(path)
    except OSError:
        fault["retryOutcome"] = "UNLINK_FAILED"
        raise
    fault["retryOutcome"] = "UNLINK_SUCCEEDED"

def remove_owned_workspace(work, temp, run, obs):
    root, temp = pathlib.Path(work), pathlib.Path(temp)
    if (not isinstance(run,str) or re.fullmatch(r"[1-9][0-9]{5,19}",run) is None
        or not root.is_absolute() or not temp.is_absolute()
        or root != temp / ("pgextwin-single-slot-work-" + run)):
        raise ValueError("EXACT_OWNED_OUTER_WORKSPACE_REQUIRED")
    s=root.lstat()
    if (not stat.S_ISDIR(s.st_mode) or stat.S_ISLNK(s.st_mode)
        or getattr(s,"st_file_attributes",0) & REPARSE):
        raise ValueError("EXACT_OWNED_OUTER_WORKSPACE_REQUIRED")
    obs.update({"attempted":True,"readOnlyFileRetries":0,"lastFault":None})
    shutil.rmtree(root, onerror=lambda f,p,e: _handle_failure(f,p,e,root,obs))
    if root.exists():
        raise ValueError("OUTER_WORKSPACE_CLEANUP_FAILED")
