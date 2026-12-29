#!/usr/bin/env python3
import argparse, hashlib, json, re, subprocess, tarfile, tomllib
from pathlib import Path, PurePosixPath
from collections import defaultdict

EXPECTED_LOCK = "24357ee0ba37ebbc6161f159dc21bebec31237c081a0352cdba23cf6f1ac116a"
TARGET = "x86_64-pc-windows-msvc"
MAJORS = (15, 16, 17, 18)
NAMED = re.compile(r"^(?:LICENSE|LICENCE|COPYING|COPYRIGHT|NOTICE|UNLICENSE|AUTHORS)(?:$|[-_. ])", re.I)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def closure(meta, kinds):
    nodes = {x["id"]: x for x in meta["resolve"]["nodes"]}
    seen, todo = set(), [meta["resolve"]["root"]]
    while todo:
        key = todo.pop()
        if key in seen: continue
        seen.add(key)
        todo += [d["pkg"] for d in nodes[key]["deps"] if any(k["kind"] in kinds for k in d["dep_kinds"])]
    return seen

def identity(row):
    return row["name"], row["version"], row.get("source")

def archive_for(home, row, checksum):
    found = list((home / "registry/cache").glob("*/" + row["name"] + "-" + row["version"] + ".crate"))
    assert len(found) == 1, (row["name"], row["version"], len(found))
    raw = found[0].read_bytes()
    assert sha(raw) == checksum, ("crate SHA", row["name"], row["version"])
    return found[0]

def choose_named(paths, declared):
    return sorted(p for p in paths if NAMED.match(PurePosixPath(p).name) or p == declared)

def raw_archive_members(archive):
    with tarfile.open(archive, "r:gz") as z:
        out = {}
        for x in z.getmembers():
            if not x.isfile(): continue
            rel = PurePosixPath(x.name)
            assert len(rel.parts)>1 and ".." not in rel.parts
            name = "/".join(rel.parts[1:])
            assert name not in out
            if NAMED.match(rel.name) or rel.name in ("Cargo.toml", "Cargo.toml.orig", "README.md", "README", "lib.rs", "index_tests.rs") or name.endswith(".rs") and x.size <= 200000:
                out[name] = z.extractfile(x).read()
        return out

def original_headers(files):
    result = []
    for name, data in sorted(files.items()):
        if not (name.endswith(".rs") or PurePosixPath(name).name in ("Cargo.toml", "Cargo.toml.orig", "README", "README.md")):
            continue
        try: text = data.decode("utf-8")
        except UnicodeDecodeError: continue
        for i, line in enumerate(text.splitlines(keepends=True)):
            if re.search(r"(?i)(?:SPDX-(?:FileCopyrightText|License-Identifier)|copyright\s*\(c\)|copyright [12][0-9]{3}|copyright is dedicated|creativecommons.org/publicdomain/zero|license\s*=\s*\"|licensed under (?:the )?(?:Apache|MIT)|opensource.org/licenses/MIT|apache.org/licenses/LICENSE-2.0)",line):
                result.append((name, i+1, line.encode("utf-8")))
    return result

def collect(lock_path, metadata_dir, cargo_home, about_path, fallback_path, output):
    lock = lock_path.read_bytes()
    assert sha(lock)==EXPECTED_LOCK, "historical Cargo.lock differs"
    pinned = {identity(x):x for x in tomllib.loads(lock.decode("utf-8"))["package"]}
    metas = [load(metadata_dir / f"pg{i}-metadata.json") for i in MAJORS]
    scopes = [(closure(m,{None}),closure(m,{None,"build"})) for m in metas]
    assert all(s == scopes[0] for s in scopes), "different Windows dependency graphs; preserve actual scope instead of collapsing"
    normal, reachable = scopes[0]
    rows = {x["id"]:x for x in metas[0]["packages"]}
    assert all(identity(rows[k]) in pinned for k in reachable)
    fallback = defaultdict(list)
    for row in load(fallback_path):
        if not isinstance(row,dict): continue
        data = Path(row["local"]).read_bytes()
        assert sha(data)==row["sha256"] and len(data)==row["bytes"]
        if row.get("gitBlob"):
            blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
            assert blob==row["gitBlob"]
        fallback[row["group"]].append((row,data))
    about=load(about_path)
    identified=defaultdict(list)
    for item in about["licenses"]:
        for user in item["used_by"]:
            k=user["crate"]["id"]
            identified[k].append((item["id"],item["text"].encode("utf-8")))
    corpus=defaultdict(lambda: {"data":b"","references":[]})
    entries=[]
    def retain(raw, ref):
        # Preserve bytes; do not normalize or invent missing copyright text.
        raw.decode("utf-8")
        h=sha(raw)
        x=corpus[h]
        if x["data"]: assert x["data"]==raw
        x["data"]=raw
        if ref not in x["references"]: x["references"].append(ref)
        return h
    groups={"pg_tokenizer":"root","include-flate-compress":"include-flate",
        "include-flate-codegen":"include-flate","lindera-dictionary":"lindera"}
    original_missing=[]; supporting=[]; archive_count=0; git_count=0; root_count=0
    for k in sorted(reachable):
        row = rows[k]; pin=pinned[identity(row)]; name=row["name"]; version=row["version"]
        scope="normal" if k in normal else "build-only"
        rec={"name":name,"version":version,"source":row.get("source"),"checksum":pin.get("checksum"),"scope":scope,"license":row.get("license"),"named":[],"fallback":[],"sourceHeaders":[],"canonicalTexts":[]}
        base={"crate":name,"version":version}
        source=row.get("source") or ""
        if source.startswith("registry+"):
            archive=archive_for(cargo_home,row,pin["checksum"]); archive_count+=1
            files=raw_archive_members(archive)
            named=choose_named(files,row.get("license_file"))
            for path in named:
                h=retain(files[path],{**base,"kind":"crateArchive","path":path,"archiveSha256":pin["checksum"]})
                rec["named"].append({"path":path,"sha256":h,"bytes":len(files[path])})
        elif source.startswith("git+"):
            git_count+=1; path=Path(row["manifest_path"]).parent
            commit=subprocess.check_output(["git","-C",str(path),"rev-parse","HEAD"],text=True).strip()
            assert commit==source.rsplit("#",1)[1]
            files={p.relative_to(path).as_posix():p.read_bytes() for p in path.rglob("*") if p.is_file() and not p.is_symlink() and ".git" not in p.relative_to(path).parts and (NAMED.match(p.name) or p.suffix==".rs")}
            for path in choose_named(files,row.get("license_file")):
                h=retain(files[path],{**base,"kind":"pinnedGit","path":path,"commit":commit})
                rec["named"].append({"path":path,"sha256":h,"bytes":len(files[path])})
        else:
            root_count+=1; assert name=="pg_tokenizer"; files={}
        if not rec["named"]:
            group="pgrx" if name=="pgrx" or name.startswith("pgrx-") else groups.get(name,name)
            for rowf,raw in fallback.get(group,[]):
                kind=rowf.get("sourceType","exactVcs")
                ref={k:v for k,v in rowf.items() if k not in ("local","first","group")}
                h=retain(raw,{**base,"kind":kind,**ref})
                rec["fallback"].append({"sha256":h,"bytes":len(raw),"kind":kind,"source":ref})
            if not any(z["kind"] in ("exactVcs","exactVcsRenamedOwner") for z in rec["fallback"]):
                original_missing.append({"name":name,"version":version,"scope":scope,"license":row.get("license"),"fallbackKinds":sorted(set(z["kind"] for z in rec["fallback"]))})
            for namepath,line,raw in original_headers(files):
                h=retain(raw,{**base,"kind":"literalSourceHeader","path":namepath,"line":line,"archiveSha256":pin.get("checksum")})
                rec["sourceHeaders"].append({"path":namepath,"line":line,"sha256":h})
            for lic,raw in identified.get(k,[]):
                # SPDX generic MIT templates with unfilled copyright fields are
                # not evidence of the missing original copyright attribution.
                if re.search(rb"<year>|<copyright holders>",raw,re.I):
                    continue
                h=retain(raw,{**base,"kind":"cargoAboutCanonicalOrDetected","licenseId":lic})
                rec["canonicalTexts"].append({"licenseId":lic,"sha256":h})
            if rec["fallback"] or (rec["sourceHeaders"] and rec["canonicalTexts"]):
                supporting.append([name,version])
        entries.append(rec)
    assert archive_count+git_count+root_count==len(reachable)
    output.mkdir(parents=True,exist_ok=True)
    notice=bytearray()
    index=[]
    for h, group in sorted(corpus.items()):
        raw=group["data"]; refs=sorted(group["references"],key=lambda x:json.dumps(x,sort_keys=True))
        header=json.dumps({"sha256":h,"bytes":len(raw),"references":refs},ensure_ascii=True,sort_keys=True,separators=(",",":")).encode()
        notice.extend(b"\n===== LICENSE/NOTICE SOURCE =====\n"+header+b"\n")
        offset=len(notice);notice.extend(raw);notice.extend(b"\n")
        index.append({"sha256":h,"offset":offset,"bytes":len(raw),"references":len(refs)})
    data=bytes(notice);data.decode("utf-8")
    (output/"THIRD_PARTY_RUST_NOTICES.txt").write_bytes(data)
    for x in index:assert sha(data[x["offset"]:x["offset"]+x["bytes"]])==x["sha256"]
    result={"lockSha256":EXPECTED_LOCK,"lockBytes":len(lock),"lockPackages":len(pinned),"target":TARGET,"pgMajors":list(MAJORS),"normalClosure":len(normal),"buildInclusiveClosure":len(reachable),"registryArchivesVerified":archive_count,"gitExactCommitVerified":git_count,"rootVerified":root_count,"sourceTextGroups":len(index),"noticeBytes":len(data),"noticeSha256":sha(data),"sourceOriginalMissing":original_missing,"supportingEvidence":supporting,"originalComplete":not original_missing,"entries":entries,"texts":index}
    (output/"notice-inventory.json").write_text(json.dumps(result,ensure_ascii=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in ("entries","texts")},ensure_ascii=True))
def main():
    p=argparse.ArgumentParser()
    for opt in ("lock","metadata-dir","cargo-home","about","fallback","output"): p.add_argument("--"+opt,required=True,type=Path)
    a=p.parse_args();collect(a.lock,a.metadata_dir,a.cargo_home,a.about,a.fallback,a.output)
if __name__=="__main__":main()
