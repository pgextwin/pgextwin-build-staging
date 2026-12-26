#!/usr/bin/env python3
"""Offline final-candidate install-byte comparator; never a release admission.
Read only one user-supplied local inner package ZIP. No extraction or network.
Compare exactly the retained diagnostic DLL/SQL/control path/size/SHA roster.
Other package members (including NOTICE) are independent review dimensions.
"""
import argparse, bisect, hashlib, io, json, pathlib, re, stat, sys, zipfile

INSTALL = re.compile(r"(?:lib/[A-Za-z0-9_.+-]+\.dll|share/extension/[A-Za-z0-9_.+-]+\.(?:sql|control))")
MAX_ARCHIVE=512*1024*1024
MAX_EXPANDED=1024*1024*1024
MAX_MEMBERS=16384

def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(m):
    return sha(json.dumps(m,sort_keys=True,separators=(",",":")).encode())
def need(ok, reason):
    if not ok: raise ValueError(reason)
def safe_path(n):
    return (n and not n.startswith("/") and "\\" not in n and "\0" not in n and
            not any(c in n for c in ':*?"<>|') and
            all(x not in ("",".","..") and not x.endswith((" ",".")) for x in n.split("/")) and
            all(ord(c)>=32 and ord(c)!=127 for c in n))
def inspect_bytes(raw):
    need(0<len(raw)<=MAX_ARCHIVE,"local package size bound")
    result={};other={};extra=[];dirs=[];seen={}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        need(0<len(entries)<=MAX_MEMBERS,"inner member count bound")
        need(sum(x.file_size for x in entries)<=MAX_EXPANDED,"uncompressed package bound")
        for e in entries:
            n=e.filename[:-1] if e.is_dir() else e.filename
            key=n.casefold()
            # ZipInfo can truncate a raw member name at NUL, so its normalized
            # filename alone is not the actual path presented by the archive.
            need(e.orig_filename==e.filename and safe_path(n) and key not in seen,
                 "unsafe or duplicate inner path")
            seen[key]=e.is_dir()
            mode=(e.external_attr>>16)&0xffff
            kind=stat.S_IFMT(mode)
            need(kind in (0,stat.S_IFREG,stat.S_IFDIR),"special inner member")
            need(not(e.flag_bits&1),"encrypted inner member")
            if e.is_dir():
                need(e.file_size==0 and e.CRC==0 and kind in (0,stat.S_IFDIR),"invalid ZIP directory")
                # Like a regular member, its local header must agree with its
                # central-directory identity. Do not extract.
                need(z.read(e)==b"","invalid ZIP directory payload")
                dirs.append(n)
                continue
            need(kind!=stat.S_IFDIR,"invalid regular member")
            b=z.read(e) # checks member CRC
            need(len(b)==e.file_size,"inner member size differs")
            f=[len(b),sha(b)]
            if INSTALL.fullmatch(n):
                result[n]=f
            else:
                other[n]=f
                if n.casefold().startswith(("lib/","share/extension/","bin/")):
                    extra.append(n)
    # Windows-relative member names must describe one coherent file/directory
    # namespace. A file cannot be the parent of another member (including an
    # empty directory); check case-insensitively and independent of ZIP order.
    names=sorted(seen)
    for key in names:
        if not seen[key]:
            prefix=key+"/"
            i=bisect.bisect_left(names,prefix)
            need(i==len(names) or not names[i].startswith(prefix),"ZIP file-directory prefix collision")
    return {"archive_bytes":len(raw),"archive_sha256":sha(raw),"install_members":result,
            "other_members":other,"extra_runtime_paths":sorted(extra),"directories":sorted(dirs)}

def compare(raw, record):
    baseline=record["install_members"]
    need(len(baseline)==record["install_count"] and canonical(baseline)==record["install_sha"],"corrupt lock")
    new=inspect_bytes(raw)
    members=new["install_members"]
    shared=set(baseline)&set(members)
    changed={n:{"retained":baseline[n],"candidate":members[n]} for n in sorted(shared) if baseline[n]!=members[n]}
    missing=sorted(set(baseline)-set(members))
    added=sorted(set(members)-set(baseline))
    same=not (changed or missing or added or new["extra_runtime_paths"])
    return {
        "slot_key":record["slot_key"],
        "retained_artifact_id":record["artifact_id"],
        "retained_inner_sha256":record["inner_sha256"],
        "retained_install_roster_sha256":record["install_sha"],
        "candidate_archive_bytes":new["archive_bytes"],
        "candidate_archive_sha256":new["archive_sha256"],
        "candidate_install_roster_sha256":canonical(members),
        "candidate_install_member_count":len(members),
        "unchanged_install_count":len(shared)-len(changed),
        "changed_install_members":changed,"missing_install_members":missing,"added_install_members":added,
        "additional_unmodeled_runtime_paths":new["extra_runtime_paths"],
        "comparison":"SAME_INSTALL_MEMBER_BYTES_ONLY" if same else "INSTALL_BYTES_DIFFER_OR_SCOPE_EXPANDED",
        "candidate_noninstall_member_roster_sha256":canonical(new["other_members"]),
        "candidate_noninstall_member_count":len(new["other_members"]),
        "notice_review":"SEPARATE_REQUIRED",
        "effective_recipe_sdk_dependency_binding":"NOT_ESTABLISHED_BY_THIS_COMPARATOR",
        "loaded_module_witness":"NOT_ESTABLISHED_BY_THIS_COMPARATOR",
        "same_package_formal_binding":"NOT_ESTABLISHED",
        "formal_binding_count":0
    }

# Same previously reviewed public input as #622 (standalone CLI boundary only).
REVIEWED_ROOT_BYTES = 162098
REVIEWED_ROOT_SHA256 = "a5ef5122bc7d4f71a1b2894a0b7ebb17c198b80f8a501821dc1229f893a846ab"
REVIEWED_ROOT_BLOB = "3d3fbd527fae6b44f0fc2dfac21379ef918795a0"
def reviewed_root(path):
    # The caller's lock/plan must not define its own trust anchor.
    need(path.is_file() and not path.is_symlink() and
         path.stat().st_size == REVIEWED_ROOT_BYTES,"EXACT_REVIEWED_ROOT_REQUIRED")
    raw=path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    need(len(raw)==REVIEWED_ROOT_BYTES and hashlib.sha256(raw).hexdigest()==REVIEWED_ROOT_SHA256
         and blob==REVIEWED_ROOT_BLOB,"EXACT_REVIEWED_ROOT_REQUIRED")
    return json.loads(raw)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lock",type=pathlib.Path,required=True)
    ap.add_argument("--slot",required=True)
    ap.add_argument("--candidate-zip",type=pathlib.Path,required=True)
    args=ap.parse_args()
    try:
        lock=reviewed_root(args.lock)
    except (ValueError,OSError,KeyError,TypeError):
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":"EXACT_REVIEWED_ROOT_REQUIRED","formal_binding_count":0}))
        return 2
    entries=[r for r in lock["slots"] if r["slot_key"]==args.slot]
    need(len(entries)==1,"slot must match exactly one locked baseline")
    p=args.candidate_zip
    need(p.is_file() and not p.is_symlink() and p.stat().st_size<=MAX_ARCHIVE,"candidate must be a local regular file")
    result=compare(p.read_bytes(),entries[0])
    print(json.dumps(result,sort_keys=True,indent=2))
    # 2 means a material difference requiring review, not a diagnosis failure.
    return 0 if result["comparison"]=="SAME_INSTALL_MEMBER_BYTES_ONLY" else 2
if __name__=="__main__":
    sys.exit(main())
