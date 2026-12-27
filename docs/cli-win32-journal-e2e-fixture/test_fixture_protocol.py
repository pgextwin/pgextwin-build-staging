#!/usr/bin/env python3
"""Portable scratch filesystem journal exercise; not Win32, C# or real PG verification."""
import hashlib, json, os, pathlib, stat, subprocess, sys, tempfile, unittest
ROOT_PREFIX="pgextwin-portable-e2e-fixture-"
SHAPES=(
    ("share/extension","vector.control","control-stage.bin","control-backup.bin",b"old control",b"new control"),
    ("share/extension","vector--1.2.3.sql","sql-stage.bin","sql-backup.bin",None,b"synthetic sql"),
    (".fixture-state","OWNERS.json","ledger-stage.bin","ledger-backup.bin",b'{"sequence":1}',b'{"sequence":2}'),
)
def digest(data): return hashlib.sha256(data).hexdigest()
def write(path, data):
    with path.open("xb") as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
def stamp(path):
    try: s=path.lstat()
    except FileNotFoundError: return None
    if not stat.S_ISREG(s.st_mode) or s.st_nlink!=1:
        raise ValueError("not a single regular file")
    return [s.st_dev,s.st_ino,s.st_nlink,stat.S_IMODE(s.st_mode),digest(path.read_bytes())]
def pathfor(root,e,key): return root/e["folder"]/e[key]
def setup(root):
    assert root.name.startswith(ROOT_PREFIX)
    rows=[]
    for folder,target,stage,backup,old,new in SHAPES:
        d=root/folder;d.mkdir(parents=True,exist_ok=True)
        if old is not None: write(d/target,old)
        write(d/stage,new)
        rows.append(dict(folder=folder,target=target,stage=stage,backup=backup,
                         old=stamp(d/target),new=stamp(d/stage)))
    j=json.dumps(rows,sort_keys=True,separators=(",",":")).encode()
    write(root/".fixture-state"/"JOURNAL.json",j)
    return digest(j)
def read(root,sha):
    if not root.name.startswith(ROOT_PREFIX): raise ValueError("not fixture")
    j=(root/".fixture-state"/"JOURNAL.json").read_bytes()
    if digest(j)!=sha: raise ValueError("journal digest")
    rows=json.loads(j)
    if [(e["folder"],e["target"],e["stage"],e["backup"]) for e in rows] != [x[:4] for x in SHAPES]: raise ValueError("unexpected journal paths")
    return rows
def scan(root,sha):
    rows=read(root,sha); states=[]
    for e in rows:
        t,s,b=(stamp(pathfor(root,e,k)) for k in ("target","stage","backup"))
        if t==e["old"] and s==e["new"] and b is None: phase=0
        elif e["old"] is not None and t is None and s==e["new"] and b==e["old"]: phase=1
        elif t==e["new"] and s is None and b==e["old"]: phase=2
        else: raise ValueError("unrecognized byte, inode, mode, link or path")
        states.append(phase)
    incomplete=False
    for p in states:
        if incomplete and p!=0: raise ValueError("non-prefix")
        if p!=2: incomplete=True
    return rows,states
def move(a,b):
    if os.path.lexists(b): raise ValueError("unexpected occupant")
    # POSIX fixture only, with no concurrent actors. Native Windows no-replace
    # semantics are not simulated as a Win32 pass.
    a.rename(b)
def commit(root,sha,stop=-1):
    rows,states=scan(root,sha)
    if states!=[0,0,0]: raise ValueError("not initial")
    step=0
    for e in rows:
        for a,b in ([("target","backup")] if e["old"] is not None else [])+[("stage","target")]:
            move(pathfor(root,e,a),pathfor(root,e,b));step+=1
            if step==stop: os._exit(73)
    assert step==5
def recover(root,sha,explicit_fixture_reverse=False):
    rows,states=scan(root,sha)
    committed=states[-1]==2
    if committed and not explicit_fixture_reverse: return True
    if explicit_fixture_reverse and not committed: raise ValueError("not committed")
    for e,p in reversed(list(zip(rows,states))):
        if p==2: move(pathfor(root,e,"target"),pathfor(root,e,"stage"))
        if p>0 and e["old"] is not None: move(pathfor(root,e,"backup"),pathfor(root,e,"target"))
    return False
def tree(root):
    out={}
    for p in root.rglob("*"):
        if p.is_symlink(): out[str(p.relative_to(root))]=("symlink",os.readlink(p))
        elif p.is_file():
            s=p.lstat();out[str(p.relative_to(root))]=(s.st_dev,s.st_ino,s.st_nlink,stat.S_IMODE(s.st_mode),digest(p.read_bytes()))
    return out
class PortableFixture(unittest.TestCase):
    def new(self): 
        d=tempfile.TemporaryDirectory(prefix=ROOT_PREFIX)
        self.addCleanup(d.cleanup);r=pathlib.Path(d.name);return r,setup(r)
    def test_verified_commit_then_explicit_scratch_reverse(self):
        r,h=self.new();before=tree(r);commit(r,h)
        self.assertEqual(scan(r,h)[1],[2,2,2]);self.assertTrue(recover(r,h))
        self.assertFalse(recover(r,h,True));self.assertEqual(scan(r,h)[1],[0,0,0]);self.assertEqual(tree(r),before)
    def cut(self,point):
        r,h=self.new();before=tree(r)
        child=subprocess.run([sys.executable,__file__,"child",str(r),h,str(point)],capture_output=True)
        self.assertEqual(child.returncode,73,child.stderr.decode())
        self.assertEqual(recover(r,h),point==5)
        self.assertEqual(scan(r,h)[1],[2,2,2] if point==5 else [0,0,0])
        if point==5: recover(r,h,True)
        self.assertEqual(tree(r),before)
    def test_abrupt_exit_after_1(self):self.cut(1)
    def test_abrupt_exit_after_2(self):self.cut(2)
    def test_abrupt_exit_after_3(self):self.cut(3)
    def test_abrupt_exit_after_4(self):self.cut(4)
    def test_abrupt_exit_after_5(self):self.cut(5)
    def rejects_without_mutation(self,r,h):
        before=tree(r)
        with self.assertRaises(ValueError): recover(r,h)
        self.assertEqual(tree(r),before)
    def test_modified_stage(self):
        r,h=self.new();(r/"share/extension/sql-stage.bin").write_bytes(b"changed")
        self.rejects_without_mutation(r,h)
    def test_unexpected_backup(self):
        r,h=self.new();write(r/"share/extension/control-backup.bin",b"unexpected")
        self.rejects_without_mutation(r,h)
    def test_bad_journal_digest(self):
        r,h=self.new();self.rejects_without_mutation(r,"0"*64)
    def test_nonprefix(self):
        r,h=self.new();d=r/"share/extension";move(d/"sql-stage.bin",d/"vector--1.2.3.sql")
        self.rejects_without_mutation(r,h)
    def test_hardlink(self):
        r,h=self.new();d=r/"share/extension";os.link(d/"sql-stage.bin",d/"unexpected-link")
        self.rejects_without_mutation(r,h)
    def test_symlink(self):
        r,h=self.new();d=r/"share/extension";(d/"sql-stage.bin").unlink();(d/"sql-stage.bin").symlink_to("control-stage.bin")
        self.rejects_without_mutation(r,h)
if __name__=="__main__":
    if len(sys.argv)==5 and sys.argv[1]=="child":
        root=pathlib.Path(sys.argv[2]);commit(root,sys.argv[3],int(sys.argv[4]));raise RuntimeError("missing abrupt exit")
    unittest.main(verbosity=2)
