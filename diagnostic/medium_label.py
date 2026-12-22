"""Read-only acceptance for the explicit NO_WRITE_UP/Medium label on the dedicated probe EXE."""
import ctypes as c
import os,re,struct,sys
from pathlib import Path

def parse_acl(data):
    if not isinstance(data,bytes) or len(data)<8: raise ValueError("short ACL")
    rev,_,total,count,_=struct.unpack_from("<BBHHH",data)
    if rev not in (2,4) or total!=len(data) or total>4096 or not 1<=count<=32:
        raise ValueError("invalid ACL")
    offset=8; found=0
    for _ in range(count):
        if offset+4>total: raise ValueError("truncated ACE header")
        typ,flags,n=struct.unpack_from("<BBH",data,offset)
        if n<4 or n%4 or offset+n>total: raise ValueError("bad ACE extent")
        if typ==0x11: # SYSTEM_MANDATORY_LABEL_ACE_TYPE
            if n!=20 or flags: raise ValueError("not explicit simple label")
            mask,=struct.unpack_from("<I",data,offset+4)
            sid=data[offset+8:offset+20]
            if mask!=1 or sid!=bytes.fromhex("010100000000001000200000"):
                raise ValueError("label not NO_WRITE_UP and S-1-16-8192")
            found+=1
        offset+=n
    if found!=1: raise ValueError("one explicit medium label required")
    return {"rid":8192,"mask":1,"explicit":True}

def named_label(path):
    if os.name!="nt": raise ValueError("Windows-only API")
    path=Path(path)
    if not path.is_absolute() or not path.is_file() or path.name!="kcache-winio-self.exe" or not re.fullmatch(r"kcache-win32-io-[1-9][0-9]{5,14}",path.parent.name):
        raise ValueError("path not dedicated staged EXE")
    root=Path(os.environ["ProgramData"]).resolve(strict=True)
    if path.parent.parent.resolve(strict=True)!=root or path.resolve(strict=True)!=path:
        raise ValueError("unexpected alias or staging root")
    system32=Path(os.environ["SystemRoot"])/"System32"
    adv=c.WinDLL(str(system32/"advapi32.dll"),use_last_error=True)
    k32=c.WinDLL(str(system32/"kernel32.dll"),use_last_error=True)
    ptr=c.c_void_p; dword=c.c_uint32
    query=adv.GetNamedSecurityInfoW
    query.argtypes=(c.c_wchar_p,c.c_int,dword,c.POINTER(ptr),c.POINTER(ptr),c.POINTER(ptr),c.POINTER(ptr),c.POINTER(ptr))
    query.restype=dword
    adv.IsValidAcl.argtypes=(ptr,);adv.IsValidAcl.restype=c.c_int
    k32.LocalFree.argtypes=(ptr,);k32.LocalFree.restype=ptr
    acl,sd=ptr(),ptr()
    status=query(str(path),1,0x10,None,None,None,c.byref(acl),c.byref(sd))
    try:
        if status or not acl.value or not sd.value or not adv.IsValidAcl(acl):
            raise ValueError("READ_CONTROL label query denied or invalid")
        header=c.string_at(acl,8)
        size,=struct.unpack_from("<H",header,2)
        if not 8<=size<=4096: raise ValueError("ACL size")
        return parse_acl(c.string_at(acl,size))
    finally:
        if sd.value:k32.LocalFree(sd)

if __name__=="__main__":
    try:
        if len(sys.argv)!=2 or named_label(sys.argv[1])!={"rid":8192,"mask":1,"explicit":True}:
            raise ValueError("unexpected result")
        print("KCACHE_MEDIUM_LABEL_READBACK_OK")
    except Exception:
        sys.exit("KCACHE_MEDIUM_LABEL_READBACK_DENIED")
