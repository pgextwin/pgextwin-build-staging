#!/usr/bin/env python3
"""Offline contract tests, never download real originals or dispatch."""
import contextlib, copy, hashlib, io, pathlib, tarfile, tempfile, types
from unittest.mock import patch
import importlib.util
BASE=pathlib.Path(__file__).resolve().parent;ROOT=BASE.parents[1]
def mod(name):
    s=importlib.util.spec_from_file_location(name,BASE/(name+".py"));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
x=mod("notice-61-external-inputs")
t=mod("test-notice-61-eligibility")
def refuse(fn):
    try:fn()
    except (ValueError,OSError,KeyError,TypeError):return
    raise AssertionError("unexpected permission or input acceptance")
def make_tar(path,files,links=()):
    with tarfile.open(path,"w:gz") as archive:
        for name,raw in files.items():
            obj=tarfile.TarInfo("h3-4.2.0/"+name);obj.size=len(raw)
            archive.addfile(obj,io.BytesIO(raw))
        for name,target in links:
            obj=tarfile.TarInfo("h3-4.2.0/"+name);obj.type=tarfile.SYMTYPE;obj.linkname=target
            archive.addfile(obj)
def main():
    count=0
    for slot in x.SLOTS:
        route=x.n.route(slot);plan,row=t.prep.row_plan(slot)
        _,_,_,approval=t.make_base_fixtures(slot,row,route,"f"*40,1700000000)
        assert x.approved(ROOT,slot,approval);count+=1
        key="allow_pinned_meson_ninja_get" if slot in x.n.MESON_NINJA_SLOTS else "allow_pinned_h3_core_fetch_get"
        for bad in (dict(approval,**{key:False}),dict(approval,slot_key="other|15"),dict(approval,source_commit="0"*40),dict(approval,no_other_external_get_or_public_output=False)):
            refuse(lambda:x.acquire(ROOT,None,None,slot,bad));count+=1
        assert not x.approved(ROOT,"hypopg|15",approval);count+=1
    # Test actual owned staging + raw cleanup with explicit synthetic wheels.
    # Patch only fixture pins and provide local fake bytes, not a real GET.
    slot="orafce|15";route=x.n.route(slot);plan,row=t.prep.row_plan(slot)
    _,_,_,approval=t.make_base_fixtures(slot,row,route,"f"*40,1700000000)
    spec,index=x.n.manifest(ROOT);fixture=copy.deepcopy(spec)
    data=[b"fixture-meson",b"fixture-ninja"]
    for pin,raw in zip(fixture["mesonNinjaPins"],data):
        pin.update(x.n.fact(raw))
    approval["meson_ninja_pins"]=fixture["mesonNinjaPins"]
    def fake_download(pin,p):
        j=0 if pin["filename"].startswith("meson") else 1;p.write_bytes(data[j])
        return {"origin":pin["officialOrigin"],**x.n.fact(data[j])}
    with tempfile.TemporaryDirectory() as tmp, patch.object(x.n,"manifest",return_value=(fixture,index)):
        p=pathlib.Path(tmp);obs=x.acquire(ROOT,types.SimpleNamespace(download=fake_download),p,slot,approval)
        assert set(obs)=={"kind","ownedRoot","records"};count+=1
        finished=x.finish(ROOT,slot,obs)
        assert finished["originalsDeleted"] is True and "ownedRoot" not in finished and not list((p/"notice61-tool-wheels").iterdir());count+=1
    # Explicit synthetic compressed bytes and source tree. Tests never claim
    # the pre-existing official H3 SHA or actual Windows source output.
    files={"LICENSE":b"fixture license","CMakeLists.txt":b"fixture cmake","src/lib.c":b"fixture c"}
    with tempfile.TemporaryDirectory() as tmp:
        p=pathlib.Path(tmp);archive=p/"fixture.tar.gz"
        make_tar(archive,files,list(x.DOC_LINKS.items()))
        with patch.object(x,"H3_LICENSE",x.n.fact(files["LICENSE"])),patch.object(x,"H3_CMAKE",x.n.fact(files["CMakeLists.txt"])):
            obs=x.extract_core(archive,p/"core")
            assert obs["regularFiles"]==3 and len(obs["omittedFixedDocSymlinks"])==3 and not any((p/"core"/name).exists() for name in x.DOC_LINKS);count+=1
            evil=p/"bad.tar.gz";make_tar(evil,files,[("src/bad","../../bad")])
            refuse(lambda:x.extract_core(evil,p/"bad"));count+=1
            evil=p/"traversal.tar.gz";make_tar(evil,{**files,"../bad":b"bad"})
            refuse(lambda:x.extract_core(evil,p/"traversal"));count+=1
            evil=p/"duplicate.tar.gz";make_tar(evil,{**files,"license":b"bad"})
            refuse(lambda:x.extract_core(evil,p/"duplicate"));count+=1
            raw=archive.read_bytes()
            class Fake(io.BytesIO):
                status=200
                headers={"Content-Length":str(len(raw))}
            def open_fixture(req,timeout):
                assert req.full_url==x.H3_DOWNLOAD
                return Fake(raw)
            pin=dict(spec["h3CorePin"],sha256=hashlib.sha256(raw).hexdigest())
            with patch.object(x,"H3_SHA",pin["sha256"]),patch.object(x.urllib.request,"build_opener",return_value=types.SimpleNamespace(open=open_fixture)):
                obs=x.h3_download(pin,p/"fixed.tar.gz");assert obs["bytes"]==len(raw) and obs["sha256"]==pin["sha256"];count+=1
                refuse(lambda:x.h3_download(dict(pin,downloadUrl="https://example.invalid/another"),p/"wrong.tar.gz"));count+=1
            with patch.object(x.urllib.request,"build_opener",return_value=types.SimpleNamespace(open=open_fixture)):
                refuse(lambda:x.h3_download(spec["h3CorePin"],p/"wrong-sha.tar.gz"));count+=1
    print(f"{count}/{count} exact slot grants, owned input staging/deletion, and synthetic H3 archive checks; no real GET, compiler, Windows or dispatch")
if __name__=="__main__":main()
