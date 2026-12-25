"""One PG15 final-ten diagnostic rebuild supply. Never run PostgreSQL or the built DLL."""
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import stat
import struct
import subprocess
import tarfile
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SCOPE = "rebuild-supply-pg-tle-pg15-20-final-ten-v1"
REPO = "pgextwin/pgextwin-build-staging"
REF = "refs/heads/rehearsal/" + SCOPE
SDK_SHA = "7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911"
SOURCE_SHA = "186bbc0c513450b15477bcafc0eee747c89b8c6dc50e11ce1abb06890938ee8a"
PATCH_SHA = "bb4781323129e32d8d7de667919e542211bf5ea3fa374ddc7144abccc0aa5c47"
FLEX_SHA = "39c6086ce211d5415500acc5ed2d8939861ca1696aee48909c7f6daf5122b505"
OLD_PATCH_SHA = "c2e1d8c4f2c2f97d875a8475cff3e6239d3c773a6f8a4b49cd3ff190fbc33be2"
OLD_ARTIFACT_SHA = "ba4077162b295a0cea7a42204ee3b0a1c679a70902ccbeb3d98a864052cc7d86"
STATIC_BLOB = "b2700da72fcd35269d4abb2ca2851fba9c296180"
PATCH_BLOB = "5d0057399fc4b02cd9d5ec15a47de195de59fbf7"
SOURCE_COMMIT = "6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b"
SOURCE_URL = "https://codeload.github.com/aws/pg_tle/tar.gz/" + SOURCE_COMMIT
FLEX_URL = "https://github.com/lexxmark/winflexbison/releases/download/v2.5.24/win_flex_bison-2.5.24.zip"
PROPOSAL_HEAD = "f0ad8fa20944f9c887a1cc7d93e6d5ea435e6f44"
DENY_DIGESTS = (SDK_SHA, SOURCE_SHA, PATCH_SHA, FLEX_SHA, OLD_PATCH_SHA, OLD_ARTIFACT_SHA, "0240d6b9eccdd3b43610622ad05c01969591cf96b2c0d94c488d5d083eadd8b7", "2d22dd0512ca6e97eeec56c17452eab1dff9f629bb50d610b5452654478efdf9")

class Hold(Exception):
    pass

def need(ok, reason):
    if not ok:
        raise Hold(reason)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def fact(raw):
    return {"bytes": len(raw), "sha256": sha(raw)}

def file_fact(path):
    with path.open("rb") as f:
        return {"bytes": path.stat().st_size, "sha256": hashlib.file_digest(f, "sha256").hexdigest()}

def blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

def verify(raw, spec, reason):
    need(fact(raw) == {"bytes": spec["bytes"], "sha256": spec["sha256"]}, reason)

def write_new(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(raw)

def identity(pin):
    env = os.environ
    req = {"PV_SCOPE": SCOPE, "GITHUB_REPOSITORY": REPO, "PV_REPO_ID": "1504524330",
           "PV_REPO_PRIVATE": "false", "GITHUB_EVENT_NAME": "workflow_dispatch",
           "GITHUB_RUN_ATTEMPT": "1", "RUNNER_ENVIRONMENT": "github-hosted",
           "RUNNER_OS": "Windows", "RUNNER_ARCH": "X64", "GITHUB_REF": REF,
           "PV_ALLOW_SOURCE": "true", "PV_ALLOW_EDB": "true", "PV_ALLOW_FLEX": "true",
           "PV_ALLOW_PATCH": "true", "PV_ALLOW_PRIOR": "false"}
    need(all(env.get(k) == v for k, v in req.items()), "DENIED_SCOPE_OR_APPROVAL")
    head = env.get("GITHUB_SHA", "")
    need(re.fullmatch(r"[0-9a-f]{40}", head) and env.get("PV_EXPECTED_COMMIT") == head and
         re.fullmatch(r"[1-9][0-9]{6,15}", env.get("GITHUB_RUN_ID", "")), "DENIED_HEAD_OR_RUN")
    x = env.get("PV_PREFLIGHT", "").split(":")
    need(len(x) == 6 and x[:3] == ["v1", SCOPE, head] and
         re.fullmatch(r"[1-9][0-9]{9}", x[3]) and re.fullmatch(r"[0-9a-f]{64}", x[4]) and
         x[4] not in DENY_DIGESTS and x[5] == SDK_SHA, "DENIED_RECEIPT")
    age = int(time.time()) - int(x[3])
    need(-60 <= age <= 900, "DENIED_STALE_RECEIPT")
    need(pin["kind"] == "DIAGNOSTIC_REBUILD_SUPPLY_BUILD_ONLY" and pin["scope"] == SCOPE and
         pin["ref"] == "rehearsal/" + SCOPE and pin["repo"] == REPO and pin["repoId"] == 1504524330 and
         pin["pgMajor"] == 15 and int(pin["serverVersionNum"]) == 150020 and
         pin["sdk"]["sha256"] == SDK_SHA and pin["sdk"]["bytes"] == 376090444 and
         pin["sdk"]["entryCount"] == 21876 and pin["source"]["sha256"] == SOURCE_SHA and
         pin["source"]["bytes"] == 161369 and pin["source"]["memberCount"] == 122 and
         pin["source"]["downloadUrl"] == SOURCE_URL and pin["source"]["commit"] == SOURCE_COMMIT and
         pin["proposal"]["head"] == PROPOSAL_HEAD and pin["proposal"]["bytes"] == 99199 and
         pin["proposal"]["sha256"] == PATCH_SHA and pin["proposal"]["blob"] == PATCH_BLOB and
         pin["winFlexBison"]["sha256"] == FLEX_SHA and pin["winFlexBison"]["url"] == FLEX_URL and
         pin["winFlexBison"]["maxRedirects"] == 1 and
         pin["winFlexBison"]["allowedRedirectHosts"] == ["release-assets.githubusercontent.com", "objects.githubusercontent.com"] and
         pin["patchApplication"]["mode"]=="STRICT_RAW_LF_RECORDS_EXACT_INDEX_NO_FUZZ" and
         pin["patchApplication"]["expectedHunks"]==56 and pin["patchApplication"]["expectedFiles"]==5 and
         pin["patchApplication"]["gitApplyExecuted"] is False and
         not pin["priorBaselineReference"]["authorizedArtifactRead"] and
         not pin["priorBaselineReference"]["eligibleForTarget"], "DENIED_PIN")
    return {"scope": SCOPE, "ref": REF, "commit": head, "run": int(env["GITHUB_RUN_ID"]),
            "attempt": 1, "recordedEpoch": int(x[3]), "approvalRecordSha256": x[4],
            "sdkSha256": SDK_SHA, "ageSecondsAtAccess": age}

def archive_name(name):
    reserved = {"CON", "NUL", "AUX", "PRN"} | {f"{x}{i}" for x in ("COM", "LPT") for i in "123456789¹²³"}
    need(name and not any(x in ("", ".", "..") or x.endswith((".", " ")) or
                         x.split(".")[0].upper() in reserved or
                         any(ord(c) < 32 or c in ':\\*?"<>|' for c in x)
                         for x in name.split("/")), "ARCHIVE_PATH")
    return name.split("/")

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

def download(url, expected_sha, limit, exact_bytes=None, redirect_hosts=()):
    """Fixed, individually approved public origin only; never report signed redirect URLs."""
    opener = urllib.request.build_opener(NoRedirect())
    current = url
    redirected = False
    while True:
        try:
            req = urllib.request.Request(current, headers={"User-Agent":"pgextwin-diagnostic-build", "Accept-Encoding":"identity"})
            with opener.open(req, timeout=45) as response:
                need(response.status == 200 and response.geturl() == current, "DOWNLOAD_HTTP_IDENTITY")
                raw = response.read(limit + 1)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (301, 302, 303, 307, 308) or redirected or not redirect_hosts:
                raise Hold("DOWNLOAD_HTTP_OR_REDIRECT")
            next_url = error.headers.get("Location", "")
            error.close()
            u = urllib.parse.urlsplit(next_url)
            need(u.scheme == "https" and u.hostname in redirect_hosts and u.port in (None,443) and
                 not u.username and not u.password and not u.fragment and bool(u.path),
                 "DOWNLOAD_REDIRECT_ORIGIN")
            current = next_url
            redirected = True
    need(0 < len(raw) <= limit and (exact_bytes is None or len(raw) == exact_bytes) and
         sha(raw) == expected_sha, "DOWNLOAD_FIXED_BYTES")
    return raw, {**fact(raw), "origin":url, "redirectCount":int(redirected),
                 "finalHost":urllib.parse.urlsplit(current).hostname}

def extract_source(raw, base, p):
    root = p["root"]
    tar = tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz")
    with tar:
        es = tar.getmembers()
        need(len(es)==p["memberCount"] and sum(m.size for m in es) <= 16<<20,
             "SOURCE_TAR_ROSTER_OR_BOUNDS")
        seen = set()
        for m in es:
            name = m.name.rstrip("/") if m.isdir() else m.name
            parts = archive_name(name)
            need(parts[0] == root and name.casefold() not in seen and
                 (m.isdir() or m.isfile()) and 0 <= m.size <= 4<<20, "SOURCE_TAR_MEMBER")
            seen.add(name.casefold())
            out = base.joinpath(*parts)
            if m.isdir():
                out.mkdir(parents=True, exist_ok=True)
                continue
            with tar.extractfile(m) as f:
                b = f.read(m.size + 1)
            need(len(b)==m.size, "SOURCE_TAR_MEMBER_LENGTH")
            write_new(out,b)
    source = base / root
    need(source.is_dir(), "SOURCE_ROOT")
    return source

def tree_facts(source):
    out = {}
    for x in sorted(source.rglob("*")):
        need(not x.is_symlink(), "SOURCE_LINK")
        if x.is_file():
            out[x.relative_to(source).as_posix()] = file_fact(x)
    return out

def verify_fixtures(source,pin):
    fixed=pin["fixedFixtures"]
    need(len(fixed["sourceMembers"])==26 and len(fixed["order"])==10,"FIXED_REGRESSION_ROSTER")
    for path,expected in fixed["sourceMembers"].items():
        b=(source/path).read_bytes()
        verify(b,expected,"FIXED_FIXTURE_BYTES")
        need(blob(b)==expected["gitBlob"],"FIXED_FIXTURE_BLOB")
    return {"fixtureCount":26,"regressionCaseCount":10,"originalBytesPreserved":True,"executed":False}

def run_tool(args, cwd, timeout, label):
    """Silent public receipt: duration omitted; only output lengths, digests and compiler codes."""
    try:
        c = subprocess.run([str(x) for x in args], cwd=cwd, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Hold(label + "_TIMEOUT")
    codes = sorted({x.decode("ascii") for x in re.findall(rb"\b(?:C|D|LNK)[0-9]{4}\b", c.stdout+c.stderr)})[:80]
    return c, {"exit":c.returncode, "stdout":fact(c.stdout), "stderr":fact(c.stderr),"diagnosticCodes":codes}

def lf_lines(b):
    """Lossless LF-separated records. No decoding, checkout, newline transformation or fuzz."""
    parts=b.split(b"\n")
    return [part+b"\n" for part in parts[:-1]] + ([parts[-1]] if parts[-1] else [])

def exact_patch_postimages(raw, originals, expected, evidence):
    """Interpret only the fixed 56-hunk Git unified diff on its five pinned source byte strings.

    No offset search, whitespace ignore, missing-line reconstruction or path expansion.
    Build and verify all postimages in memory before any source file changes.
    """
    need(raw.endswith(b"\n") and b"\r" not in raw,"PATCH_FORMAT_LF")
    lines=lf_lines(raw)
    i=0
    candidates={}
    counts={}
    total_hunks=0
    evidence["bytePatchMethod"]="STRICT_RAW_LF_RECORDS_EXACT_INDEX_NO_FUZZ"
    evidence["plannedPostimages"]={}
    while i<len(lines):
        match=re.fullmatch(rb"diff --git a/([A-Za-z0-9_./-]+) b/([A-Za-z0-9_./-]+)\n",lines[i])
        need(match is not None,"PATCH_FILE_HEADER")
        path=match[1].decode("ascii")
        need(match[1]==match[2] and path in expected and path in originals and path not in candidates,
             "PATCH_PATH_SET")
        archive_name(path)
        need(i+3<len(lines),"PATCH_FILE_HEADER_TRUNCATED")
        index=re.fullmatch(rb"index ([0-9a-f]{7,40})\.\.([0-9a-f]{7,40}) 100644\n",lines[i+1])
        need(index is not None and lines[i+2]==b"--- a/"+match[1]+b"\n" and
             lines[i+3]==b"+++ b/"+match[1]+b"\n","PATCH_INDEX_OR_PATH")
        before=originals[path]
        prior_blob=blob(before)
        evidence["plannedPostimages"][path]={"preimage":fact(before),"preimageGitBlob":prior_blob,
                                              "expectedPostimageSha256":expected[path]}
        need(prior_blob.startswith(index[1].decode("ascii")),"PATCH_PREIMAGE_GIT_INDEX")
        out=lf_lines(before)
        delta=0;count=0;previous_end=0
        i+=4
        while i<len(lines) and lines[i].startswith(b"@@ "):
            h=re.fullmatch(rb"@@ -([1-9][0-9]*)(?:,([0-9]+))? \+([1-9][0-9]*)(?:,([0-9]+))? @@[^\n]*\n",lines[i])
            need(h is not None,"PATCH_HUNK_HEADER")
            old_start=int(h[1]); nold=int(h[2] or b"1")
            new_start=int(h[3]); nnew=int(h[4] or b"1")
            need(nold>0 and nnew>0 and new_start==old_start+delta, "PATCH_HUNK_POSITION")
            pos=old_start-1+delta
            need(pos>=previous_end and pos+nold<=len(out), "PATCH_HUNK_RANGE")
            i+=1
            a=[];b=[]
            while len(a)<nold or len(b)<nnew:
                need(i<len(lines),"PATCH_HUNK_TRUNCATED")
                row=lines[i];i+=1
                marker=row[:1]
                need(marker in (b" ",b"-",b"+") and row.endswith(b"\n"),"PATCH_HUNK_RECORD")
                if marker in (b" ",b"-"): a.append(row[1:])
                if marker in (b" ",b"+"): b.append(row[1:])
                need(len(a)<=nold and len(b)<=nnew,"PATCH_HUNK_COUNT")
            need(out[pos:pos+nold]==a,"PATCH_HUNK_CONTEXT_BYTES")
            out[pos:pos+nold]=b
            delta+=nnew-nold;previous_end=pos+nnew
            count+=1;total_hunks+=1
        need(count>0,"PATCH_FILE_NO_HUNKS")
        candidate=b"".join(out)
        got=fact(candidate);post_blob=blob(candidate)
        evidence["plannedPostimages"][path].update(
            {"candidate":got,"candidateGitBlob":post_blob,"hunks":count,
             "byteMatch":got["sha256"]==expected[path],"gitIndexMatch":post_blob.startswith(index[2].decode("ascii"))})
        need(got["sha256"]==expected[path] and post_blob.startswith(index[2].decode("ascii")),
             "PATCH_STRICT_POSTIMAGE")
        candidates[path]=candidate;counts[path]=count
    evidence["hunksByPath"]=counts; evidence["verifiedHunks"]=total_hunks
    need(set(candidates)==set(expected)==set(originals) and total_hunks==56,
         "PATCH_COMPLETE_HUNK_AND_FILE_SET")
    return candidates

def apply_once(source, pin, result):
    patch = HERE / pin["proposal"]["localPath"]
    raw = patch.read_bytes()
    verify(raw,pin["proposal"],"FINAL_PATCH_BYTES")
    need(blob(raw) == PATCH_BLOB, "FINAL_PATCH_BLOB")
    original = tree_facts(source)
    need(len(original)==pin["source"]["regularFileCount"]==104,"SOURCE_REGULAR_FILE_COUNT")
    want=pin["proposal"]["postimagesSha256"]
    result["patch"] = {"proposalHead":PROPOSAL_HEAD,"sha256":PATCH_SHA,"bytes":len(raw),
                       "gitBlob":PATCH_BLOB,"postimages":{},"sourceBeforeFileCount":len(original),
                       "writeStarted":False,"applyCount":0,"gitApplyExecuted":False}
    evidence=result["patch"]
    originals={k:(source/k).read_bytes() for k in want}
    planned=exact_patch_postimages(raw,originals,want,evidence)
    # All five byte-exact candidates must pass before writing to the disposable original tree.
    evidence["writeStarted"]=True
    for k,b in planned.items():
        path=source/k
        need(path.is_file() and not path.is_symlink() and path.read_bytes()==originals[k],
             "PATCH_PREIMAGE_CHANGED_BEFORE_WRITE")
        with path.open("wb") as out:
            out.write(b)
        got=file_fact(path)
        evidence["postimages"][k]=got
        need(got==fact(b),"PATCH_WRITTEN_POSTIMAGE")
    after=tree_facts(source)
    need(set(after)==set(original) and {k for k in original if original[k]!=after[k]}==set(want),
         "PATCH_CHANGED_FILE_SET")
    need(all(after[k]["sha256"]==digest for k,digest in want.items()),"PATCH_POSTIMAGE")
    evidence["applyCount"]=1
    evidence["oldCompatibilityPatchApplied"]=False
    evidence["unmodifiedFileCount"]=len(after)-len(want)
    return after

def extract_flex(raw, base, static, pin):
    base.mkdir()
    seen=set()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        es=z.infolist()
        need(0<len(es)<10000 and sum(e.file_size for e in es)<=pin["maxExtractedBytes"],
             "FLEX_ARCHIVE_BOUNDS")
        for e in es:
            name=static.archive_name(e)
            need(name.casefold() not in seen and e.file_size<=128<<20,"FLEX_MEMBER")
            seen.add(name.casefold())
            path=base.joinpath(*archive_name(name))
            if e.is_dir():
                path.mkdir(parents=True,exist_ok=True)
                continue
            path.parent.mkdir(parents=True,exist_ok=True)
            with z.open(e) as inz,path.open("xb") as out:
                shutil.copyfileobj(inz,out)
            need(path.stat().st_size==e.file_size,"FLEX_MEMBER_LENGTH")
    matches=[p for p in base.rglob("*") if p.is_file() and p.name.lower()=="win_flex.exe"]
    need(len(matches)==1,"FLEX_EXECUTABLE_ROSTER")
    return matches[0]

def machine_any_exe(p):
    with p.open("rb") as f:
        b=f.read(65536)
    need(len(b)>64 and b[:2]==b"MZ","FLEX_PE")
    pe=struct.unpack_from("<I",b,60)[0]
    need(64<=pe<=len(b)-26 and b[pe:pe+4]==b"PE\0\0","FLEX_PE_HEADER")
    machine=struct.unpack_from("<H",b,pe+4)[0]
    flags,magic=struct.unpack_from("<HH",b,pe+22)
    need((machine,magic) in ((0x14c,0x10b),(0x8664,0x20b)) and flags&2 and not flags&0x2000,
         "FLEX_PE_MACHINE")
    return "AMD64" if machine==0x8664 else "I386"

def generate_scanner(source, prior_tree, exe, pin, result):
    inp=source/"src/guc-file.l"
    out=source/"src/guc-file.c"
    need(inp.is_file() and file_fact(inp)==pin["scannerInputFact"],"FLEX_INPUT")
    result["scanner"]={"input":file_fact(inp),"previousOutput":file_fact(out) if out.is_file() else None}
    c,m=run_tool([exe,"--wincompat","--outfile="+str(out),inp],source,90,"FLEX_GENERATE")
    result["scanner"]["generation"]=m
    need(c.returncode==0 and out.is_file() and 0<out.stat().st_size<=4<<20,"FLEX_GENERATION")
    actual=tree_facts(source)
    changed={k for k in set(actual)|set(prior_tree) if actual.get(k)!=prior_tree.get(k)}
    need(changed<= {"src/guc-file.c"},"FLEX_UNEXPECTED_SOURCE_CHANGE")
    result["scanner"]["generated"]=file_fact(out)
    result["scanner"]["args"]=["--wincompat","--outfile=<owned source>/src/guc-file.c","src/guc-file.l"]

def pe_export_names(b):
    # Read the unexecuted PE table, with bounds and AMD64 DLL checks.
    need(len(b)>64 and b[:2]==b"MZ","DLL_PE")
    pe=struct.unpack_from("<I",b,60)[0]
    need(64<=pe<=len(b)-144 and b[pe:pe+4]==b"PE\0\0","DLL_PE_HEADER")
    machine,n=struct.unpack_from("<HH",b,pe+4)
    optional=struct.unpack_from("<H",b,pe+20)[0]
    flags,magic=struct.unpack_from("<HH",b,pe+22)
    need(machine==0x8664 and magic==0x20b and flags&2 and flags&0x2000 and
         0<n<=96 and optional>=120,"DLL_AMD64")
    opt=pe+24; section=opt+optional
    need(section+n*40<=len(b),"DLL_SECTIONS")
    rva=struct.unpack_from("<I",b,opt+112)[0]
    sections=[]
    for i in range(n):
        vsize,va,rsz,rptr=struct.unpack_from("<IIII",b,section+40*i+8)
        sections.append((va,max(vsize,rsz),rptr,rsz))
    def off(r,w):
        for va,span,ptr,rsz in sections:
            if va<=r and r+w<=va+span and r-va+w<=rsz and ptr+r-va+w<=len(b):
                return ptr+r-va
        raise Hold("DLL_PE_RVA")
    e=off(rva,40)
    count=struct.unpack_from("<I",b,e+24)[0]
    names=struct.unpack_from("<I",b,e+32)[0]
    need(0<count<=4096,"DLL_EXPORT_COUNT")
    table=off(names,count*4)
    out=[]
    for i in range(count):
        a=off(struct.unpack_from("<I",b,table+4*i)[0],1)
        end=b.find(b"\0",a,min(a+512,len(b)))
        need(end>a,"DLL_EXPORT_NAME")
        out.append(b[a:end].decode("ascii"))
    need(len(set(out))==count,"DLL_DUPLICATE_EXPORT")
    return sorted(out)

def compile_dll(source, pg, out, pin, static, result):
    r=pin["recipe"]
    cl=static.trusted_tool(os.environ["PV_CL"])
    link=static.trusted_tool(os.environ["PV_LINK"])
    dump=static.trusted_tool(os.environ["PV_DUMPBIN"])
    out.mkdir()
    functions=set()
    for n in r["sources"]:
        s=(source/n).read_bytes()
        functions.update(m.decode("ascii") for m in re.findall(rb"\bPG_FUNCTION_INFO_V1\s*\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)",s))
    need(len(functions)==r["expectedSqlFunctionCount"]==16,"SQL_EXPORT_FUNCTION_COUNT")
    module=(source/"src/uni_api.c").read_bytes()
    need(re.search(rb"\bPG_MODULE_MAGIC(?:_EXT)?\b",module) is not None and
         re.search(rb"\b_PG_init\s*\(",module) is not None,"PG_MODULE_DECLARATIONS")
    exports=sorted({"Pg_magic_func","_PG_init","_PG_fini","clientauth_launcher_main","passcheck_worker_main"}|
                   functions|{"pg_finfo_"+f for f in functions})
    need(len(exports)==r["expectedExportCount"]==37,"DLL_EXPECTED_EXPORT_COUNT")
    definition=out/"pgextwin-exports.def"
    write_new(definition,("LIBRARY pg_tle\nEXPORTS\n"+"".join("    "+x+"\n" for x in exports)).encode("ascii"))
    common=["/nologo","/O2","/MD","/TC","/std:c11"]+["/D"+x for x in r["compilerDefines"]]
    inc=[pg/"include/server/port/win32_msvc",pg/"include/server/port/win32",pg/"include/server",
         pg/"include",source/"include",source]
    rows=[]
    result["compile"]={"standard":"/std:c11","flags":common,"includeRoles":
                       ["sdk-win32-msvc","sdk-win32","sdk-server","sdk-include","source-include","source-root"],
                       "sourceFiles":r["sources"],"objects":rows,"expectedExports":exports,"def":file_fact(definition)}
    objects=[]
    for n in r["sources"]:
        src=source/n
        obj=out/(n.replace("/","_").removesuffix(".c")+".obj")
        c,m=run_tool([cl,*common,*["/I"+str(x) for x in inc],"/c",src,"/Fo"+str(obj)],source,100,"MSVC_COMPILE")
        row={"source":n,"sourceIdentity":file_fact(src),"result":m}
        rows.append(row)
        need(c.returncode==0 and obj.is_file() and 0<obj.stat().st_size<=64<<20,"MSVC_COMPILE_FAILED")
        row["object"]=file_fact(obj)
        objects.append(obj)
    result["allObjectsCompiled"]=len(objects)==7
    dll=out/"pg_tle.dll"
    lib=pg/"lib/postgres.lib"
    c,m=run_tool([link,"/nologo","/DLL","/MACHINE:X64","/OUT:"+str(dll),
                 "/DEF:"+str(definition),*objects,lib],source,120,"MSVC_LINK")
    result["link"]={"result":m,"importLibrary":file_fact(lib),"machine":"X64","objects":len(objects)}
    need(c.returncode==0 and dll.is_file() and 0<dll.stat().st_size<=64<<20,"MSVC_LINK_FAILED")
    result["targetLinkCompleted"]=True
    raw=dll.read_bytes()
    names=pe_export_names(raw)
    result["dll"]={**fact(raw),"machine":"AMD64","exports":names,
                   "exportCount":len(names),"peExportRosterMatches":names==exports}
    need(names==exports,"DLL_PE_EXPORT_ROSTER")
    c,m=run_tool([dump,"/nologo","/exports",dll],source,60,"DLL_DUMPBIN_EXPORT")
    result["dll"]["dumpbinExports"]=m
    tokens=set(re.findall(rb"[A-Za-z_][A-Za-z0-9_@$?]*",c.stdout))
    need(c.returncode==0 and all(x.encode() in tokens for x in exports),"DLL_DUMPBIN_EXPORTS")
    c,m=run_tool([dump,"/nologo","/imports",dll],source,60,"DLL_DUMPBIN_IMPORT")
    result["dll"]["dumpbinImports"]=m
    observed=re.search(rb"(?mi)^\s*postgres\.exe\s*$",c.stdout) is not None
    result["dll"]["postgresImportObserved"]=observed
    need(c.returncode==0 and observed,"DLL_POSTGRES_IMPORT")
    return raw

def json_bytes(q):
    return (json.dumps(q,indent=2,ensure_ascii=True,sort_keys=True)+"\n").encode("utf-8")

def make_zip(members):
    with io.BytesIO() as f:
        with zipfile.ZipFile(f,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for name,raw in sorted(members.items()):
                archive_name(name)
                info=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0))
                info.create_system=3
                info.external_attr=(stat.S_IFREG|0o644)<<16
                info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,raw)
        result=f.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as z:
        need(len(z.infolist())==len(members) and z.testzip() is None and
             all(z.read(n)==b for n,b in members.items()),"PACKAGE_READBACK")
    return result

def package(source, raw, pin, result):
    p=pin["package"]; members={}
    for n,spec in p["unchanged"].items():
        if n.startswith("LICENSES/"):
            name=n.split("/",1)[1]
            data=(HERE/"notices"/name).read_bytes()
            need(blob(data)==p["noticeBlobs"][name],"NOTICE_NOT_FIXED_BLOB")
        elif n=="UPSTREAM-README.md":
            data=(source/"README.md").read_bytes()
        elif n=="share/extension/pg_tle.control":
            s=(source/"pg_tle.control.in").read_bytes()
            data=s.replace(b"EXTVERSION",b"1.5.3").replace(b"EXTNAME",b"pg_tle").replace(b"SCHEMA",b"pgtle")
            data=data.replace(b"\r\n",b"\n")
        elif n.startswith("share/extension/"):
            data=(source/n.split("/")[-1]).read_bytes()
        else:
            need(n in ("LICENSE","NOTICE"),"PACKAGE_UNCHANGED_ENTRY")
            data=(source/n).read_bytes()
        verify(data,spec,"PACKAGE_FIXED_SQL_CONTROL_OR_NOTICE")
        members[n]=data
    need(len([n for n in members if n.endswith(".sql")])==15,"PACKAGE_SQL_ROSTER")
    members["lib/pg_tle.dll"]=raw
    info={"schema":"pgextwin.diagnostic-rebuild-supply/v1","kind":"UNSIGNED_DIAGNOSTIC_BUILD_ONLY",
          "upstream":{"repository":"aws/pg_tle","ref":"v1.5.3","version":"1.5.3","commit":SOURCE_COMMIT},
          "postgresql":{"major":15,"sdkVersion":"15.20","testedVersion":None,"runtimeTested":False,
                        "installation":{"kind":"EDB_SDK_ONLY","release":"15.20-4","sha256":SDK_SHA}},
          "source":{"packagingRepository":REPO,"packagingCommit":os.environ["GITHUB_SHA"],"proposalHead":PROPOSAL_HEAD,
                    "patchSha256":PATCH_SHA,"sourceTarSha256":SOURCE_SHA,"patchPostimages":result["patch"]["postimages"]},
          "workflowRun":{"id":int(os.environ["GITHUB_RUN_ID"]),"attempt":1,"ref":REF},
          "build":{"targetLinkCompleted":True,"dllSha256":sha(raw),"compiler":"MSVC x64 C11",
                   "scanner":result["scanner"],"toolchain":result["toolchain"],"coreContractProved":False,
                   "productAcceptance":False,"formalBindingCount":0}}
    members["PACKAGE-INFO.json"]=json_bytes(info)
    members["PACKAGE-INFO.txt"]=("UNSIGNED DIAGNOSTIC BUILD ONLY\npg_tle 1.5.3 / EDB PG15.20-4 Windows x64\n"
           "Source commit: "+SOURCE_COMMIT+"\nPatch SHA-256: "+PATCH_SHA+
           "\nBuilt but not loaded or tested in PostgreSQL. Not a release or formal acceptance.\n").encode("ascii")
    members["PGEXTWIN-README.md"]=(
           "# Diagnostic build supply only\n\nThis unsigned artifact is intended solely for the separate approved "
           "canary of the selected final-ten proposal. It has not run in PostgreSQL. The exact source, patch, SDK and "
           "toolchain evidence are in PACKAGE-INFO and the separate build receipt. No product or distribution acceptance.\n"
           "Original SQL and license notices are included unchanged.\n").encode("utf-8")
    need(set(members)==set(p["expectedMembers"]) and len(members)==27,"PACKAGE_MEMBER_ROSTER")
    z=make_zip(members)
    name=p["baseName"]; zipname=name+".zip"; spdxname=name+".spdx.json"
    now=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
    spdx={"spdxVersion":"SPDX-2.3","dataLicense":"CC0-1.0","SPDXID":"SPDXRef-DOCUMENT",
          "name":name,"documentNamespace":"https://github.com/"+REPO+"/actions/runs/"+os.environ["GITHUB_RUN_ID"]+"/spdx/"+name,
          "creationInfo":{"created":now,"creators":["Tool: pgextwin-diagnostic-build-only-v1"]},
          "documentDescribes":["SPDXRef-Package"],
          "packages":[{"name":name,"SPDXID":"SPDXRef-Package","versionInfo":"1.5.3-diagnostic-only",
                       "downloadLocation":"NOASSERTION","filesAnalyzed":False,"licenseConcluded":"NOASSERTION",
                       "licenseDeclared":"NOASSERTION","copyrightText":"NOASSERTION",
                       "checksums":[{"algorithm":"SHA256","checksumValue":sha(z)}]},
                      {"name":"aws/pg_tle","SPDXID":"SPDXRef-Upstream","versionInfo":"1.5.3",
                       "downloadLocation":pin["source"]["recordedOrigin"],"filesAnalyzed":False,
                       "licenseConcluded":"NOASSERTION","licenseDeclared":"NOASSERTION","copyrightText":"NOASSERTION",
                       "checksums":[{"algorithm":"SHA256","checksumValue":SOURCE_SHA}]}],
          "relationships":[{"spdxElementId":"SPDXRef-Package","relationshipType":"GENERATED_FROM","relatedSpdxElement":"SPDXRef-Upstream"}]}
    s=json_bytes(spdx)
    sums=("".join(sha(b)+"  "+n+"\n" for n,b in sorted([(zipname,z),(spdxname,s)]))).encode("ascii")
    outer={zipname:z,spdxname:s,"SHA256SUMS.txt":sums}
    result["package"]={"kind":p["kind"],"innerName":zipname,"spdxName":spdxname,
                       "innerMembers":{n:fact(b) for n,b in sorted(members.items())},
                       "outerMembers":{n:fact(b) for n,b in sorted(outer.items())},
                       "innerMemberCount":len(members),"sqlCount":15,"readbackMatched":True,
                       "licenseDeclared":"NOASSERTION","licenseConcluded":"NOASSERTION","official":False}
    return outer

def main():
    result={"status":"HOLD_NOT_RUN","phase":"IDENTITY","scope":SCOPE,
            "sourcePatchApplied":False,"allObjectsCompiled":False,"targetLinkCompleted":False,
            "postgresStarted":False,"targetDllExecuted":False,"actualRegressionRan":False,
            "oldArtifactRead":False,"sdkCoreContractProved":False,"productAcceptance":False,
            "diagnosticSlotsAccepted":0,"formalBindingCount":0,"workspaceRemoved":True,
            "supplyFilesEmitted":False,"runtimeCanaryExecuted":False}
    work=None; pkg=None; code=1; static=None
    try:
        pin_path=HERE/"pin.json"
        pin=json.loads(pin_path.read_bytes())
        result["pin"]=file_fact(pin_path)
        result["approval"]=identity(pin)
        patch=(HERE/pin["proposal"]["localPath"]).read_bytes()
        verify(patch,pin["proposal"],"FINAL_PATCH_BYTES")
        need(blob(patch)==PATCH_BLOB,"FINAL_PATCH_BLOB")
        for n,expected in pin["package"]["noticeBlobs"].items():
            notice=(HERE/"notices"/n).read_bytes()
            need(blob(notice)==expected,"NOTICE_NOT_FIXED_BLOB")
            verify(notice,pin["package"]["unchanged"]["LICENSES/"+n],"NOTICE_BYTES")
        h=HERE/"sdk_static.py"
        need(blob(h.read_bytes())==STATIC_BLOB,"STATIC_HELPER_BLOB")
        spec=importlib.util.spec_from_file_location("fixed_sdk_static",h)
        static=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(static)
        result["phase"]="HOSTED_TOOL_DISCOVERY"
        need(os.environ.get("PV_TOOLCHAIN_READY")=="true","MSVC_ENV_UNAVAILABLE")
        for name in ("CL","LINK","DUMPBIN"):
            static.trusted_tool(os.environ["PV_"+name])
        # No GitHub credentials are needed for the three approved public originals.
        os.environ.pop("GH_TOKEN",None)
        result["phase"]="SOURCE_FIXED_DOWNLOAD"
        temp=Path(os.environ["RUNNER_TEMP"]).resolve(strict=True)
        work=Path(tempfile.mkdtemp(prefix="pg-tle-final-ten-pg15-",dir=temp))
        result["workspaceRemoved"]=False
        result["sourceApprovalAgeSeconds"]=identity(pin)["ageSecondsAtAccess"]
        src,record=download(SOURCE_URL,SOURCE_SHA,161369,exact_bytes=161369)
        result["sourceArchive"]=record
        result["phase"]="SOURCE_EXTRACT_AND_PATCH"
        source=extract_source(src,work,pin["source"])
        result["fixedFixturesBeforePatch"]=verify_fixtures(source,pin)
        after=apply_once(source,pin,result)
        result["fixedFixturesAfterPatch"]=verify_fixtures(source,pin)
        result["sourcePatchApplied"]=True
        result["phase"]="SDK_STATIC_ABI"
        result["sdkApprovalAgeSeconds"]=identity(pin)["ageSecondsAtAccess"]
        pg=static.sdk_inventory(pin,work,result)
        static.static_toolchain_inventory(pin,pg,work,result)
        need(not result["missingHeaderCandidates"] and result["win32MsvcHeaderCount"]>0 and
             result["win32PortHeaderCount"]>0,"SDK_HEADER_INVENTORY")
        result["phase"]="WINFLEX_FIXED_DOWNLOAD"
        result["flexApprovalAgeSeconds"]=identity(pin)["ageSecondsAtAccess"]
        flex=pin["winFlexBison"]
        data,record=download(FLEX_URL,FLEX_SHA,flex["maxArchiveBytes"],redirect_hosts=flex["allowedRedirectHosts"])
        result["winFlexArchive"]=record
        result["phase"]="WINFLEX_GENERATE"
        exe=extract_flex(data,work/"flex",static,flex)
        result["winFlexExecutable"]={"pathWithinArchive":exe.relative_to(work/"flex").as_posix(),
                                    **file_fact(exe),"machine":machine_any_exe(exe)}
        generate_scanner(source,after,exe,flex,result)
        result["fixedFixturesAfterScanner"]=verify_fixtures(source,pin)
        result["phase"]="COMPILE_AND_LINK_ONLY"
        raw=compile_dll(source,pg,work/"build",pin,static,result)
        result["phase"]="PACKAGE_AND_READBACK"
        pkg=package(source,raw,pin,result)
        result["status"]="DIAGNOSTIC_REBUILD_SUPPLY_COMPLETE_RUNTIME_HOLD"
        code=0
    except Exception as error:
        result["status"]="HOLD_BUILD_SUPPLY_INCOMPLETE"
        if isinstance(error,Hold) or (static is not None and isinstance(error,static.Hold)):
            # Only fixed enumerated guard codes are emitted; never exception messages from tool processes.
            candidate=str(error)
            result["reasonCode"]=candidate if re.fullmatch(r"[A-Z0-9_]{1,90}",candidate) else "BUILD_HOLD"
        else:
            result["reasonCode"]="BUILD_SUPPLY_EXCEPTION"
            result["exceptionType"]=type(error).__name__
    finally:
        if work is not None:
            try:
                need(work.parent==Path(os.environ["RUNNER_TEMP"]).resolve() and
                     work.name.startswith("pg-tle-final-ten-pg15-"),"CLEANUP_SCOPE")
                shutil.rmtree(work)
                result["workspaceRemoved"]=not work.exists()
            except Exception:
                result["workspaceRemoved"]=False
        if not result["workspaceRemoved"]:
            result["status"]="HOLD_BUILD_CLEANUP_INCOMPLETE";code=1
        if code==0 and pkg is not None:
            try:
                out=ROOT/"ci-supply"
                out.mkdir()
                for n,b in pkg.items():
                    write_new(out/n,b)
                need({p.name for p in out.iterdir()}==set(pkg) and all((out/n).read_bytes()==b for n,b in pkg.items()),
                     "SUPPLY_DISK_READBACK")
                result["supplyFilesEmitted"]=True
            except Exception:
                result["status"]="HOLD_SUPPLY_OUTPUT_INCOMPLETE";code=1
        out=ROOT/"ci-receipt"/"readback.json"
        write_new(out,json_bytes(result))
        print("pg_tle diagnostic build-only: "+result["status"])
    return code

if __name__=="__main__":
    raise SystemExit(main())
