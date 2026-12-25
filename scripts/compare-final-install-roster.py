#!/usr/bin/env python3
"""Offline final-candidate install-byte comparator; never a release admission.
Read only one user-supplied local inner package ZIP. No extraction or network.
Compare exactly the retained diagnostic DLL/SQL/control path/size/SHA roster.
Other package members (including NOTICE) are independent review dimensions.
"""
import argparse, hashlib, io, json, pathlib, re, stat, sys, zipfile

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
    result={};other={};extra=[];dirs=[];seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        entries=z.infolist()
        need(0<len(entries)<=MAX_MEMBERS,"inner member count bound")
        need(sum(x.file_size for x in entries)<=MAX_EXPANDED,"uncompressed package bound")
        for e in entries:
            n=e.filename[:-1] if e.is_dir() else e.filename
            need(safe_path(n) and n.casefold() not in seen,"unsafe or duplicate inner path")
            seen.add(n.casefold())
            mode=(e.external_attr>>16)&0xffff
            kind=stat.S_IFMT(mode)
            need(kind in (0,stat.S_IFREG,stat.S_IFDIR),"special inner member")
            need(not(e.flag_bits&1),"encrypted inner member")
            if e.is_dir():
                need(e.file_size==0 and kind in (0,stat.S_IFDIR),"invalid ZIP directory")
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

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--lock",type=pathlib.Path,required=True)
    ap.add_argument("--slot",required=True)
    ap.add_argument("--candidate-zip",type=pathlib.Path,required=True)
    args=ap.parse_args()
    lock=json.loads(args.lock.read_text(encoding="utf-8"))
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
