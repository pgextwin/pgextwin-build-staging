#!/usr/bin/env python3
"""Owned, exact external originals for the fifteen remaining #817 BUILD_COMPARE slots.
No source or tool acquisition without the independently issued slot approval.
This file does not dispatch, create approvals, upload originals or finalize packages.
"""
import hashlib, importlib.util, pathlib, re, tarfile, urllib.request
BASE=pathlib.Path(__file__).resolve().parent
ROOT=BASE.parents[1]
def mod(path):
    s=importlib.util.spec_from_file_location(path.stem,path)
    m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
n=mod(BASE/"notice-61-inputs.py")
need=n.need
H3_URL="https://github.com/uber/h3/archive/refs/tags/v4.2.0.tar.gz"
H3_DOWNLOAD="https://codeload.github.com/uber/h3/tar.gz/refs/tags/v4.2.0"
H3_SHA="438db46fc2b388785d2a0d8e26aa5509739240a7b50b2510c416778d871a4e11"
H3_LICENSE={"bytes":11357,"sha256":"c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"}
H3_CMAKE={"bytes":29709,"sha256":"aefb0b15ef17c011324dc6da82ec6adefa00af9b3b0092ed139d66723391c1a3"}
# Public fixed v4.2.0 Git tree 2d8a62d5... has these three website links.
# ENABLE_DOCS=OFF in the pinned h3-pg CMake project; never create a symlink.
DOC_LINKS={
    "website/versioned_docs/version-3.x/community":"../../docs/community",
    "website/versioned_docs/version-3.x/comparisons":"../../docs/comparisons",
    "website/versioned_docs/version-3.x/highlights":"../../docs/highlights",
}
# Operational streaming ceilings exceed the public Git tree's 48,316,770
# regular/symlink bytes. They do not assert an observed compressed size.
MAX_ARCHIVE=64*1024*1024
MAX_MEMBERS_BYTES=128*1024*1024
SLOTS=n.MESON_NINJA_SLOTS+n.H3_SLOTS

def approved(root,slot,approval):
    if slot not in SLOTS:return False
    r=n.route(slot,root)
    return (approval.get("slot_key")==slot and approval.get("mode")=="BUILD_COMPARE"
            and approval.get("source_intake_mode")==r["mode"]
            and approval.get("allow_pinned_get") is True
            and approval.get("allow_pinned_source_get") is True
            and approval.get("source_git_url")==r["source_url"]
            and approval.get("source_commit")==r["source_commit"]
            and approval.get("sdk_url")==r["sdk_url"] and approval.get("sdk_sha256")==r["sdk_sha256"]
            and approval.get("private_dispatch_inputs_only") is True
            and approval.get("private_diagnostic_output_only") is True
            and approval.get("no_formal_actions") is True
            and approval.get("no_other_external_get_or_public_output") is True
            and n.extra_approved(approval,slot,root))

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def h3_download(pin,path):
    # Only the exact canonical codeload URL of the reviewed upstream archive.
    # No dynamic redirect, proxy, credentials, unpinned fallback or archive body output.
    need(pin["url"]==H3_URL and pin["downloadUrl"]==H3_DOWNLOAD and pin["sha256"]==H3_SHA
         and pin["repository"]=="uber/h3" and pin["version"]=="4.2.0","EXACT_H3_CORE_DOWNLOAD_PIN")
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
    h=hashlib.sha256();count=0
    with opener.open(urllib.request.Request(H3_DOWNLOAD,headers={"User-Agent":"pgextwin-private-h3-core","Accept":"application/octet-stream"}),timeout=60) as response:
        need(response.status==200,"FIXED_H3_CORE_DOWNLOAD_STATUS")
        size=response.headers.get("Content-Length")
        if size is not None:
            need(re.fullmatch("[0-9]+",size) is not None and 0<int(size)<=MAX_ARCHIVE,"FIXED_H3_CORE_DOWNLOAD_BOUND")
        with path.open("xb") as out:
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                count+=len(chunk);need(count<=MAX_ARCHIVE,"FIXED_H3_CORE_DOWNLOAD_BOUND")
                h.update(chunk);out.write(chunk)
        need(count>0 and (size is None or count==int(size)) and h.hexdigest()==H3_SHA,"FIXED_H3_CORE_ARCHIVE_SHA256")
    return {"origin":H3_DOWNLOAD,"upstreamArchiveUrl":H3_URL,"bytes":count,"sha256":h.hexdigest(),"redirectCount":0}

def safe_rel(parts):
    need(parts and all(t not in (".","..","") and not any(c in t for c in "\\:\x00<>|?*\"")
                       and not t.endswith((" ",".")) and not any(ord(ch)<32 for ch in t)
                       for t in parts),"H3_CORE_ARCHIVE_MEMBER_PATH")
    return "/".join(parts)

def extract_core(archive,out):
    # Manual regular file extraction: never use archive ownership/permissions,
    # links, devices or a path outside the fresh runner-owned root.
    out.mkdir(exist_ok=False);seen={};files=0;total=0;skipped=[]
    with tarfile.open(archive,"r:gz") as tar:
        for member in tar:
            name=member.name.rstrip("/")
            parts=name.split("/")
            need(parts[0]=="h3-4.2.0","EXACT_H3_CORE_ARCHIVE_ROOT")
            if len(parts)==1:
                need(member.isdir(),"H3_CORE_ARCHIVE_ROOT_DIRECTORY");continue
            rel=safe_rel(parts[1:]);lower=rel.casefold()
            need(lower not in seen,"H3_CORE_ARCHIVE_DUPLICATE_MEMBER")
            seen[lower]=rel
            dst=out.joinpath(*parts[1:])
            need(dst.resolve().is_relative_to(out.resolve()),"H3_CORE_ARCHIVE_MEMBER_ROOT")
            if member.issym():
                need(DOC_LINKS.get(rel)==member.linkname,"H3_CORE_ARCHIVE_NONREGULAR_MEMBER")
                skipped.append(rel);continue
            if member.isdir():
                dst.mkdir(parents=True,exist_ok=True);continue
            need(member.isfile() and member.size>=0,"H3_CORE_ARCHIVE_NONREGULAR_MEMBER")
            total+=member.size;need(total<=MAX_MEMBERS_BYTES,"H3_CORE_ARCHIVE_EXTRACT_BOUND")
            dst.parent.mkdir(parents=True,exist_ok=True)
            source=tar.extractfile(member);need(source is not None,"H3_CORE_ARCHIVE_REGULAR_BYTES")
            remaining=member.size
            with source,dst.open("xb") as f:
                while remaining:
                    chunk=source.read(min(remaining,1024*1024));need(bool(chunk),"H3_CORE_ARCHIVE_TRUNCATED_MEMBER")
                    remaining-=len(chunk);f.write(chunk)
                need(not source.read(1),"H3_CORE_ARCHIVE_MEMBER_LENGTH")
            files+=1
    need(n.fact(n.local(out/"LICENSE"))==H3_LICENSE and n.fact(n.local(out/"CMakeLists.txt"))==H3_CMAKE,
         "EXACT_H3_CORE_LICENSE_AND_CMAKE")
    return {"regularFiles":files,"regularBytes":total,"omittedFixedDocSymlinks":sorted(skipped),
            "sourceLicense":H3_LICENSE,"sourceCMake":H3_CMAKE}

def acquire(root,host,work,slot,approval):
    need(approved(root,slot,approval),"EXACT_NOTICE61_EXTERNAL_ACQUISITION_APPROVAL")
    spec,_=n.manifest(root)
    if slot in n.MESON_NINJA_SLOTS:
        directory=work/"notice61-tool-wheels";directory.mkdir(exist_ok=False);records=[]
        for pin in spec["mesonNinjaPins"]:
            p=directory/pin["filename"]
            rec=host.download({**pin,"key":pin["filename"],"kind":"wheel","officialOrigin":pin["url"]},p)
            need(n.fact(n.local(p))=={"bytes":pin["bytes"],"sha256":pin["sha256"]},"EXACT_NOTICE61_TOOL_WHEEL_BYTES")
            records.append({"filename":pin["filename"],"download":rec})
        return {"kind":"meson-ninja-pypi-wheels","ownedRoot":str(directory),"records":records}
    directory=work/"notice61-h3-core";directory.mkdir(exist_ok=False)
    archive=directory/"h3-4.2.0.tar.gz";source=directory/"source"
    download=h3_download(spec["h3CorePin"],archive)
    need(n.fact(n.local(archive))=={"bytes":download["bytes"],"sha256":H3_SHA},"EXACT_H3_CORE_ARCHIVE_BYTES")
    obs=extract_core(archive,source)
    need(n.local(source/"LICENSE")==n.local(root/"build/extensions/h3/licenses/H3-CORE-APACHE-2.0"),"EXACT_PACKAGED_H3_CORE_LICENSE")
    return {"kind":"h3-core-cmake-fetchcontent","ownedRoot":str(directory),"download":download,"extracted":obs}

def finish(root,slot,inputs):
    directory=pathlib.Path(inputs["ownedRoot"])
    if slot in n.MESON_NINJA_SLOTS:
        spec,_=n.manifest(root)
        for pin in spec["mesonNinjaPins"]:
            p=directory/pin["filename"]
            need(n.fact(n.local(p))=={"bytes":pin["bytes"],"sha256":pin["sha256"]},"EXACT_NOTICE61_TOOL_WHEEL_BYTES_AFTER_BUILD")
            p.unlink();need(not p.exists(),"OWNED_NOTICE61_WHEEL_RAW_DELETE")
        obs={"downloads":inputs["records"]}
    else:
        need(slot in n.H3_SLOTS,"EXACT_NOTICE61_EXTERNAL_SLOT")
        p=directory/"h3-4.2.0.tar.gz";f=n.fact(n.local(p))
        need(f=={"bytes":inputs["download"]["bytes"],"sha256":H3_SHA},"EXACT_H3_CORE_ARCHIVE_BYTES_AFTER_BUILD")
        need(n.fact(n.local(directory/"source"/"LICENSE"))==H3_LICENSE,"EXACT_H3_CORE_LICENSE_AFTER_BUILD")
        p.unlink();need(not p.exists(),"OWNED_H3_CORE_RAW_DELETE")
        obs={"download":inputs["download"],"extracted":inputs["extracted"],"sourceLicenseUnchanged":True}
    return {"kind":inputs["kind"],**obs,"originalsDeleted":True,"rawOriginalsUploaded":False,"formalBindingCount":0}
