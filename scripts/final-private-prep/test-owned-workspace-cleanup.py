#!/usr/bin/env python3
"""Offline callback regression, not Windows runner evidence."""
import errno, importlib.util, pathlib, os, stat, tempfile, types
from unittest.mock import patch

p=pathlib.Path(__file__).with_name("owned-workspace-cleanup.py")
spec=importlib.util.spec_from_file_location("owned_cleanup",p)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def error(win=5):
    e=PermissionError(errno.EACCES, "fixture")
    e.winerror=win
    return e

def callback(root, path, *, win=5, readonly=True, regular=True, windows=True, op="unlink", fail_retry=False):
    obs={"readOnlyFileRetries":0}
    called=[]
    e=error(win)
    st=types.SimpleNamespace(st_file_attributes=m.READONLY if readonly else 0)
    def fake_unlink(v):
        called.append(("unlink",str(v)))
        if fail_retry:raise PermissionError(errno.EACCES, "fixture retry")
    def fake_chmod(v, mode):
        called.append(("chmod",str(v),mode))
    with patch.object(m,"WINDOWS",windows), patch.object(m,"_regular_owned_file",return_value=st if regular else None), patch.object(os,"unlink",fake_unlink), patch.object(os,"chmod",fake_chmod):
        try:m._handle_failure(os.unlink if op=="unlink" else os.rmdir,path,(None,e,None),root,obs);raised=False
        except PermissionError:raised=True
    return obs,called,raised

def main():
    with tempfile.TemporaryDirectory() as d:
        temp=pathlib.Path(d).resolve(); run="123456";root=temp/("pgextwin-single-slot-work-"+run);root.mkdir()
        f=root/"upstream"/".git"/"objects"/"file";f.parent.mkdir(parents=True);f.write_bytes(b"fixture")
        assert m._regular_owned_file(f,root) is not None
        assert m._regular_owned_file(root,root) is None
        assert m._regular_owned_file(f.parent,root) is None
        assert m._regular_owned_file(temp/"outside",root) is None
        tests=4
        obs,calls,raised=callback(root,f);assert not raised and calls==[("chmod",str(f),stat.S_IWRITE),("unlink",str(f))] and obs["readOnlyFileRetries"]==1 and obs["lastFault"]["retryOutcome"]=="UNLINK_SUCCEEDED";tests+=1
        for kwargs in ({"win":32},{"readonly":False},{"regular":False},{"op":"rmdir"},{"windows":False}):
            obs,calls,raised=callback(root,f,**kwargs);assert raised and not calls and obs["readOnlyFileRetries"]==0;tests+=1
        obs,calls,raised=callback(root,f,fail_retry=True);assert raised and obs["lastFault"]["retryOutcome"]=="UNLINK_FAILED" and len(calls)==2;tests+=1
        try:m.remove_owned_workspace(root,temp,"123457",{})
        except ValueError:pass
        else:raise AssertionError("wrong Run accepted")
        assert root.exists();tests+=1
        obs={};m.remove_owned_workspace(root,temp,run,obs);assert not root.exists() and obs["readOnlyFileRetries"]==0;tests+=1
        print(f"{tests}/{tests} local cleanup tests; Windows not executed")
if __name__=="__main__":main()
