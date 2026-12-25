#!/usr/bin/env python3
"""Read-only search of an explicitly supplied private vault for four HTTP receipts.
No downloads, new receipt generation, extraction, or copying. Never prints raw contents.
A matching readback member alone is not a recovered original outer ZIP.
"""
import argparse, hashlib, io, json, os, pathlib, stat, zipfile

# Reviewed locator projection of the four original rows in #589
# (HEAD 32413a48f18a4c0bd7bf1d138eaae4e383f24c92). Future replacement
# planning metadata is deliberately excluded from this historical identity.
REVIEWED_IDENTITY_SHA256="320950629938822c347f8c93dc880f1b2159cf38c65014e488f6e8665f923a1f"
INTEGER_FIELDS=("pg","pr","id","zipBytes","readbackBytes")
STRING_FIELDS=("slot_key","head","run","receipt_repo","zipSha","readbackSha","approval","required_receipt_member")

def sha(x): return hashlib.sha256(x).hexdigest()
def reviewed_receipts(rows):
    if type(rows) is not list or len(rows)!=4:
        raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
    out=[]
    for row in rows:
        if type(row) is not dict or any(type(row.get(k)) is not int for k in INTEGER_FIELDS) or any(
                type(row.get(k)) is not str for k in STRING_FIELDS):
            raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
        out.append({k:row[k] for k in INTEGER_FIELDS+STRING_FIELDS})
    out.sort(key=lambda r:r["pg"])
    if [r["pg"] for r in out]!=[15,17,18,19]:
        raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
    wire=json.dumps(out,sort_keys=True,separators=(",",":")).encode()
    if sha(wire)!=REVIEWED_IDENTITY_SHA256:
        raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
    return out

def read_reviewed_lock(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
            d[k]=v
        return d
    def nonfinite(_): raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
    lock=json.loads(raw,object_pairs_hook=unique,parse_constant=nonfinite)
    if type(lock) is not dict:
        raise ValueError("UNREVIEWED_HTTP_HISTORICAL_IDENTITY")
    return reviewed_receipts(lock.get("historicalReceipts"))

def regular(p,s):
    return stat.S_ISREG(s.st_mode) and not p.is_symlink() and not getattr(s,"st_file_attributes",0)&0x400
def check_json(raw):
    try: return isinstance(json.loads(raw),dict)
    except (ValueError,UnicodeError): return False
def scan(root, rows, include_paths=False, scan_renamed=False):
    # Bind fixed original identities before opening any path in a selected
    # vault. The caller cannot provide a self-repinned historical record.
    return _scan_candidates(root,reviewed_receipts(rows),include_paths,scan_renamed)

def _scan_candidates(root, rows, include_paths=False, scan_renamed=False):
    """Internal byte-matching implementation, also exercised by local fixtures."""
    root=root.resolve(strict=True)
    if not root.is_dir(): raise ValueError("private root must be a directory")
    result={r["slot_key"]:{"originalZip":[],"exactReadbackOnly":[],"trueApprovalFile":[]} for r in rows}
    count=0; read_count=0; skipped=0
    def report(r, group, path, **fields):
        value={"bytes":fields.pop("bytes"),"sha256":fields.pop("sha256"),**fields}
        if include_paths:value["privateRelativePath"]=path.relative_to(root).as_posix()
        result[r["slot_key"]][group].append(value)
    for directory, dirs, files in os.walk(root,followlinks=False):
        dp=pathlib.Path(directory)
        dirs[:]=[d for d in dirs if not d.startswith(".") and not (dp/d).is_symlink() and not getattr((dp/d).lstat(),"st_file_attributes",0)&0x400]
        for name in files:
            count+=1
            if count>200000: raise RuntimeError("search limit: select narrower private root")
            p=dp/name
            try: st=p.lstat()
            except OSError: skipped+=1; continue
            if not regular(p,st): continue
            tag=p.relative_to(root).as_posix().lower()
            suffix=p.suffix.lower()
            candidates=[r for r in rows if (str(r["id"]) in tag or str(r["run"]) in tag or
                ("http" in tag and ("pg"+str(r["pg"]) in tag or "pg_"+str(r["pg"]) in tag)))]
            exact_outer=[r for r in rows if st.st_size==r["zipBytes"] and suffix==".zip" and (scan_renamed or r in candidates)]
            exact_member=[r for r in rows if st.st_size==r["readbackBytes"] and suffix==".json" and (scan_renamed or r in candidates or p.name=="readback.json")]
            approvals=[r for r in rows if p.name.lower()==f"approval-pr{r['pr']}.json" and st.st_size<=65536]
            try:
                raw=None
                if exact_outer or exact_member or approvals:
                    raw=p.read_bytes();read_count+=1; digest=sha(raw)
                    for r in exact_outer:
                        if digest!=r["zipSha"]:continue
                        try:
                            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                                if z.namelist()!=["readback.json"] or z.testzip() is not None:continue
                                b=z.read("readback.json")
                            if len(b)==r["readbackBytes"] and sha(b)==r["readbackSha"] and check_json(b):
                                report(r,"originalZip",p,bytes=len(raw),sha256=digest,memberBytes=len(b),memberSha256=sha(b),crcPassed=True)
                        except (OSError,ValueError,zipfile.BadZipFile):skipped+=1
                    for r in exact_member:
                        if digest==r["readbackSha"] and check_json(raw):
                            report(r,"exactReadbackOnly",p,bytes=len(raw),sha256=digest,originalOuterZipProved=False,source="standalone-member")
                    for r in approvals:
                        if digest==r["approval"] and check_json(raw):
                            report(r,"trueApprovalFile",p,bytes=len(raw),sha256=digest)
                # Named archive candidates may have been repacked. Inspect only
                # directory and the unique exact size readback.json member; never
                # touch unrelated members or regression/raw failure files.
                if suffix==".zip" and candidates and 0<st.st_size<=16*1024*1024 and not any(
                       any(x["sha256"]==(sha(raw) if raw is not None else "") for x in result[r["slot_key"]]["originalZip"]) for r in exact_outer):
                    with zipfile.ZipFile(p) as z:
                        entries=[x for x in z.infolist() if x.filename=="readback.json" and not x.is_dir()]
                        if len(entries)!=1:continue
                        rset=[r for r in candidates if entries[0].file_size==r["readbackBytes"]]
                        if not rset:continue
                        b=z.read(entries[0]);read_count+=1
                        digest=sha(b)
                        for r in rset:
                            if digest==r["readbackSha"] and check_json(b):
                                report(r,"exactReadbackOnly",p,bytes=len(b),sha256=digest,originalOuterZipProved=False,source="member-in-unverified-container")
            except (OSError,ValueError,RuntimeError,zipfile.BadZipFile):skipped+=1
    # No receipt body, arbitrary path or private values unless operator explicitly
    # asks for exact matching relative path to recover the original.
    return {"rootScope":"operator-selected private directory", "filesVisited":count,"candidateReads":read_count,
            "inaccessibleOrInvalidCandidates":skipped,"slots":result, "formalBindingCount":0}

def main():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--private-root",type=pathlib.Path,required=True)
    a.add_argument("--lock",type=pathlib.Path,required=True)
    a.add_argument("--scan-renamed",action="store_true",help="also hash same-sized renamed .zip/.json files in this selected vault")
    a.add_argument("--include-relative-paths",action="store_true",help="print relative matching file names privately, not to a public PR")
    x=a.parse_args()
    try:
        rows=read_reviewed_lock(x.lock.read_bytes())
    except (OSError,ValueError):
        raise SystemExit("HOLD_UNREVIEWED_HTTP_HISTORICAL_IDENTITY") from None
    print(json.dumps(scan(x.private_root,rows,x.include_relative_paths,x.scan_renamed),indent=2,sort_keys=True))
if __name__=="__main__":main()
