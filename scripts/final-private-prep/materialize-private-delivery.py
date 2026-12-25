#!/usr/bin/env python3
"""Private local transfer only: exact user-delivered archive + nine PUBLIC reviewed files.
Does not use network, write Git, change repository settings, or start Actions.
Output must be a fresh private directory; never extract into a public worktree.
"""
import argparse, hashlib, json, pathlib, stat, zipfile, io
ARCHIVE_SHA256="f10e78d6587855741e6e6eec3240c614200d052bf6162bceabe334014a0a5477"
ARCHIVE_BYTES=1211576
ARCHIVE_FILES=620
REVIEWED=[
  {
    "path": "metadata/final-private-prep/host-original-lock.json",
    "blob": "780f28400f4ae306792a58fb8d53039edc85aeb8"
  },
  {
    "path": "metadata/final-private-prep/provider-sdk-lock.json",
    "blob": "554bb8a4c206d691081a7144232e9e1343536114"
  },
  {
    "path": "scripts/final-private-prep/reviewed/compare-final-dependency-inputs.py",
    "blob": "bf2cf5496d54c150cbd047e0e4cacf6a39156178"
  },
  {
    "path": "metadata/final-private-prep/slot-plan.json",
    "blob": "829a4e2331f26d4f00a71cef145713c5495e11e5"
  },
  {
    "path": "scripts/final-private-prep/reviewed/prepare-final-candidate-frame.py",
    "blob": "b9c929b9e535e51f2d10bccafa51b24d6048685c"
  },
  {
    "path": "scripts/final-private-prep/reviewed/compose-host-and-bridge-receipts.py",
    "blob": "50f72606281511521e3443d81a12a399dac69100"
  },
  {
    "path": "scripts/final-private-prep/reviewed/verify-winflex-local-original.py",
    "blob": "052930f272f3429f055356d7b53aa41874ecc960"
  },
  {
    "path": "scripts/final-private-prep/reviewed/verify-final-local-tar-original.py",
    "blob": "06cc11c1335f3c903d77668d4bd895132f5acaf0"
  },
  {
    "path": "scripts/final-private-prep/reviewed/verify-egress.py",
    "blob": "c0f04340574da56d7890545fb5bc5c00bb45b673"
  }
]
def need(ok,reason):
    if not ok:raise ValueError(reason)
def gitblob(raw):
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def safe(name):
    p=pathlib.PurePosixPath(name);need(str(p)==name and not p.is_absolute() and not any(x in (".","..",".git") or x.endswith((" ",".")) for x in p.parts) and "\\" not in name and ":" not in name,"UNSAFE_SOURCE_PATH");return p
def main():
    p=argparse.ArgumentParser();p.add_argument("--private-archive",type=pathlib.Path,required=True);p.add_argument("--reviewed-staging-checkout",type=pathlib.Path,required=True);p.add_argument("--new-private-dir",type=pathlib.Path,required=True);a=p.parse_args()
    raw=a.private_archive.read_bytes();need(len(raw)==ARCHIVE_BYTES and hashlib.sha256(raw).hexdigest()==ARCHIVE_SHA256,"EXACT_PRIVATE_ARCHIVE_REQUIRED")
    verified={}
    base=a.reviewed_staging_checkout.resolve(strict=True)
    for row in REVIEWED:
        f=base/safe(row["path"]);need(f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(base),"REVIEWED_PUBLIC_FILE_REQUIRED")
        b=f.read_bytes();need(gitblob(b)==row["blob"],"REVIEWED_PUBLIC_FILE_BLOB_MISMATCH");verified[row["path"]]=b
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        members=z.infolist();names=[i.filename for i in members]
        need(len(names)==ARCHIVE_FILES and len(set(n.casefold() for n in names))==len(names) and z.testzip() is None,"ARCHIVE_ROSTER_OR_CRC")
        for i in members:
            safe(i.filename);need(not i.is_dir() and stat.S_IFMT(i.external_attr>>16) in (0,stat.S_IFREG),"REGULAR_SOURCE_ONLY")
        need(not set(names)&set(verified),"PUBLIC_PRIVATE_SOURCE_COLLISION")
        material={n:z.read(n) for n in names}
    material.update(verified); dest=a.new_private_dir
    need(not dest.exists(),"NEW_PRIVATE_DESTINATION_REQUIRED")
    dest.mkdir(mode=0o700)
    for n,b in sorted(material.items()):
        f=dest/safe(n);f.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        with f.open("xb") as w:w.write(b)
        f.chmod(0o600);need(f.read_bytes()==b,"PRIVATE_TRANSFER_BYTE_READBACK")
    print(json.dumps({"privateSourceFiles":ARCHIVE_FILES,"reviewedPublicInputs":len(verified),"readBackFiles":len(material),"candidateEffectiveRecipeRows":296,"actualRuntimeRecipeBindings":0,"formalBindingCount":0,"dispatchPerformed":False},sort_keys=True))
if __name__=="__main__":main()
