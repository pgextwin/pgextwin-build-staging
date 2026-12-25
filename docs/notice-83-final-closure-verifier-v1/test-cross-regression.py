#!/usr/bin/env python3
"""Reproduce old #617 false results and corrected fixture tests with memory-only files.
No network, normal disk writes, original package mutation or actual final admission.
"""
import argparse,hashlib,io,json,pathlib,types,zipfile
class VPath:
 files={};dirs=set()
 def __init__(self,p):self.p=pathlib.PurePosixPath(str(p))
 def __str__(self):return str(self.p)
 def __truediv__(self,p):return VPath(self.p/p)
 @property
 def name(self):return self.p.name
 @property
 def parents(self):return [VPath(p) for p in self.p.parents]
 def exists(self):return str(self) in VPath.files or str(self) in VPath.dirs
 def mkdir(self,*a,**kw):VPath.dirs.add(str(self))
 def read_bytes(self):return VPath.files[str(self)]
 def write_bytes(self,b):VPath.files[str(self)]=bytes(b)
 def write_text(self,s,encoding='utf-8'):self.write_bytes(s.encode(encoding))
 def unlink(self):VPath.files.pop(str(self))
 def stat(self):return types.SimpleNamespace(st_size=len(self.read_bytes()))
class VT:
 def __enter__(self):VPath.files={};VPath.dirs={'/virtual'};return '/virtual'
 def __exit__(self,*a):pass
def oldcases():
 root=VPath('/virtual');VPath.files={};VPath.dirs={'/virtual'}
 B=root/'base';S=root/'sel';D=root/'src';Z=root/'zip';L=root/'license'
 for p in (B,S,D,Z,L):p.mkdir()
 delta=b"new notice";expected_license=b"expected license";fake=b"wrong license"
 bm={"upstream":{"repository":"fixture/demo","version":"1.0","commit":"a"*40},"postgresql":{"majors":[18]},
 "license":{"verifyAgainstUpstream":True,"files":[]},"packaging":{"files":[
 {"source":"license","path":"licenses/LICENSE","destination":"LICENSE","targets":["zip"]}]}}
 sm=json.loads(json.dumps(bm));sm['packaging']['files'].append({"source":"license","path":"licenses/NOTICE","destination":"NOTICE","targets":["zip"]})
 b=json.dumps(bm).encode();s=json.dumps(sm).encode();(B/'demo.json').write_bytes(b);(S/'demo.json').write_bytes(s);(D/'demo__NOTICE').write_bytes(delta)
 f={"groups":[{"extension":"demo","baselineManifestSha256":old.sha256_bytes(b),"manifestBlob":old.git_blob_sha1(s),"majors":[18],
     "sources":[{"destination":"NOTICE","majors":[18],"sourceKind":"license","path":"licenses/NOTICE","blob":old.git_blob_sha1(delta),
                   "bytes":len(delta),"sha256":old.sha256_bytes(delta)}]}]}
 zp=Z/'demo-pg18.zip';sha=Z/'demo-pg18.zip.sha256';sb=Z/'demo-pg18.spdx.json'
 def put(entries):
  raw=old.make_deterministic_zip(entries);zp.write_bytes(raw);return raw
 def check(mode,require_sidecars=False,supp=None,spec=f):
  return old.verify_all_slots(spec,B,S,D,Z,mode=mode,require_sidecars=require_sidecars,supplement_license_dir=supp)[0]
 observations={}
 good={'LICENSE':expected_license,'NOTICE':delta}
 put(good)
 observations['arbitrary_one_slot_retained_claim']=check('retained-audit')['governance']['status']
 observations['missing_both_sidecars_old_count']=check('final-closure')['counts']['finalProductionZipClosedSlots']
 # Old final with altered unchanged license + matching checksum and nonempty but unrelated SBOM.
 raw=put({'LICENSE':fake,'NOTICE':delta});sha.write_text(old.sha256_bytes(raw)+'  bogus.zip\n');sb.write_text('{}')
 observations['altered_unchanged_and_unlinked_sbom_old_count']=check('final-closure',True)['counts']['finalProductionZipClosedSlots']
 sha.write_text('')
 try:check('final-closure',True)
 except IndexError:observations['empty_checksum_old_exception']='IndexError'
 observations['duplicate_spec_old_slot_count']=check('retained-audit',spec={'groups':[f['groups'][0]]*2})['counts']['slotsTotal']
 # Wrong unpinned supplement changes reference from incomplete to 'full'.
 put({'NOTICE':delta});(L/'demo/licenses/LICENSE').write_bytes(fake)
 observations['wrong_supplement_old_count']=check('retained-audit',supp=L)['counts']['referenceFullNoticeSliceWithRepoSupplementSlots']
 zp.unlink()
 observations['missing_retained_zip_old_status']=check('retained-audit')['governance']['status']
 def arc(entries):
  b=io.BytesIO()
  with zipfile.ZipFile(b,'w') as z:
   for n,raw in entries:z.writestr(n,raw)
  return b.getvalue()
 for label,entries in [('unsafe_directory',[('../',b''),('LICENSE',expected_license)]),
                       ('file_dir_collision',[('x/',b''),('X',b'file')]),
                       ('prefix_collision',[('x',b'file'),('x/LICENSE',expected_license)])]:
  old.read_zip_entries(arc(entries));observations[label+'_old_accepted']=True
 observations['duplicate_json_old_accepted']=old.parse_json_bytes(b'{"a":1,"a":2}')=={'a':2}
 return observations

def main():
    global old,new
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--old-verifier",type=pathlib.Path,required=True)
    ap.add_argument("--input-lock",type=pathlib.Path)
    ap.add_argument("--retained-reference-index",type=pathlib.Path)
    q=ap.parse_args()
    def mod(name,b):
        m=types.ModuleType(name);exec(compile(b,name,"exec"),m.__dict__);return m
    oldraw=q.old_verifier.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(oldraw)).encode()+b"\0"+oldraw).hexdigest()=="8e1bb562b9bd7d608ad27e345d6a56b072258f46","wrong old #617 verifier"
    old=mod("fixed_old_617",oldraw)
    source=(pathlib.Path(__file__).resolve().parents[2]/"scripts"/"verify-notice-final-closure.py").read_bytes()
    new=mod("corrected_617",source)
    scope=None
    if q.input_lock or q.retained_reference_index:
        assert q.input_lock and q.retained_reference_index
        raw=q.input_lock.read_bytes();rraw=q.retained_reference_index.read_bytes()
        idx,fixture=new.reviewed_reference(new.parse_json_bytes(raw),raw,rraw,None)
        assert len(idx)==83 and not fixture
        scope={"exactLockedSlots":len(idx),"actualFinalProductionClosed":0}
    for m in (old,new):
        m.Path=VPath;m.tempfile=types.SimpleNamespace(TemporaryDirectory=VT)
    prior=old.run_self_test();corrected=new.run_self_test();observed=oldcases()
    assert prior["selfTest"]==corrected["selfTest"]=="PASS"
    assert observed["missing_both_sidecars_old_count"]==1
    assert observed["altered_unchanged_and_unlinked_sbom_old_count"]==1
    assert observed["duplicate_spec_old_slot_count"]==2
    assert observed["wrong_supplement_old_count"]==1
    assert observed["empty_checksum_old_exception"]=="IndexError"
    assert observed["arbitrary_one_slot_retained_claim"].startswith("PASS_83")
    assert observed["missing_retained_zip_old_status"].startswith("PASS_83")
    assert all(observed[k] for k in ("unsafe_directory_old_accepted","file_dir_collision_old_accepted","prefix_collision_old_accepted","duplicate_json_old_accepted"))
    print(json.dumps({"oldSelfTest":prior,"oldReproductions":observed,"corrected":corrected,"scope":scope,"fixtureOnly":True,"actualFinalProductionClosed":0},sort_keys=True))

if __name__=="__main__":main()
