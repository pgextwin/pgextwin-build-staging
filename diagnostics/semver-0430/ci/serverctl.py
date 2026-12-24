"""LocalService-owned PG16 server lifecycle. No shell, elevation or shared server."""
import ctypes
from ctypes import wintypes as wt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

def need(cond, reason):
    if not cond:
        raise RuntimeError(reason)

def same_path(a,b):
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))

def put(work,name,data):
    p=work/name
    t=p.with_suffix(".tmp")
    t.write_text(json.dumps(data,ensure_ascii=True),encoding="utf-8")
    os.replace(t,p)

def kernel():
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    k.OpenProcess.argtypes=[wt.DWORD,wt.BOOL,wt.DWORD]
    k.OpenProcess.restype=wt.HANDLE
    k.CloseHandle.argtypes=[wt.HANDLE];k.CloseHandle.restype=wt.BOOL
    k.QueryFullProcessImageNameW.argtypes=[wt.HANDLE,wt.DWORD,wt.LPWSTR,ctypes.POINTER(wt.DWORD)]
    k.QueryFullProcessImageNameW.restype=wt.BOOL
    k.GetProcessTimes.argtypes=[wt.HANDLE]+[ctypes.POINTER(wt.FILETIME)]*4
    k.GetProcessTimes.restype=wt.BOOL
    k.WaitForSingleObject.argtypes=[wt.HANDLE,wt.DWORD];k.WaitForSingleObject.restype=wt.DWORD
    return k

def open_handle(k,pid):
    h=k.OpenProcess(0x1000 | 0x00100000,False,pid)   # query limited + wait only
    if not h:
        raise ctypes.WinError(ctypes.get_last_error())
    return h

def identity(k,h):
    buf=ctypes.create_unicode_buffer(32768)
    n=wt.DWORD(len(buf))
    if not k.QueryFullProcessImageNameW(h,0,buf,ctypes.byref(n)):
        raise ctypes.WinError(ctypes.get_last_error())
    c,e,a,b=(wt.FILETIME() for _ in range(4))
    if not k.GetProcessTimes(h,*map(ctypes.byref,(c,e,a,b))):
        raise ctypes.WinError(ctypes.get_last_error())
    return {"image":buf.value,"creationFileTime":(int(c.dwHighDateTime)<<32)|int(c.dwLowDateTime)}

def check_pid_file(data,owner):
    lines=(data/"postmaster.pid").read_text(encoding="utf-8").splitlines()
    need(len(lines)>3 and int(lines[0])==owner["pid"] and
         same_path(lines[1],str(data)) and int(lines[3])==owner["port"],"OWNED_PIDFILE_MISMATCH")

def start(base,port):
    w=base/"work";data=w/"db";bin=base/"pgsql"/"bin"
    exe=bin/"postgres.exe"
    need(1<=port<=65535 and data.is_dir() and not (data/"postmaster.pid").exists()
         and not (w/"server-owner.json").exists(),"START_SCRATCH_NOT_FRESH")
    # The server must not inherit PowerShell's redirected pipe. It is long-lived.
    born=time.monotonic()
    with (w/"server.log").open("xb",buffering=0) as log:
        p=subprocess.Popen([str(exe),"-D",str(data),"-p",str(port),"-c","listen_addresses=127.0.0.1"],
            stdin=subprocess.DEVNULL,stdout=log,stderr=log,cwd=w,close_fds=True,shell=False)
    put(w,"server-launched.json",{"pid":p.pid,"port":port})
    k=kernel();h=open_handle(k,p.pid)
    try:
        info=identity(k,h)
        need(same_path(info["image"],str(exe)) and p.poll() is None,"POSTMASTER_IDENTITY")
        owner={"pid":p.pid,"port":port,"dataDirectory":str(data),**info}
        put(w,"server-owner.json",owner)
        deadline=time.monotonic()+30
        while time.monotonic()<deadline:
            need(p.poll() is None,"POSTMASTER_EXIT")
            q=subprocess.run([str(bin/"pg_isready.exe"),"-q","-h","127.0.0.1","-p",str(port),"-t","1"],
                 stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                 cwd=w,shell=False,timeout=4)
            if q.returncode==0:
                check_pid_file(data,owner)
                need(p.poll() is None and identity(k,h)==info,"POSTMASTER_NOT_OWNED")
                put(w,"server-ready.json",{**owner,"startMethod":"direct-postgres-file-handles","ready":True,
                                          "elapsedMs":int(1000*(time.monotonic()-born))})
                return
            time.sleep(.4)
        raise RuntimeError("POSTMASTER_NOT_READY")
    finally:
        k.CloseHandle(h)

def stop(base):
    w=base/"work";data=w/"db";bin=base/"pgsql"/"bin";exe=bin/"postgres.exe"
    owner=json.loads((w/"server-owner.json").read_text(encoding="utf-8"))
    need(type(owner.get("pid")) is int and owner["pid"]>0 and type(owner.get("port")) is int
         and same_path(owner["dataDirectory"],str(data)) and same_path(owner["image"],str(exe)),"OWNER_RECEIPT_MISMATCH")
    k=kernel();h=open_handle(k,owner["pid"])
    try:
        live=identity(k,h)
        need(same_path(live["image"],str(exe)) and live["creationFileTime"]==owner["creationFileTime"]
             and k.WaitForSingleObject(h,0)==258,"POSTMASTER_IDENTITY_CHANGED")
        check_pid_file(data,owner)
        with (w/"stop.log").open("xb",buffering=0) as log:
            q=subprocess.run([str(bin/"pg_ctl.exe"),"-D",str(data),"-m","fast","-w","-t","60","stop"],
                stdin=subprocess.DEVNULL,stdout=log,stderr=log,cwd=w,close_fds=True,shell=False,timeout=65)
        need(q.returncode==0 and k.WaitForSingleObject(h,5000)==0 and
             not (data/"postmaster.pid").exists(),"OWNED_NORMAL_STOP_FAILED")
        put(w,"server-stopped.json",{"pid":owner["pid"],"creationFileTime":owner["creationFileTime"],
                                    "normalShutdown":True,"pidGone":True,"pidFileAbsent":True,"pgCtlExit":0})
    finally:
        k.CloseHandle(h)

def main():
    need(os.name=="nt" and len(sys.argv) in (3,4),"WINDOWS_OWNED_HELPER_ONLY")
    base=Path(sys.argv[2]).resolve(strict=True)
    need(same_path(str(base.parent),str(Path(os.environ["ProgramData"]).resolve(strict=True))) and
         re.fullmatch(r"pgextwin-semver-[0-9]{6,16}",base.name),"WRONG_OWNED_BASE")
    if sys.argv[1]=="start" and len(sys.argv)==4:
        start(base,int(sys.argv[3]))
    elif sys.argv[1]=="stop" and len(sys.argv)==3:
        stop(base)
    else:raise RuntimeError("UNKNOWN_COMMAND")
if __name__=="__main__":
    main()
