#!/usr/bin/env python3
"""Read-only offline regressions for #587 WinFlex local-path admission.

All paths, metadata and archive bytes are virtual. The MZ/PE bytes are an
inert format fixture, not a functioning program or actual WinFlex original.
No Windows process, filesystem lookup, network share, executable or host
input is accessed. The production archive/member pins are unchanged.
"""
import argparse
import ctypes
import hashlib
import io
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import stat
import struct
import types
from unittest.mock import patch
import warnings
import zipfile

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"scripts/verify-winflex-local-original.py"


def require(ok, reason):
    if not ok:raise AssertionError(reason)


def sha(b):return hashlib.sha256(b).hexdigest()


def module(name,b):
    m=types.ModuleType(name)
    exec(compile(b,name,"exec"),m.__dict__)
    return m


def inert_pe():
    # Format markers/fields only: all remaining bytes are zero; not a valid
    # runnable image. Enough to exercise the existing static format checks.
    b=bytearray(256)
    b[:2]=b"MZ";struct.pack_into("<I",b,60,64)
    b[64:68]=b"PE\0\0"
    struct.pack_into("<H",b,68,0x14c)
    struct.pack_into("<HH",b,86,2,0x10b)
    return bytes(b)


def archive(entries):
    raw=io.BytesIO()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",UserWarning)
        with zipfile.ZipFile(raw,"w",compression=zipfile.ZIP_STORED) as z:
            for name,data in entries:z.writestr(name,data)
    return raw.getvalue()


class VirtualFS:
    def __init__(self,location,data,windows=True,drive=3,flagged_parent=None,
                 flag_kind=None,leaf_kind=None,missing=False):
        self.kind=PureWindowsPath if windows else PurePosixPath
        self.file=self.kind(location)
        self.data=data
        self.windows=windows
        self.drive=drive
        self.flagged_parent=flagged_parent
        self.flag_kind=flag_kind
        self.leaf_kind=leaf_kind
        self.missing=missing
        self.data_reads=0
        self.drive_queries=[]
        self.path_queries=[]

    def path(self,value):
        fs=self
        class VPath:
            def __init__(self,value):self.p=fs.kind(value)
            def __str__(self):return str(self.p)
            @property
            def name(self):return self.p.name
            @property
            def anchor(self):return self.p.anchor
            @property
            def parents(self):return [VPath(p) for p in self.p.parents]
            def is_absolute(self):return self.p.is_absolute()
            def is_symlink(self):
                return self._type()[0]==stat.S_IFLNK
            def _type(self):
                if self.p==fs.file:
                    kind=fs.leaf_kind
                    mode=stat.S_IFREG
                else:
                    kind=fs.flag_kind if fs.flagged_parent is not None and self.p==fs.file.parents[fs.flagged_parent] else None
                    mode=stat.S_IFDIR
                if kind=="link":mode=stat.S_IFLNK
                if kind=="directory":mode=stat.S_IFDIR
                return mode,0x400 if kind=="reparse" else 0
            def lstat(self):
                fs.path_queries.append(str(self.p))
                if fs.missing and self.p==fs.file:raise FileNotFoundError("fixture only")
                mode,flags=self._type()
                return types.SimpleNamespace(st_mode=mode|0o444,st_file_attributes=flags,
                                             st_size=len(fs.data) if self.p==fs.file else 0)
            def read_bytes(self):
                require(self.p==fs.file,"outside virtual file")
                fs.data_reads+=1
                return fs.data
        return VPath(value)

    def get_drive_type(self,root):
        require(root==self.file.anchor,"drive query must refer to root only")
        self.drive_queries.append(root)
        return self.drive


def check(m,fs,exe,pin_archive=None):
    pinned=fs.data if pin_archive is None else pin_archive
    # Synthetic fixture pins are confined to this test invocation.
    updates={"ARCHIVE_BYTES":len(pinned),"ARCHIVE_SHA":sha(pinned),
             "EXE_BYTES":len(exe),"EXE_SHA":sha(exe),"WINDOWS":fs.windows,
             "windows_drive_type":fs.get_drive_type}
    with patch.dict(m.__dict__,updates):
        return m.file_check(fs.path(fs.file))


def normal(m,fs,exe):
    r=check(m,fs,exe)
    require(r["status"]=="LOCAL_ORIGINAL_STATIC_IDENTITY_ONLY"
            and r["archive"]=={"bytes":len(fs.data),"sha256":sha(fs.data)}
            and r["member"]["bytes"]==len(exe)
            and r["member"]["sha256"]==sha(exe)
            and r["crcVerified"] is True and r["executed"] is False
            and r["formalBindingCount"]==0 and fs.data_reads==1,
            "normal virtual receipt")


def denied(m,fs,exe,reason,pin_archive=None,before_content=False):
    try:
        check(m,fs,exe,pin_archive=pin_archive)
    except ValueError as e:
        require(str(e)==reason,"unexpected reason: "+str(e))
    else:
        raise AssertionError("false local source admission: "+reason)
    if before_content:
        require(fs.data_reads==0,"unreviewed local path content reached")


def run_tests(m,prior=None):
    exe=inert_pe()
    z=archive([(m.EXE_NAME,exe),("fixture-notice.txt",b"inert test notice")])
    name=m.NAME
    posix="/fixture/input/subdir/"+name
    drive="C:\\fixture\\input\\subdir\\"+name
    normal_cases=[
        (drive,True,3),(drive,True,2),(drive,True,5),(drive,True,6),(posix,False,3)
    ]
    for addr,win,dtype in normal_cases:
        normal(m,VirtualFS(addr,z,win,dtype),exe)
        if prior:normal(prior,VirtualFS(addr,z,win,dtype),exe)
    false_cases=[
        ({"location":"\\\\fixture\\share\\input\\"+name},"ORIGINAL_LOCAL_DRIVE_PATH"),
        ({"location":"\\\\?\\C:\\fixture\\input\\"+name},"ORIGINAL_LOCAL_DRIVE_PATH"),
        ({"location":"Z:\\fixture\\input\\"+name,"drive":4},"ORIGINAL_NOT_LOCAL_DRIVE"),
        ({"location":drive,"drive":0},"ORIGINAL_NOT_LOCAL_DRIVE"),
        ({"location":drive,"flagged_parent":0,"flag_kind":"reparse"},
            "ORIGINAL_PARENT_NOT_REGULAR_OR_REPARSE"),
        ({"location":drive,"flagged_parent":1,"flag_kind":"reparse"},
            "ORIGINAL_PARENT_NOT_REGULAR_OR_REPARSE"),
        ({"location":posix,"windows":False,"flagged_parent":0,"flag_kind":"link"},
            "ORIGINAL_PARENT_NOT_REGULAR_OR_REPARSE"),
        ({"location":posix,"windows":False,"flagged_parent":1,"flag_kind":"link"},
            "ORIGINAL_PARENT_NOT_REGULAR_OR_REPARSE"),
    ]
    for kwargs,reason in false_cases:
        denied(m,VirtualFS(data=z,**kwargs),exe,reason,before_content=True)
        if prior:
            normal(prior,VirtualFS(data=z,**kwargs),exe)

    # Existing filename, archive, CRC, root EXE and PE guards stay intact.
    duplicate=archive([(name,b"fixture"),(m.EXE_NAME,exe),(m.EXE_NAME,exe)])
    unsafe=archive([(m.EXE_NAME,exe),("../fixture",b"bad")])
    wrong_members=archive([("fixture/win_flex.exe",exe)])
    wrong_machine=bytearray(exe);struct.pack_into("<H",wrong_machine,68,0x8664)
    wrong_machine=bytes(wrong_machine)
    wrong_pe=archive([(m.EXE_NAME,wrong_machine)])
    corrupted=bytearray(z)
    marker=z.index(exe)
    corrupted[marker+100]^=1
    corrupted=bytes(corrupted)
    different=bytes([z[0]^1])+z[1:]
    checks=[
        ({"location":"relative/"+name,"windows":False,"data":z},exe,"ORIGINAL_FULL_PATH_AND_NAME",None),
        ({"location":drive+"-wrong","data":z},exe,"ORIGINAL_FULL_PATH_AND_NAME",None),
        ({"location":drive,"data":z,"missing":True},exe,"ORIGINAL_NOT_PROVIDED",None),
        ({"location":drive,"data":z,"leaf_kind":"reparse"},exe,"ORIGINAL_NOT_REGULAR_OR_REPARSE",None),
        ({"location":drive,"data":z,"leaf_kind":"link"},exe,"ORIGINAL_NOT_REGULAR_OR_REPARSE",None),
        ({"location":drive,"data":z,"leaf_kind":"directory"},exe,"ORIGINAL_NOT_REGULAR_OR_REPARSE",None),
        ({"location":drive,"data":z+b"x"},exe,"ORIGINAL_SIZE",z),
        ({"location":drive,"data":different},exe,"ORIGINAL_SHA256",z),
        ({"location":drive,"data":duplicate},exe,"ARCHIVE_UNSAFE_OR_DUPLICATE_PATH",None),
        ({"location":drive,"data":unsafe},exe,"ARCHIVE_UNSAFE_OR_DUPLICATE_PATH",None),
        ({"location":drive,"data":wrong_members},exe,"ARCHIVE_FLEX_EXE_ROSTER",None),
        ({"location":drive,"data":wrong_pe},wrong_machine,"FLEX_PE_I386_EXECUTABLE",None),
        ({"location":drive,"data":corrupted},exe,"ARCHIVE_CRC",None),
    ]
    for kwargs,e,reason,pin in checks:
        denied(m,VirtualFS(**kwargs),e,reason,pin_archive=pin)
        if prior:denied(prior,VirtualFS(**kwargs),e,reason,pin_archive=pin)

    # The WinAPI adapter is exercised with a stub, not an actual call.
    calls=[]
    def drive_fn(root):calls.append(root);return 3
    class Kernel:
        GetDriveTypeW=staticmethod(drive_fn)
    with patch.object(ctypes,"WinDLL",return_value=Kernel(),create=True) as library:
        require(m.windows_drive_type("C:\\")==3 and calls==["C:\\"],
                "drive adapter not bound to drive root")
        require(library.call_args.args==("kernel32",),"wrong local metadata API")

    constants=("NAME","ARCHIVE_BYTES","ARCHIVE_SHA","EXE_NAME","EXE_BYTES","EXE_SHA",
               "MAX_EXPANDED","MAX_MEMBERS")
    if prior:require(all(getattr(m,k)==getattr(prior,k) for k in constants),"production pin changed")
    require(m.ARCHIVE_BYTES==1042625 and m.EXE_BYTES==569344 and
            m.ARCHIVE_SHA=="39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505" and
            m.EXE_SHA=="d370f1880fd7606325aefdf1bc10a0023187d63eb70455630550b609ff06cc46",
            "production fixed origin changed")
    return {"newPathDenialsBeforeArchiveRead":len(false_cases),
            "oldPathFalseAdmissionsReproduced":len(false_cases) if prior else None,
            "normalVirtualLocalPathCases":len(normal_cases),
            "existingRejectionCases":len(checks),
            "windowsDriveApiSelectorStubChecks":1,"productionPinSetUnchanged":1,
            "fixedChecksPassed":len(false_cases)+len(normal_cases)+len(checks)+2,
            "priorReproductionsAndRegressions":len(false_cases)+len(normal_cases)+len(checks) if prior else None,
            "actualWindowsCalls":0,"actualOriginalsFetched":0,"actualHostAdmissions":0,
            "formalBindingCount":0}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script",type=Path,default=SCRIPT)
    p.add_argument("--prior-script",type=Path)
    a=p.parse_args()
    m=module("current",a.script.read_bytes())
    prior=module("prior",a.prior_script.read_bytes()) if a.prior_script else None
    print(json.dumps(run_tests(m,prior),sort_keys=True))


if __name__=="__main__":
    main()
