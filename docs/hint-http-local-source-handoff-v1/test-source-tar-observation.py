#!/usr/bin/env python3
"""Read-only in-memory regression for #594 source-tar member observations.

No original is fetched, extracted, executed, written or substituted at a
production pin. Synthetic test identities are isolated mocks, solely to
exercise the verifier's already-required archive/member observation contract.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import stat
import tarfile
import types
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"scripts/verify-final-local-tar-original.py"
ACTIVE=(("pg-core","15.20"),("pg-core","16.16"),("curl",""))
IDENTITIES=(("pg-core","14.24"),("pg-core","15.19"),("pg-core","15.20"),
            ("pg-core","16.15"),("pg-core","16.16"),("curl",""))
INVALID=(("pg-core","17.12"),("pg-core","16.17"),("pg-core","19.0"),
         ("pg-core",""),("curl","16.16"),("other",""))


def need(ok,reason):
    if not ok:raise AssertionError(reason)


def sha(b):return hashlib.sha256(b).hexdigest()


def module(name,data):
    m=types.ModuleType(name)
    exec(compile(data,name,"exec"),m.__dict__)
    return m


def make_archive(root,mode,members,extras=()):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode=mode.replace("r:","w:")) as t:
        for rel,blob in members.items():
            member=tarfile.TarInfo(root+"/"+rel);member.size=len(blob)
            t.addfile(member,io.BytesIO(blob))
        for info,blob in extras:
            t.addfile(info,io.BytesIO(blob) if blob is not None else None)
    return out.getvalue()


class MemoryFile(io.BytesIO):
    """Supply separate benign local snapshots over successive explicit reads.

    The real tarfile reader consumes the same file object given to the old
    implementation. No tarfile or hashing implementation is mocked.
    """
    def __init__(self,observations):
        super().__init__(observations[0])
        self.observations=observations
        self.index=0

    def seek(self,offset,whence=0):
        if offset==0 and whence==0 and self.index<len(self.observations)-1:
            self.index+=1
            super().seek(0);super().truncate(0)
            super().write(self.observations[self.index])
        return super().seek(offset,whence)


class FixturePath:
    parents=()
    def __init__(self,name,snapshots):
        self.name=name
        self.snapshots=snapshots
    def is_absolute(self):
        return True
    def lstat(self):
        return types.SimpleNamespace(st_mode=stat.S_IFREG|0o444,
                                     st_size=len(self.snapshots[0]))
    def open(self,mode):
        need(mode=="rb","non-read-only fixture access")
        return MemoryFile(self.snapshots)


def fixture(m,kind,version):
    name,root,_,mode,required=m.identity(kind,version)
    members={rel:(b"synthetic-fixture-A"*10+bytes([i]))
             for i,rel in enumerate(required)}
    expected={k:sha(members[k]) if v is not None else None for k,v in required.items()}
    original=make_archive(root,mode,members)
    return name,root,mode,expected,members,original


def receipt(m,kind,version,f,observations,locked=None):
    name,root,mode,required,_,original=f
    locked=original if locked is None else locked
    def identity_for_fixture(k,v):
        need((k,v)==(kind,version),"wrong fixture identity")
        return (name,root,sha(locked),mode,required)
    with patch.object(m,"identity",side_effect=identity_for_fixture):
        r=m.check_original(FixturePath(name,observations),kind,version)
    return r


def good_receipt(m,kind,version,f,raw_archive=None):
    r=f[-1] if raw_archive is None else raw_archive
    result=receipt(m,kind,version,f,[r,r,r],locked=r)
    need(result["status"]=="LOCAL_SOURCE_STATIC_IDENTITY_ONLY"
         and result["archive"]=={"bytes":len(r),"sha256":sha(r)}
         and result["executed"] is False and result["formalBindingCount"]==0,
         "bad normal receipt")
    return result


def expect_rejection(m,kind,version,f,obs,code,locked=None):
    try:
        receipt(m,kind,version,f,obs,locked=locked)
    except ValueError as e:
        need(str(e)==code,"unexpected reason: "+str(e))
        return
    raise AssertionError("incorrect static receipt accepted: "+code)


def alternate_member(f,key):
    _,root,mode,_,members,original=f
    # Prefer identical compressed length to isolate a digest mismatch, not
    # just a length mismatch. Tests can still exercise a different length.
    choices=[]
    for n in range(ord("B"),ord("Z")+1):
        replacement=b"synthetic-fixture-"+bytes([n])*1
        changed=dict(members)
        changed[key]=replacement*10+members[key][-1:]
        if changed[key]==members[key]:continue
        raw=make_archive(root,mode,changed)
        candidate=(raw,changed[key])
        if len(raw)==len(original):return candidate
        choices.append(candidate)
    need(bool(choices),"no alternate fixture archive")
    return choices[0]


def run_tests(m,prior=None):
    identity_ok=identity_reject=0
    for kind,version in IDENTITIES:
        actual=m.identity(kind,version)
        need(len(actual)==5 and len(actual[2])==64 and len(actual[4])>0,
             "bad fixed public source identity")
        if prior:need(prior.identity(kind,version)==actual,"fixed source pin changed")
        identity_ok+=1
    for kind,version in INVALID:
        for mod in (m,prior) if prior else (m,):
            try:mod.identity(kind,version)
            except ValueError:pass
            else:raise AssertionError("unreviewed source identity accepted")
        identity_reject+=1

    false_cases=0;equal_size=0;normal=0;old_neg=0;extra_roster=0
    for kind,version in ACTIVE:
        f=fixture(m,kind,version)
        name,root,mode,required,members,original=f
        result=good_receipt(m,kind,version,f)
        need(result["requiredMembers"]=={k:{"bytes":len(v),"sha256":sha(v)} for k,v in members.items()},
             "wrong observed required member mapping")
        if prior:need(good_receipt(prior,kind,version,f)==result,"normal changed")
        normal+=1
        # Each member not individually pinned in the archive lock is
        # nevertheless fixed by the whole archive pin. The old checker
        # reported the changed member as an observation of the original.
        for key,pin in required.items():
            if pin is not None:continue
            alternative,contents=alternate_member(f,key)
            obs=[original,alternative,original]
            if prior:
                wrong=receipt(prior,kind,version,f,obs)
                need(wrong["archive"]==result["archive"]
                     and wrong["requiredMembers"][key]=={"bytes":len(contents),"sha256":sha(contents)}
                     and wrong["requiredMembers"][key]!=result["requiredMembers"][key],
                     "prior incorrect observation not reproduced")
            expect_rejection(m,kind,version,f,obs,"ORIGINAL_CHANGED_DURING_CHECK")
            false_cases+=1;equal_size+=int(len(original)==len(alternative))
        alternate=make_archive(root,mode,{**members,"fixture-extra.txt":b"unrelated benign fixture member"})
        if prior:
            wrong=receipt(prior,kind,version,f,[original,alternate,original])
            need(wrong["archive"]==result["archive"]
                 and wrong["memberCount"]==result["memberCount"]+1,
                 "prior wrong roster count not reproduced")
        expect_rejection(m,kind,version,f,[original,alternate,original],"ORIGINAL_CHANGED_DURING_CHECK")
        false_cases+=1;extra_roster+=1

        # Existing refusals retained: wrong original, permanent source drift,
        # required member missing, duplicate name, unsafe path and special entry.
        first=next(iter(members))
        b,_=alternate_member(f, next(k for k,v in required.items() if v is None))
        incomplete=make_archive(root,mode,{k:v for k,v in members.items() if k!=first})
        dupe=tarfile.TarInfo(root+"/"+first);dupe.size=len(members[first])
        dup_raw=make_archive(root,mode,members,[(dupe,members[first])])
        unsafe=tarfile.TarInfo(root+"/../fictional");unsafe.size=1
        unsafe_raw=make_archive(root,mode,members,[(unsafe,b"x")])
        special=tarfile.TarInfo(root+"/fixture-link");special.type=tarfile.SYMTYPE;special.linkname="fixture"
        special_raw=make_archive(root,mode,members,[(special,None)])
        checks=[
            ([b,b,b],"ORIGINAL_SHA256_OR_SIZE",original),
            ([original,original,b],"ORIGINAL_CHANGED_DURING_CHECK",original),
            ([incomplete]*3,"REQUIRED_MEMBER_MISSING",incomplete),
            ([dup_raw]*3,"ARCHIVE_DUPLICATE_WINDOWS_PATH",dup_raw),
            ([unsafe_raw]*3,"ARCHIVE_UNSAFE_PATH",unsafe_raw),
            ([special_raw]*3,"ARCHIVE_SPECIAL_MEMBER",special_raw),
        ]
        if kind=="curl":
            changed=make_archive(root,mode,{**members,"COPYING":b"different synthetic notice"})
            checks.append(([changed]*3,"REQUIRED_MEMBER_SHA256",changed))
        for obs,code,pin in checks:
            for mod in (m,prior) if prior else (m,):
                expect_rejection(mod,kind,version,f,obs,code,locked=pin)
            old_neg+=1
    return {"fixedPublicIdentityCases":identity_ok,"invalidIdentityCases":identity_reject,
            "oldFalseMemberOrRosterObservations":false_cases if prior else None,
            "oldFalseSameLengthObservations":equal_size if prior else None,
            "newObservationDenials":false_cases,"rosterCountMismatchCases":extra_roster,
            "normalSourceFixtureCases":normal,"existingRejectionCases":old_neg,
            "fixedChecksPassed":identity_ok+identity_reject+false_cases+normal+old_neg,
            "priorReproductionAndRegressions":identity_ok+identity_reject+false_cases+normal+old_neg if prior else None,
            "actualHostOriginalAdmissions":0,"actualWindowsRuntime":False,"formalBindingCount":0}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script",type=Path,default=SCRIPT)
    p.add_argument("--prior-script",type=Path)
    a=p.parse_args()
    m=module("current",a.script.read_bytes())
    prior=module("prior",a.prior_script.read_bytes()) if a.prior_script else None
    print(json.dumps(run_tests(m,prior),sort_keys=True))


if __name__=="__main__":main()
