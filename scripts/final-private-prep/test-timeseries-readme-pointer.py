#!/usr/bin/env python3
"""Regression for Run 51864485791: exact upstream README Git pointer.
No network, no actual approval/frame, no Windows runtime. Real local Git
checkout/index and two original Git blob identities; fixture HEAD is mapped
explicitly to the pinned upstream HEAD solely in the test adapter.
"""
import argparse, hashlib, importlib.util, io, os, pathlib, subprocess, tempfile, zipfile

BASE=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("bridge-first-inputs",BASE/"bridge-first-inputs.py")
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
PIN="b2ea4cf7289b39df1874cc13a671eb7e0c7e4f1b"
LINK="94745576ed6f58603e6d25092e66d6faf915fa4d"
TARGET="bea920fe514c7cbaa907af39b807064b44d8224f"
def git(up,*args,data=None):
    p=subprocess.run(["git","-C",str(up),*args],input=data,capture_output=True,check=True)
    return p.stdout
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def expect_failure(fn,reason):
    try:fn()
    except ValueError as e:
        assert str(e)==reason,(str(e),reason)
    else:raise AssertionError("Unexpected acceptance: "+reason)
def fixture(up,doc,*,link=b"doc/timeseries.md",extra_link=False,real_link=False):
    up.mkdir()
    git(up,"init","--quiet");git(up,"config","user.email","fixture@example.invalid");git(up,"config","user.name","Fixture")
    git(up,"config","core.autocrlf","false");git(up,"config","core.symlinks","false")
    (up/"doc").mkdir();(up/"doc/timeseries.md").write_bytes(doc)
    (up/"README.md").write_bytes(link);git(up,"add","doc/timeseries.md")
    ptr=git(up,"hash-object","-w","--stdin",data=link).strip().decode()
    git(up,"update-index","--add","--cacheinfo","120000,"+ptr+",README.md")
    if extra_link:
        (up/"extra-link").write_bytes(link);git(up,"update-index","--add","--cacheinfo","120000,"+ptr+",extra-link")
    git(up,"commit","--quiet","-m","Synthetic checkout regression")
    head=git(up,"rev-parse","HEAD").strip().decode()
    if real_link:git(up,"config","core.symlinks","true")
    git(up,"checkout","--quiet","--force","--detach",head)
    if real_link:
        # Platform support for creating a real symlink is tested only locally.
        (up/"README.md").unlink();(up/"README.md").symlink_to(link.decode())
    def mapped(where,*args):
        if args==("rev-parse","HEAD"):return (PIN+"\n").encode()
        return git(where,*(head+a[len(PIN):] if a.startswith(PIN) else a for a in args))
    return head,mapped
def main():
    ap=argparse.ArgumentParser();ap.add_argument("--retained-outer",required=True,type=pathlib.Path);a=ap.parse_args()
    with zipfile.ZipFile(a.retained_outer) as outer:
        names=[n for n in outer.namelist() if n.endswith(".zip")]
        assert len(names)==1
        with zipfile.ZipFile(io.BytesIO(outer.read(names[0]))) as inner:doc=inner.read("UPSTREAM-README.md")
    assert len(doc)==8930 and blob(doc)==TARGET and blob(b"doc/timeseries.md")==LINK
    n=1
    with tempfile.TemporaryDirectory() as d:
        root=pathlib.Path(d)
        up=root/"valid";head,mapped=fixture(up,doc)
        assert not (up/"README.md").is_symlink() and (up/"README.md").read_bytes()==b"doc/timeseries.md"
        expect_failure(lambda:b.verify_git_tree(up,head,git),"BRIDGE_GIT_REGULAR_MEMBER_REQUIRED");n+=1
        _,roster=b.verify_git_tree(up,PIN,mapped,timeseries_readme_pointer=True)
        assert roster["README.md"]["gitMode"]=="120000" and roster["README.md"]["gitBlob"]==LINK and roster["README.md"]["checkoutRepresentation"]=="PLAIN_GIT_LINK_TARGET_TEXT" and roster["doc/timeseries.md"]["gitBlob"]==TARGET;n+=1
        expect_failure(lambda:b.verify_git_tree(up,head,git,timeseries_readme_pointer=True),"EXACT_TIMESERIES_README_POINTER_COMMIT");n+=1
        up=root/"wrong-link";_,mapped=fixture(up,doc,link=b"../unexpected.md")
        expect_failure(lambda:b.verify_git_tree(up,PIN,mapped,timeseries_readme_pointer=True),"BRIDGE_GIT_REGULAR_MEMBER_REQUIRED");n+=1
        up=root/"extra-link";_,mapped=fixture(up,doc,extra_link=True)
        expect_failure(lambda:b.verify_git_tree(up,PIN,mapped,timeseries_readme_pointer=True),"BRIDGE_GIT_REGULAR_MEMBER_REQUIRED");n+=1
        up=root/"wrong-target";_,mapped=fixture(up,doc+b"\n")
        expect_failure(lambda:b.verify_git_tree(up,PIN,mapped,timeseries_readme_pointer=True),"EXACT_TIMESERIES_REGULAR_README_TARGET");n+=1
        if os.name!="nt":
            up=root/"filesystem-link";_,mapped=fixture(up,doc,real_link=True)
            expect_failure(lambda:b.verify_git_tree(up,PIN,mapped,timeseries_readme_pointer=True),"BRIDGE_REGULAR_FILE");n+=1
    print(f"{n}/{n} README Git pointer regression checks; actual retained doc/blob bytes, synthetic commit fixture, no source GET or Windows runtime")
if __name__=="__main__":main()
