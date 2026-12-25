#!/usr/bin/env python3
"""Read-only verifier for NOTICE final closure across the 83 NOTICE-priority slots (17 extensions).

Supports two operational modes plus a built-in deterministic self-test:
  1. retained-audit : Audits actual retained release ZIPs against the #601 input lock
                      (17 baseline manifests, 17 selected manifests, 33 fixed delta sources)
                      and optional repository-side license supplements. Proves how many of the
                      83 slots close in-memory reference NOTICE slices from actual files and
                      enumerates exact missing inputs per slot. Never claims final production
                      closure (0/83 HOLD).
  2. final-closure  : Production gate verifier for newly built final Windows package ZIPs.
                      Requires every required unchanged NOTICE member and every selected delta
                      member byte-bound to the fixed historical reference (or exact retained
                      bytes), plus matching checksum and linked SPDX. Component proof only;
                      actual final-producer provenance remains separately required.
  3. --self-test    : Runs built-in unit tests covering positive closure and negative rejections
                      (missing, altered, unplanned, case-collision, final-closure pass/fail).

No network access, no external dependencies, no mutations to any input files.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import stat
import sys
import tempfile
import zipfile
from urllib.parse import urlparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def desc_bytes(data: bytes) -> dict[str, Any]:
    return {"bytes": len(data), "sha256": sha256_bytes(data)}


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise ValueError(msg)


SPEC_BLOB = "ddd2f75085f6338da845fb239c7d4ff25d1bc645"
REFERENCE_BLOB = "0d65d671c5b47fa5ab29070c1202458485863f4b"
SPEC_FACT = {"bytes":53995,"sha256":"3e2f30c7fb0d9fc896aff8c9117688943ab00cdca3a28419d2d06f09eb1d0734"}
REFERENCE_FACT = {"bytes":257537,"sha256":"acfdce6cc28123143956310d32495b66578a08202168941410dcd2e1657ea5e5"}
MAX_ARCHIVE = 512 * 1024 * 1024
MAX_EXPANDED = 1024 * 1024 * 1024
MAX_MEMBERS = 32768
SHA = re.compile(r"[0-9a-fA-F]{64}\Z")


def parse_json_bytes(data: bytes) -> Any:
    def pairs(xs):
        out = {}
        for key, value in xs:
            require(key not in out, "DUPLICATE_JSON_KEY")
            out[key] = value
        return out
    def nonfinite(_):
        raise ValueError("NONFINITE_JSON_VALUE")
    return json.loads(data.decode("utf-8-sig"), object_pairs_hook=pairs, parse_constant=nonfinite)


def member_path(name):
    require(isinstance(name,str) and name and not name.startswith("/") and "\\" not in name
            and not any(c in name for c in '\0:*?"<>|')
            and all(ord(c)>=32 and ord(c)!=127 for c in name)
            and all(seg not in ("",".","..") and not seg.endswith((" ",".")) for seg in name.split("/")),
            "UNSAFE_ZIP_MEMBER_PATH")
    return name.casefold()


def ensure_safe_member_names(names: list[str]) -> None:
    keys = [member_path(n) for n in names]
    require(len(keys) == len(set(keys)), "DUPLICATE_OR_CASE_COLLIDING_ZIP_MEMBER")


def read_zip_entries(raw: bytes) -> dict[str, bytes]:
    require(0 < len(raw) <= MAX_ARCHIVE, "BOUNDED_ZIP_ARCHIVE")
    with zipfile.ZipFile(io.BytesIO(raw)) as zf:
        info = zf.infolist()
        require(0 < len(info) <= MAX_MEMBERS and sum(x.file_size for x in info) <= MAX_EXPANDED,
                "BOUNDED_ZIP_MEMBERS")
        names={}; files={}
        for e in info:
            is_dir=e.is_dir()
            n=e.filename[:-1] if is_dir else e.filename
            k=member_path(n)
            require(k not in names,"DUPLICATE_OR_CASE_COLLIDING_ZIP_MEMBER")
            names[k]=is_dir
            kind=stat.S_IFMT((e.external_attr>>16)&0xffff)
            require(not e.flag_bits&1 and (kind in (0,stat.S_IFDIR) if is_dir else kind in (0,stat.S_IFREG)),
                    "UNSUPPORTED_ZIP_MEMBER")
            if is_dir:
                require(e.file_size==0 and e.CRC==0,"INVALID_DIRECTORY_MEMBER")
            else:
                files[n]=e
        for k in names:
            parts=k.split("/")
            require(all(names.get("/".join(parts[:i]),True) for i in range(1,len(parts))),
                    "ZIP_FILE_DIRECTORY_COLLISION")
        return {n:zf.read(e) for n,e in files.items()}  # CRC checked by read


def reviewed_reference(spec, spec_raw, reference_raw, fixture_reference):
    fixture=fixture_reference is not None
    if fixture:
        # Internal self-test only. CLI cannot select a fixture and fixture
        # outputs never claim any actual final or production status.
        refs=fixture_reference
    else:
        require(isinstance(spec_raw,bytes) and git_blob_sha1(spec_raw)==SPEC_BLOB
                and desc_bytes(spec_raw)==SPEC_FACT and parse_json_bytes(spec_raw)==spec,"EXACT_601_INPUT_LOCK_REQUIRED")
        require(isinstance(reference_raw,bytes) and git_blob_sha1(reference_raw)==REFERENCE_BLOB and desc_bytes(reference_raw)==REFERENCE_FACT,
                "EXACT_617_RETAINED_REFERENCE_REQUIRED")
        refs=parse_json_bytes(reference_raw)
    groups=spec["groups"]
    keys=[]; source_keys=[]
    for g in groups:
        e=g["extension"]
        require(isinstance(e,str) and re.fullmatch(r"[a-z0-9_]+",e) is not None,"INVALID_EXTENSION_KEY")
        require(all(type(pg) is int for pg in g["majors"]),"INVALID_MAJOR_KEY")
        keys.extend(f"{e}|{pg}" for pg in g["majors"])
        for source in g["sources"]:
            source_keys.append((e,source["destination"].replace("/","__")))
    require(len({g["extension"] for g in groups})==len(groups) and len(set(keys))==len(keys)
            and len(set(source_keys))==len(source_keys),"DUPLICATE_SPEC_GROUP_SLOT_OR_SOURCE")
    if not fixture:
        require(spec["schema"]=="pgextwin.preformal.notice-delta-rehearsal-input/v1"
                and len(groups)==17 and len(keys)==83 and len(source_keys)==33,"EXACT_83_SLOT_SCOPE")
    index={r["slot"]:r for r in refs}
    require(len(index)==len(refs)==len(keys) and set(index)==set(keys),"EXACT_REFERENCE_SLOT_SET")
    return index,fixture


def pinned_supplement(raw, expected):
    return (isinstance(expected,dict) and desc_bytes(raw)=={"bytes":expected["bytes"],"sha256":expected["sha256"]}
            and git_blob_sha1(raw)==expected["gitBlob"])


def verify_checksum_and_spdx(sha_raw, sbom_raw, zip_hash, zip_name, ext, pg, manifest, members):
    # The existing package SBOM validator requires an SPDX document root
    # describing the final ZIP, with SHA256 binding. Do not substitute size
    # or nonempty content. A locally renamed transport filename is allowed.
    sha_ok=False
    try:
        text=sha_raw.decode("utf-8-sig").strip()
        m=re.fullmatch(r"([0-9A-Fa-f]{64})(?:[ \t]+\*?([A-Za-z0-9_.+-]+\.zip))?",text)
        if not m or m.group(1).lower()!=zip_hash:
            return {"sha256SidecarOk":False,"sbomSidecarLinked":False}
        sha_ok=m.group(2) in (None,zip_name)
        doc=parse_json_bytes(sbom_raw)
        pkginfo=parse_json_bytes(members["PACKAGE-INFO.json"])
        upstream={**manifest["upstream"],**manifest["upstream"].get("perPostgresql",{}).get(str(pg),{})}
        expected_version=str(upstream["version"])
        # Existing package-info.schema.json requires this Windows x64 target
        # and a string upstream version. Equal notices/checksum cannot turn
        # a different target or a noncanonical version into this package slot.
        require(pkginfo["package"]["name"]==ext and pkginfo["package"]["platform"]=="windows"
                and pkginfo["package"]["architecture"]=="x64"
                and type(pkginfo["postgresql"]["major"]) is int and pkginfo["postgresql"]["major"]==pg
                and type(pkginfo["upstream"]["version"]) is str and pkginfo["upstream"]["version"]==expected_version
                and pkginfo["upstream"]["commit"]==upstream["commit"],
                "PACKAGE_INFO_SLOT_VERSION_MISMATCH")
        require(doc["spdxVersion"]=="SPDX-2.3" and doc["dataLicense"]=="CC0-1.0"
                and doc["SPDXID"]=="SPDXRef-DOCUMENT" and bool(urlparse(doc["documentNamespace"]).scheme)
                and isinstance(doc["creationInfo"]["creators"],list)
                and "Tool: syft-1.54.1" in doc["creationInfo"]["creators"],"SPDX_DOCUMENT_IDENTITY")
        require(isinstance(doc["packages"],list) and isinstance(doc.get("documentDescribes",[]),list)
                and isinstance(doc.get("relationships",[]),list),"SPDX_COLLECTION_TYPES")
        roots=[]
        for p in doc["packages"]:
            if not isinstance(p,dict):continue
            pid=p.get("SPDXID")
            described=pid in doc.get("documentDescribes",[]) or any(
                isinstance(r,dict) and r.get("spdxElementId")=="SPDXRef-DOCUMENT"
                and r.get("relationshipType")=="DESCRIBES" and r.get("relatedSpdxElement")==pid
                for r in doc.get("relationships",[]))
            name=p.get("name")
            if described and isinstance(name,str) and name.startswith(ext+"-") and re.search(r"(?:^|-)pg"+str(pg)+r"(?:[.-]|$)",name):roots.append(p)
        require(len(roots)==1,"SPDX_ROOT_NOT_UNIQUE")
        p=roots[0]; name=p["name"]
        require(isinstance(name,str) and re.fullmatch(r"[A-Za-z0-9_.+-]+",name)
                and name.startswith(ext+"-") and re.search(r"(?:^|-)pg"+str(pg)+r"(?:[.-]|$)",name)
                and isinstance(p["SPDXID"],str) and p["SPDXID"].startswith("SPDXRef-")
                and str(p["versionInfo"])==expected_version and p["supplier"]=="Organization: pgextwin",
                "SPDX_ROOT_SLOT_VERSION_IDENTITY")
        # DESCRIBES resolves a document element ID, not just the selected
        # package's name. No second declaration may reuse the final ZIP root
        # ID, including an unrelated package, file, snippet, or the document.
        root_id=p["SPDXID"]
        declared=doc["packages"][:]
        for field in ("files","snippets"):
            elements=doc.get(field,[])
            require(isinstance(elements,list),"SPDX_COLLECTION_TYPES")
            declared.extend(elements)
        require(root_id!=doc["SPDXID"] and sum(isinstance(e,dict) and e.get("SPDXID")==root_id
                for e in declared)==1,"SPDX_ROOT_ID_NOT_UNIQUE")
        require(m.group(2) is None or m.group(2) in (zip_name,name+".zip"),"CHECKSUM_FILENAME_MISMATCH")
        checks=[x.get("checksumValue") for x in p["checksums"] if isinstance(x,dict) and x.get("algorithm")=="SHA256"]
        require(len(checks)==1 and isinstance(checks[0],str) and SHA.fullmatch(checks[0])
                and checks[0].lower()==zip_hash,"SPDX_SOURCE_ZIP_SHA_MISMATCH")
        return {"sha256SidecarOk":True,"sbomSidecarLinked":True}
    except (ValueError,KeyError,TypeError,AttributeError,IndexError,UnicodeError):
        return {"sha256SidecarOk":sha_ok,"sbomSidecarLinked":False}


def unchanged_proof(members, new_notices, unchanged_names, ref, old_raw):
    """Byte proof, not presence; no actual-final origin inferred.
    Exact old ZIP bytes can verify each unchanged included member; if they
    are not available, an exact pinned deterministic full reference slice
    match still proves identical bytes. Different serialization is HOLD and
    not automatically a product defect.
    """
    if old_raw is not None:
        if desc_bytes(old_raw)!=ref["zip"]["outer"]:
            return {"state":"HOLD_RETAINED_ORIGINAL_IDENTITY_MISMATCH","mismatches":[]}
        old=read_zip_entries(old_raw);supp=ref["actualZipAudit"]["unchangedSupplementedFromRepo"]
        mismatches=[];unproved=[]
        for n in unchanged_names:
            if n not in members:
                if not new_notices[n].get("optional",False):mismatches.append(n)
                continue
            pin=desc_bytes(old[n]) if n in old else ({"bytes":supp[n]["bytes"],"sha256":supp[n]["sha256"]} if n in supp else None)
            if pin is None:unproved.append(n)
            elif desc_bytes(members[n])!=pin:mismatches.append(n)
        state=("HOLD_UNCHANGED_NOTICE_BYTES_DIFFER" if mismatches else
               "HOLD_UNCHANGED_NOTICE_REFERENCE_MISSING" if unproved else
               "MATCH_EXACT_RETAINED_MEMBER_BYTES")
        return {"state":state,"mismatches":mismatches,"unproved":unproved}
    proof=ref["closureProof"]["referenceFullNoticeSliceWithRepoSupplementDescriptor"]
    if proof:
        payload={n:members[n] for n in new_notices if n in members}
        if len(payload)==proof["memberCount"] and desc_bytes(make_deterministic_zip(payload))==proof["slice"]:
            return {"state":"MATCH_EXACT_PINNED_REFERENCE_SLICE_BYTES","mismatches":[]}
    return {"state":"HOLD_REFERENCE_SLICE_MISMATCH_OR_SERIALIZER_DIFFERENCE","mismatches":[]}

def make_deterministic_zip(entries: dict[str, bytes]) -> bytes:
    ensure_safe_member_names(list(entries.keys()))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, content in sorted(entries.items()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, content)
    return buf.getvalue()


def roster_of(entries: dict[str, bytes]) -> dict[str, dict[str, Any]]:
    return {k: desc_bytes(v) for k, v in sorted(entries.items())}


def verify_slice_bytes(zip_bytes: bytes, expected_roster: dict[str, dict[str, Any]]) -> dict[str, bytes]:
    entries = read_zip_entries(zip_bytes)
    require(roster_of(entries) == expected_roster, "slice missing, altered, or unexpected member")
    return entries


def manifest_files_for_pg(manifest: dict[str, Any], pg: int) -> list[dict[str, Any]]:
    pkg = manifest["packaging"]
    return pkg["files"] + pkg.get("perPostgresql", {}).get(str(pg), {}).get("files", [])


def zip_only_notices(files: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    xs = [x for x in files if "zip" in x.get("targets", []) and "install" not in x.get("targets", [])]
    ensure_safe_member_names([x["destination"] for x in xs])
    return {x["destination"]: x for x in xs}


def run_negative_slice_tests(payload: dict[str, bytes]) -> list[str]:
    expected = roster_of(payload)
    first = next(iter(sorted(payload.keys())))
    denied: list[str] = []

    def expect_reject(label: str, fn) -> None:
        try:
            fn()
        except (ValueError, zipfile.BadZipFile):
            denied.append(label)
        else:
            raise ValueError(f"negative case unexpectedly accepted: {label}")

    expect_reject(
        "missing",
        lambda: verify_slice_bytes(
            make_deterministic_zip({k: v for k, v in payload.items() if k != first}),
            expected,
        ),
    )
    expect_reject(
        "altered",
        lambda: verify_slice_bytes(
            make_deterministic_zip({**payload, first: payload[first] + b"\n"}),
            expected,
        ),
    )
    expect_reject(
        "unplanned",
        lambda: verify_slice_bytes(
            make_deterministic_zip({**payload, "UNPLANNED-NOTICE": b"x"}),
            expected,
        ),
    )
    alt_case = first.lower() if first.lower() != first else first.upper()
    expect_reject(
        "case_duplicate",
        lambda: make_deterministic_zip({**payload, alt_case: b"x"}),
    )
    return denied


def verify_all_slots(
    spec: dict[str, Any],
    baseline_dir: Path,
    selected_dir: Path,
    source_dir: Path,
    zip_dir: Path,
    mode: str = "retained-audit",
    release_index: dict[str, Any] | None = None,
    supplement_license_dir: Path | None = None,
    supplement_meta: dict[str, Any] | None = None,
    require_sidecars: bool = False,
    spec_raw: bytes | None = None,
    reference_raw: bytes | None = None,
    retained_zip_dir: Path | None = None,
    fixture_reference: list[dict[str, Any]] | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    require(mode in ("retained-audit", "final-closure"), f"unsupported mode: {mode}")
    reference,fixture=reviewed_reference(spec,spec_raw,reference_raw,fixture_reference)
    watched_files: dict[str, dict[str, Any]] = {}

    def read_watched(path: Path) -> bytes:
        if not fixture:
            for part in (path,*path.parents):
                d=part.lstat()
                require(not stat.S_ISLNK(d.st_mode) and not getattr(d,"st_file_attributes",0)&0x400,"LOCAL_INPUT_REPARSE_OR_SYMLINK")
            require(stat.S_ISREG(path.lstat().st_mode) and path.stat().st_size<=MAX_ARCHIVE,"BOUNDED_LOCAL_INPUT_FILE")
        raw = path.read_bytes()
        fact=desc_bytes(raw)
        require(watched_files.get(str(path),fact)==fact,"INPUT_FILE_CHANGED")
        watched_files[str(path)] = fact
        return raw

    slot_results: list[dict[str, Any]] = []
    per_ext: dict[str, dict[str, Any]] = {}

    total_sources_verified = 0
    total_delta_members = 0
    total_delta_match = 0
    total_delta_absent = 0
    total_delta_diff = 0
    total_unchanged_declared = 0
    total_unchanged_present = 0
    total_unchanged_req_missing_in_zip = 0
    total_unchanged_opt_missing_in_zip = 0
    total_negative_denied = 0

    count_retained_zip_already_closed = 0
    count_ref_full_from_retained_only = 0
    count_ref_full_with_supplement = 0
    count_final_production_closed = 0  # This tool never proves same-build production provenance.
    count_final_component_closed = 0
    count_zips_present_and_crc_ok = 0
    count_retained_identity_matched = 0

    for group in spec["groups"]:
        ext = group["extension"]
        base_path = baseline_dir / f"{ext}.json"
        sel_path = selected_dir / f"{ext}.json"
        base_raw = read_watched(base_path)
        sel_raw = read_watched(sel_path)

        require(
            sha256_bytes(base_raw) == group["baselineManifestSha256"],
            f"{ext}: baseline manifest SHA-256 mismatch",
        )
        require(
            git_blob_sha1(sel_raw) == group["manifestBlob"],
            f"{ext}: selected manifest Git blob mismatch",
        )

        old_man = parse_json_bytes(base_raw)
        new_man = parse_json_bytes(sel_raw)
        require(
            old_man["upstream"] == new_man["upstream"]
            and old_man["postgresql"] == new_man["postgresql"],
            f"{ext}: upstream or postgresql section drift",
        )
        require(
            new_man.get("license", {}).get("verifyAgainstUpstream") is True,
            f"{ext}: license.verifyAgainstUpstream must remain true",
        )

        # Verify all pinned delta source files for this extension
        src_bytes: dict[str, bytes] = {}
        for s in group["sources"]:
            dest = s["destination"]
            safe_name = f"{ext}__{dest.replace('/', '__')}"
            sp = source_dir / safe_name
            raw_s = read_watched(sp)
            require(
                git_blob_sha1(raw_s) == s["blob"]
                and len(raw_s) == s["bytes"]
                and sha256_bytes(raw_s) == s["sha256"],
                f"{ext}: source byte identity mismatch for {dest}",
            )
            src_bytes[dest] = raw_s
            total_sources_verified += 1

        ext_agg = {
            "slots": 0,
            "zipsCrcVerified": 0,
            "retainedZipAlreadyClosed": 0,
            "referenceFullSliceRetainedOnly": 0,
            "referenceFullSliceWithRepoSupplement": 0,
            "finalProductionZipClosed": 0,
            "finalNoticeComponentMatched": 0,
            "deltaDeclared": 0,
            "deltaMatchInZip": 0,
            "deltaAbsentInZip": 0,
            "deltaDifferentInZip": 0,
            "unchangedDeclared": 0,
            "unchangedRequiredMissingInZip": 0,
            "unchangedSupplementedFromRepo": 0,
        }

        for pg in group["majors"]:
            slot = f"{ext}|{pg}"
            ref=reference[slot]
            ext_agg["slots"] += 1

            old_files = manifest_files_for_pg(old_man, pg)
            new_files = manifest_files_for_pg(new_man, pg)
            require(
                [x for x in old_files if "install" in x.get("targets", [])]
                == [x for x in new_files if "install" in x.get("targets", [])],
                f"{slot}: install declarations changed",
            )

            old_notices = zip_only_notices(old_files)
            new_notices = zip_only_notices(new_files)
            require(set(old_notices) <= set(new_notices), f"{slot}: zip-only notice removed")

            delta_decl = {
                dest: decl
                for dest, decl in new_notices.items()
                if dest not in old_notices or old_notices[dest] != decl
            }
            selected_map = {s["destination"]: s for s in group["sources"] if pg in s["majors"]}
            require(
                set(delta_decl.keys()) == set(selected_map.keys()),
                f"{slot}: declaration delta does not match input-lock sources",
            )

            for dest, s in selected_map.items():
                fdecl = delta_decl[dest]
                require(
                    fdecl["source"] == s["sourceKind"]
                    and fdecl["path"] == s["path"]
                    and fdecl["targets"] == ["zip"],
                    f"{slot}: source/path/targets mismatch for {dest}",
                )
                if s.get("manifestPin"):
                    lic = new_man["license"]
                    lfiles = lic.get("files", []) + lic.get("perPostgresql", {}).get(str(pg), [])
                    matches = [x for x in lfiles if x["repositoryPath"] == s["path"]]
                    require(
                        len(matches) == 1 and matches[0]["sha256"] == s["manifestPin"] == s["sha256"],
                        f"{slot}: license pin mismatch for {dest}",
                    )

            unchanged_names = sorted(set(new_notices.keys()) - set(delta_decl.keys()))
            total_unchanged_declared += len(unchanged_names)
            ext_agg["unchangedDeclared"] += len(unchanged_names)

            # Inspect actual ZIP file for this slot
            zip_path = zip_dir / f"{ext}-pg{pg}.zip"
            missing_inputs: list[str] = []
            zip_meta: dict[str, Any] = {"present": zip_path.exists()}
            zip_usable=False

            if not zip_path.exists():
                missing_inputs.append(f"PACKAGE_ZIP_MISSING: {zip_path.name}")
                members: dict[str, bytes] = {}
            else:
                zip_raw = read_watched(zip_path)
                members = read_zip_entries(zip_raw)
                zip_usable=(mode=="final-closure" or desc_bytes(zip_raw)==ref["zip"]["outer"])
                if mode=="retained-audit" and zip_usable:count_retained_identity_matched += 1
                if not zip_usable:
                    missing_inputs.append("RETAINED_ZIP_IDENTITY_MISMATCH")
                    members={}
                count_zips_present_and_crc_ok += 1
                ext_agg["zipsCrcVerified"] += 1
                zip_meta.update(
                    {
                        "fileName": zip_path.name,
                        "outer": desc_bytes(zip_raw),
                        "crcVerified": True,
                        "totalMemberCount": len(members),
                        "hasPackageInfo": "PACKAGE-INFO.json" in members or "PACKAGE-INFO" in members,
                        "retainedIdentityMatched": (zip_usable if mode=="retained-audit" else None),
                    }
                )
                if mode=="retained-audit" and zip_usable and "retainedRelease" in ref["zip"]:
                    zip_meta["retainedRelease"]=ref["zip"]["retainedRelease"]

            # Compare delta members against actual ZIP members
            delta_payload = {dest: src_bytes[dest] for dest in sorted(selected_map.keys())}
            delta_comparison: dict[str, Any] = {}
            slot_d_match = slot_d_absent = slot_d_diff = 0
            for dest, expected_bytes in delta_payload.items():
                total_delta_members += 1
                ext_agg["deltaDeclared"] += 1
                obs = members.get(dest)
                if obs is None:
                    state = "ABSENT"
                    slot_d_absent += 1
                    total_delta_absent += 1
                    ext_agg["deltaAbsentInZip"] += 1
                    missing_inputs.append(f"DELTA_ABSENT_IN_ZIP: {dest}")
                elif obs == expected_bytes:
                    state = "MATCH"
                    slot_d_match += 1
                    total_delta_match += 1
                    ext_agg["deltaMatchInZip"] += 1
                else:
                    state = "DIFFERENT"
                    slot_d_diff += 1
                    total_delta_diff += 1
                    ext_agg["deltaDifferentInZip"] += 1
                    missing_inputs.append(f"DELTA_DIFFERENT_IN_ZIP: {dest}")
                delta_comparison[dest] = {
                    "state": state,
                    "expected": desc_bytes(expected_bytes),
                    "observed": desc_bytes(obs) if obs is not None else None,
                }

            # Compare unchanged baseline NOTICE members against actual ZIP members
            base_keep: dict[str, bytes] = {}
            req_missing_in_zip: list[str] = []
            opt_missing_in_zip: list[str] = []
            for name in unchanged_names:
                if name in members:
                    base_keep[name] = members[name]
                    total_unchanged_present += 1
                elif new_notices[name].get("optional", False):
                    opt_missing_in_zip.append(name)
                    total_unchanged_opt_missing_in_zip += 1
                else:
                    req_missing_in_zip.append(name)
                    total_unchanged_req_missing_in_zip += 1
                    ext_agg["unchangedRequiredMissingInZip"] += 1
                    missing_inputs.append(f"REQUIRED_UNCHANGED_MISSING_IN_ZIP: {name}")

            # Optional repository-side license supplement for missing required unchanged members
            supplemented_members: dict[str, bytes] = {}
            supplement_provenance: dict[str, Any] = {}
            unresolved_after_supplement: list[str] = []
            for name in req_missing_in_zip:
                decl = new_notices[name]
                if supplement_license_dir is not None and decl.get("source") == "license":
                    cand = supplement_license_dir / ext / decl["path"]
                    if cand.exists():
                        sraw = read_watched(cand)
                        expected=ref["actualZipAudit"]["unchangedSupplementedFromRepo"].get(name)
                        if not pinned_supplement(sraw,expected):
                            unresolved_after_supplement.append(name)
                            missing_inputs.append(f"SUPPLEMENT_REFERENCE_IDENTITY_NOT_PROVED: {name}")
                            continue
                        supplemented_members[name] = sraw
                        ext_agg["unchangedSupplementedFromRepo"] += 1
                        supplement_provenance[name] = expected
                        continue
                unresolved_after_supplement.append(name)

            # 1) Reference full NOTICE slice from retained ZIP + 33 delta sources ONLY
            ref_retained_only_closed = False
            ref_retained_only_desc = None
            if mode=="retained-audit" and zip_usable and not req_missing_in_zip:
                full_payload = {**base_keep, **delta_payload}
                require(
                    set(full_payload.keys()) | set(opt_missing_in_zip) == set(new_notices.keys()),
                    f"{slot}: full reference coverage mismatch",
                )
                s_bytes = make_deterministic_zip(full_payload)
                verify_slice_bytes(s_bytes, roster_of(full_payload))
                require(s_bytes == make_deterministic_zip(full_payload), f"{slot}: nondeterministic slice")
                ref_retained_only_closed = True
                ref_retained_only_desc = {
                    "slice": desc_bytes(s_bytes),
                    "memberCount": len(full_payload),
                }
                count_ref_full_from_retained_only += 1
                ext_agg["referenceFullSliceRetainedOnly"] += 1

            # 2) Reference full NOTICE slice with repository license supplement (closes pglogical 5 slots)
            ref_with_supp_closed = False
            ref_with_supp_desc = None
            if mode=="retained-audit" and zip_usable and not unresolved_after_supplement:
                full_payload_supp = {**base_keep, **supplemented_members, **delta_payload}
                require(
                    set(full_payload_supp.keys()) | set(opt_missing_in_zip) == set(new_notices.keys()),
                    f"{slot}: supplemented full reference coverage mismatch",
                )
                s_bytes_supp = make_deterministic_zip(full_payload_supp)
                verify_slice_bytes(s_bytes_supp, roster_of(full_payload_supp))
                require(
                    s_bytes_supp == make_deterministic_zip(full_payload_supp),
                    f"{slot}: nondeterministic supplemented slice",
                )
                ref_with_supp_closed = True
                ref_with_supp_desc = {
                    "slice": desc_bytes(s_bytes_supp),
                    "memberCount": len(full_payload_supp),
                    "supplementedCount": len(supplemented_members),
                }
                count_ref_full_with_supplement += 1
                ext_agg["referenceFullSliceWithRepoSupplement"] += 1

            # 3) Negative tests (4 per slot = 332 total across 83 slots)
            neg_target = (
                {**base_keep, **supplemented_members, **delta_payload}
                if ref_with_supp_closed
                else delta_payload
            )
            neg_denied = run_negative_slice_tests(neg_target)
            total_negative_denied += len(neg_denied)

            # 4) Did the ZIP itself already contain all required NOTICE + delta bytes?
            zip_self_closed = (
                zip_usable
                and not req_missing_in_zip
                and slot_d_absent == 0
                and slot_d_diff == 0
            )
            if mode=="retained-audit" and zip_self_closed:
                count_retained_zip_already_closed += 1
                ext_agg["retainedZipAlreadyClosed"] += 1

            # 5) Final component check. Require unchanged-byte evidence and
            # linked actual candidate checksum/SPDX even if legacy flag is
            # omitted. Do not promote a component match into actual final
            # producer or formal closure; that existing join is external.
            sidecar_status = None
            unchanged_bytes = None
            component_closed=False
            final_closed=False
            if mode == "final-closure":
                old_raw=None
                if retained_zip_dir is not None:
                    f=retained_zip_dir/f"{ext}-pg{pg}.zip"
                    if f.exists():old_raw=read_watched(f)
                unchanged_bytes=unchanged_proof(members,new_notices,unchanged_names,ref,old_raw) if zip_usable else {"state":"HOLD_NO_PACKAGE","mismatches":[]}
                proof_ok=unchanged_bytes["state"].startswith("MATCH_")
                if not proof_ok:missing_inputs.append(unchanged_bytes["state"])
                sha_sidecar = zip_dir / f"{ext}-pg{pg}.zip.sha256"
                sbom_sidecar = zip_dir / f"{ext}-pg{pg}.spdx.json"
                if not sha_sidecar.exists() or not sbom_sidecar.exists() or not zip_usable:
                    sidecar_status={"sha256SidecarOk":False,"sbomSidecarLinked":False}
                else:
                    sidecar_status=verify_checksum_and_spdx(read_watched(sha_sidecar),read_watched(sbom_sidecar),
                        zip_meta["outer"]["sha256"],zip_path.name,ext,pg,new_man,members)
                if not sidecar_status["sha256SidecarOk"]:missing_inputs.append("CHECKSUM_SIDECAR_MISSING_OR_INVALID")
                if not sidecar_status["sbomSidecarLinked"]:missing_inputs.append("SPDX_SOURCE_ZIP_LINK_MISSING_OR_INVALID")
                zip_self_closed=zip_self_closed and proof_ok
                component_closed=zip_self_closed and all(sidecar_status.values())
                if component_closed:
                    count_final_component_closed += 1
                    ext_agg["finalNoticeComponentMatched"] += 1
                missing_inputs.append("ACTUAL_FINAL_PRODUCER_RECIPE_AND_LICENSE_BINDING_SEPARATE")
            else:
                missing_inputs.extend([
                    "FINAL_BUILT_PRODUCTION_ZIP_PENDING",
                    "FRESH_SBOM_AND_CHECKSUMS_PENDING",
                    "ORDINARY_UPSTREAM_LICENSE_VERIFY_PENDING",
                    "FORMAL_CLEAN_REPO_AND_OWNER_APPROVAL_PENDING",
                ])

            slot_results.append(
                {
                    "slot": slot,
                    "extension": ext,
                    "pgMajor": pg,
                    "mode": mode,
                    "zip": zip_meta,
                    "declarations": {
                        "installCount": len([x for x in new_files if "install" in x.get("targets", [])]),
                        "zipOnlyTotal": len(new_notices),
                        "unchangedCount": len(unchanged_names),
                        "deltaCount": len(delta_decl),
                        "addedDestinations": sorted(n for n in delta_decl if n not in old_notices),
                        "replacedDestinations": sorted(n for n in delta_decl if n in old_notices),
                    },
                    "actualZipAudit": {
                        "unchangedPresentInZip": len(base_keep),
                        "unchangedRequiredMissingInZip": req_missing_in_zip,
                        "unchangedOptionalMissingInZip": opt_missing_in_zip,
                        "unchangedSupplementedFromRepo": supplement_provenance,
                        "deltaMatchCount": slot_d_match,
                        "deltaAbsentCount": slot_d_absent,
                        "deltaDifferentCount": slot_d_diff,
                        "deltaMembers": delta_comparison,
                    },
                    "closureProof": {
                        "zipSelfClosed": zip_self_closed,
                        "referenceFullNoticeSliceRetainedOnly": ref_retained_only_closed,
                        "referenceFullNoticeSliceRetainedOnlyDescriptor": ref_retained_only_desc,
                        "referenceFullNoticeSliceWithRepoSupplement": ref_with_supp_closed,
                        "referenceFullNoticeSliceWithRepoSupplementDescriptor": ref_with_supp_desc,
                        "negativeCasesDenied": neg_denied,
                        "sidecarStatus": sidecar_status,
                        "unchangedByteProof": unchanged_bytes,
                        "finalNoticeComponentMatched": component_closed,
                        "fixtureOnly": fixture,
                        "finalProductionZipClosed": final_closed,
                        "formalBindingCount": 0,
                    },
                    "missingInputs": missing_inputs,
                }
            )

        per_ext[ext] = ext_agg

    # Verify zero input mutation across all read files
    for fpath, expected_desc in watched_files.items():
        require(desc_bytes(Path(fpath).read_bytes()) == expected_desc, f"input file mutated: {fpath}")

    reviewed_total=len(slot_results)
    retained_complete=(count_ref_full_with_supplement==reviewed_total and not fixture)
    status=("FIXTURE_ONLY_NO_ACTUAL_OUTPUT" if fixture else
            ("PASS_83_RETAINED_REFERENCE_AUDIT_FINAL_0_OF_83_HOLD" if retained_complete else "HOLD_RETAINED_REFERENCE_AUDIT_INCOMPLETE")
            if mode=="retained-audit" else
            ("NOTICE_83_COMPONENTS_MATCHED_FINAL_PRODUCER_HOLD" if count_final_component_closed==reviewed_total else "HOLD_FINAL_NOTICE_COMPONENTS_INCOMPLETE"))
    summary = {
        "schema": "pgextwin.notice-83-final-closure-verifier-result/v1",
        "mode": mode,
        "generatedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "governance": {
            "diagnosticSlots": 0 if fixture else 296,
            "repairPendingSlots": 0,
            "formalBindingSlots": 0,
            "noticePrioritySlots": 0 if fixture else 83,
            "fixtureOnly": fixture,
            "finalProductionNoticeClosure": f"{count_final_production_closed}/83",
            "status": status,
        },
        "counts": {
            "extensions": len(spec["groups"]),
            "slotsTotal": len(slot_results),
            "baselineManifestsVerified": len(spec["groups"]),
            "selectedManifestsVerified": len(spec["groups"]),
            "selectedSourceFilesVerified": total_sources_verified,
            "actualZipsPresentAndCrcVerified": count_zips_present_and_crc_ok,
            "retainedOriginalIdentityMatchedSlots": count_retained_identity_matched,
            "zipSelfAlreadyClosedSlots": count_retained_zip_already_closed,
            "referenceFullNoticeSliceRetainedOnlySlots": count_ref_full_from_retained_only,
            "referenceFullNoticeSliceRetainedOnlyMissingSlots": len(slot_results) - count_ref_full_from_retained_only,
            "referenceFullNoticeSliceWithRepoSupplementSlots": count_ref_full_with_supplement,
            "finalProductionZipClosedSlots": count_final_production_closed,
            "finalNoticeComponentMatchedSlots": count_final_component_closed,
            "deltaMembersDeclared": total_delta_members,
            "deltaMembersMatchInZip": total_delta_match,
            "deltaMembersAbsentInZip": total_delta_absent,
            "deltaMembersDifferentInZip": total_delta_diff,
            "unchangedMembersDeclared": total_unchanged_declared,
            "unchangedMembersPresentInZip": total_unchanged_present,
            "unchangedRequiredMembersMissingInZip": total_unchanged_req_missing_in_zip,
            "unchangedOptionalMembersMissingInZip": total_unchanged_opt_missing_in_zip,
            "negativeTestsDenied": total_negative_denied,
            "inputFilesAuditedUnchanged": len(watched_files),
        },
        "perExtension": per_ext,
    }
    return summary, slot_results


def run_self_test() -> dict[str, Any]:
    # Only the internal test can supply a synthetic reference. It cannot
    # emit an actual formal or final-production closure count.
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        base=root/"base";selected=root/"sel";source=root/"src";zips=root/"zips";retained=root/"retained"
        for p in (base,selected,source,zips,retained):p.mkdir()
        delta=b"FIXTURE NOTICE\n"; license=b"FIXTURE LICENSE\n"; optional=b"FIXTURE OPTIONAL\n"
        old={"upstream":{"repository":"fixture/demo","version":"1.0","commit":"a"*40},"postgresql":{"majors":[18]},
             "license":{"verifyAgainstUpstream":True,"files":[]},"packaging":{"files":[
                 {"source":"build","path":"demo.dll","destination":"lib/demo.dll","targets":["install","zip"]},
                 {"source":"license","path":"licenses/LICENSE","destination":"LICENSE","targets":["zip"]},
                 {"source":"license","path":"licenses/OPTIONAL","destination":"OPTIONAL","targets":["zip"],"optional":True}]}}
        new=parse_json_bytes(json.dumps(old).encode());new["packaging"]["files"].append(
            {"source":"license","path":"licenses/NOTICE","destination":"NOTICE","targets":["zip"]})
        new["license"]["files"].append({"repositoryPath":"licenses/NOTICE","sha256":sha256_bytes(delta)})
        old_raw=json.dumps(old).encode();new_raw=json.dumps(new).encode()
        (base/"demo.json").write_bytes(old_raw);(selected/"demo.json").write_bytes(new_raw)
        (source/"demo__NOTICE").write_bytes(delta)
        spec={"groups":[{"extension":"demo","baselineManifestSha256":sha256_bytes(old_raw),"manifestBlob":git_blob_sha1(new_raw),
                         "majors":[18],"sources":[{"destination":"NOTICE","majors":[18],"sourceKind":"license",
                          "path":"licenses/NOTICE","blob":git_blob_sha1(delta),"bytes":len(delta),
                          "sha256":sha256_bytes(delta),"manifestPin":sha256_bytes(delta)}]}]}
        original=make_deterministic_zip({"lib/demo.dll":b"fixture","LICENSE":license,"OPTIONAL":optional})
        name="demo-pg18.zip"
        (zips/name).write_bytes(original);(retained/name).write_bytes(original)
        ref=[{"slot":"demo|18","zip":{"outer":desc_bytes(original)},"actualZipAudit":{"unchangedSupplementedFromRepo":{}},
              "closureProof":{"referenceFullNoticeSliceWithRepoSupplementDescriptor":{"slice":desc_bytes(
                make_deterministic_zip({"LICENSE":license,"OPTIONAL":optional,"NOTICE":delta})),"memberCount":3}}}]
        info={"package":{"name":"demo","platform":"windows","architecture":"x64"},"postgresql":{"major":18},"upstream":{"version":"1.0","commit":"a"*40}}
        good={"lib/demo.dll":b"fixture","LICENSE":license,"OPTIONAL":optional,"NOTICE":delta,"PACKAGE-INFO.json":json.dumps(info).encode()}
        def install(entries,sha_text=None,spdx=None):
            raw=make_deterministic_zip(entries);(zips/name).write_bytes(raw);digest=sha256_bytes(raw)
            doc={"spdxVersion":"SPDX-2.3","dataLicense":"CC0-1.0","SPDXID":"SPDXRef-DOCUMENT",
                 "documentNamespace":"urn:fixture:notice","creationInfo":{"creators":["Tool: syft-1.54.1"]},
                 "documentDescribes":["SPDXRef-fixture"],"packages":[{"SPDXID":"SPDXRef-fixture","name":"demo-pg18",
                    "versionInfo":"1.0","supplier":"Organization: pgextwin","checksums":[{"algorithm":"SHA256","checksumValue":digest}]}]}
            (zips/(name+".sha256")).write_text((digest+"  "+name+"\n") if sha_text is None else sha_text,encoding="utf-8")
            (zips/"demo-pg18.spdx.json").write_text(json.dumps(doc if spdx is None else spdx),encoding="utf-8")
        def check(mode="final-closure",old_dir=None):
            s,r=verify_all_slots(spec,base,selected,source,zips,mode=mode,retained_zip_dir=old_dir,fixture_reference=ref)
            require(s["governance"]["fixtureOnly"] and s["counts"]["finalProductionZipClosedSlots"]==0,"FIXTURE_NOT_ACTUAL")
            return s,r
        old_s,_=check("retained-audit")
        require(old_s["counts"]["referenceFullNoticeSliceWithRepoSupplementSlots"]==1 and old_s["counts"]["negativeTestsDenied"]==4,
                "FIXTURE_RETAINED_REF")
        cases=[]
        def expect(label,yes,old_dir=None):
            s,_=check(old_dir=old_dir)
            require((s["counts"]["finalNoticeComponentMatchedSlots"]==1)==yes,label)
            cases.append(label)
        install(good);expect("complete_checksum_spdx_component",True)
        expect("complete_retained_members_component",True,retained)
        install({**good,"LICENSE":b"altered"});expect("unchanged_member_tamper_slice",False)
        expect("unchanged_member_tamper_exact_retained",False,retained)
        install({k:v for k,v in good.items() if k!="LICENSE"});expect("required_member_missing",False,retained)
        install({k:v for k,v in good.items() if k!="OPTIONAL"});expect("optional_missing_allowed_with_retained",True,retained)
        install({**good,"NOTICE":b"altered"});expect("selected_delta_tamper",False,retained)
        install(good,sha_text="");expect("malformed_empty_checksum",False)
        install(good,sha_text="0"*64+"  demo-pg18.zip\n");expect("bad_checksum_digest",False)
        install(good,sha_text=sha256_bytes(make_deterministic_zip(good))+"  different.zip\n");expect("bad_checksum_filename",False)
        install(good,sha_text=sha256_bytes(make_deterministic_zip(good))+"\n"+"0"*64+"\n");expect("multiple_checksum_records",False)
        install(good,spdx={});expect("unlinked_nonempty_spdx",False)
        install(good,spdx={"spdxVersion":"SPDX-2.3"});expect("spdx_version_only",False)
        for label,change in (
            ("spdx_wrong_root_archive_sha", lambda d:d["packages"][0]["checksums"][0].update(checksumValue="f"*64)),
            ("spdx_root_not_described",lambda d:d.update(documentDescribes=[])),
            ("spdx_wrong_version",lambda d:d["packages"][0].update(versionInfo="wrong")),
            ("spdx_ambiguous_sha256",lambda d:d["packages"][0]["checksums"].append({"algorithm":"SHA256","checksumValue":"f"*64})),
        ):
            install(good);doc=parse_json_bytes((zips/"demo-pg18.spdx.json").read_bytes());change(doc)
            (zips/"demo-pg18.spdx.json").write_text(json.dumps(doc),encoding="utf-8");expect(label,False)
        bad_info={**info,"postgresql":{"major":17}}
        install({**good,"PACKAGE-INFO.json":json.dumps(bad_info).encode()});expect("package_info_wrong_pg",False)
        install(good);(zips/"demo-pg18.spdx.json").write_text('{"spdxVersion":"SPDX-2.3","spdxVersion":"SPDX-2.3"}',encoding="utf-8");expect("duplicate_spdx_json_keys",False)
        install(good);(zips/(name+".sha256")).unlink();expect("sidecar_omission_without_flag",False)
        # Different same-named old file must not be mistaken for the locked original.
        (zips/name).write_bytes(make_deterministic_zip({"lib/demo.dll":b"fixture","LICENSE":b"wrong"}))
        r,_=check("retained-audit");require(r["counts"]["retainedOriginalIdentityMatchedSlots"]==0
            and r["counts"]["referenceFullNoticeSliceWithRepoSupplementSlots"]==0,"RETAINED_IDENTITY_MISMATCH")
        cases.append("retained_wrong_original_refused")
        negative=[]
        def deny(label,fn):
            try:fn()
            except (ValueError,zipfile.BadZipFile):negative.append(label)
            else:raise ValueError("unexpected accepted test "+label)
        deny("arbitrary_spec_without_pin",lambda:reviewed_reference(spec,None,None,None))
        duplicated={"groups":[spec["groups"][0],spec["groups"][0]]}
        deny("duplicate_slot",lambda:reviewed_reference(duplicated,None,None,ref))
        deny("duplicate_json",lambda:parse_json_bytes(b'{"a":1,"a":2}'))
        deny("nonfinite_json",lambda:parse_json_bytes(b'{"a":NaN}'))
        def archive(items):
            b=io.BytesIO()
            with zipfile.ZipFile(b,"w") as z:
                for n,v in items:z.writestr(n,v)
            return b.getvalue()
        deny("unsafe_directory",lambda:read_zip_entries(archive([("../",b""),("LICENSE",license)])))
        deny("directory_file_case_collision",lambda:read_zip_entries(archive([("x/",b""),("X",b"file")])))
        deny("file_directory_prefix_collision",lambda:read_zip_entries(archive([("x",b"file"),("x/LICENSE",license)])))
        require(not pinned_supplement(b"wrong",{"bytes":len(license),"sha256":sha256_bytes(license),"gitBlob":git_blob_sha1(license)}),
                "UNPINNED_SUPPLEMENT")
        cases.append("unverified_supplement_refused")
        # Exercise the actual retained-audit supplement path, not only the
        # pin helper. The fixture reference describes the missing member.
        missing_original=make_deterministic_zip({"lib/demo.dll":b"fixture","OPTIONAL":optional})
        (zips/name).write_bytes(missing_original)
        ref[0]["zip"]["outer"]=desc_bytes(missing_original)
        ref[0]["actualZipAudit"]["unchangedSupplementedFromRepo"]["LICENSE"]={
            **desc_bytes(license),"gitBlob":git_blob_sha1(license),"sourcePath":"fixture/LICENSE","ref":"a"*40}
        supplement=root/"supplement";(supplement/"demo"/"licenses").mkdir(parents=True)
        p=supplement/"demo"/"licenses"/"LICENSE";p.write_bytes(b"wrong")
        r,_=verify_all_slots(spec,base,selected,source,zips,mode="retained-audit",supplement_license_dir=supplement,fixture_reference=ref)
        require(r["counts"]["referenceFullNoticeSliceWithRepoSupplementSlots"]==0,"UNPINNED_SUPPLEMENT_PATH_REFUSED")
        p.write_bytes(license)
        r,_=verify_all_slots(spec,base,selected,source,zips,mode="retained-audit",supplement_license_dir=supplement,fixture_reference=ref)
        require(r["counts"]["referenceFullNoticeSliceWithRepoSupplementSlots"]==1 and r["governance"]["fixtureOnly"],
                "PINNED_SUPPLEMENT_PATH_ACCEPTED_FIXTURE_ONLY")
        cases.extend(["unverified_supplement_path_refused","exact_supplement_path_accepted_fixture_only"])
        require(exit_for("retained-audit","HOLD_RETAINED_REFERENCE_AUDIT_INCOMPLETE")==2
                and exit_for("final-closure","NOTICE_83_COMPONENTS_MATCHED_FINAL_PRODUCER_HOLD")==2
                and exit_for("retained-audit","PASS_83_RETAINED_REFERENCE_AUDIT_FINAL_0_OF_83_HOLD")==0,
                "EXIT_CODES")
        cases.append("machine_exit_hold_not_success")
        return {"selfTest":"PASS","fixtureOnly":True,"componentCases":cases,"negativeCases":negative,"actualFinalProductionClosed":0}


def exit_for(mode,status):
    return 0 if mode=="retained-audit" and status=="PASS_83_RETAINED_REFERENCE_AUDIT_FINAL_0_OF_83_HOLD" else 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run built-in unit tests and exit")
    parser.add_argument("--mode", choices=["retained-audit", "final-closure"], default="retained-audit")
    parser.add_argument("--spec", type=Path, help="Path to input-lock.json")
    parser.add_argument("--baseline-dir", type=Path, help="Directory of baseline <ext>.json manifests")
    parser.add_argument("--selected-dir", type=Path, help="Directory of selected <ext>.json manifests")
    parser.add_argument("--source-dir", type=Path, help="Directory of pinned delta source files")
    parser.add_argument("--zip-dir", type=Path, help="Directory of <ext>-pg<major>.zip package files")
    parser.add_argument("--release-index", type=Path, help="Optional JSON mapping slot to retained release metadata")
    parser.add_argument("--supplement-license-dir", type=Path, help="Optional repo license supplement directory")
    parser.add_argument("--supplement-meta", type=Path, help="Optional JSON with supplement provenance metadata")
    parser.add_argument("--retained-reference-index", type=Path, help="Exact #617 slot-results-83.json (pinned identity)")
    parser.add_argument("--retained-zip-dir", type=Path, help="Optional existing original retained ZIP directory for direct per-member comparison")
    parser.add_argument("--require-sidecars", action="store_true", help="Compatibility flag; sidecars are always required in final-closure mode")
    parser.add_argument("--out-summary", type=Path, help="Write summary JSON to path")
    parser.add_argument("--out-slots", type=Path, help="Write 83-slot detail JSON to path")
    args = parser.parse_args()

    if args.self_test:
        print(json.dumps(run_self_test(), indent=2))
        return 0

    for req_name in ("spec", "baseline_dir", "selected_dir", "source_dir", "zip_dir", "retained_reference_index"):
        if getattr(args, req_name) is None:
            parser.error(f"--{req_name.replace('_', '-')} is required unless --self-test is set")

    spec_raw=args.spec.read_bytes();reference_raw=args.retained_reference_index.read_bytes()
    spec = parse_json_bytes(spec_raw)
    release_index = parse_json_bytes(args.release_index.read_bytes()) if args.release_index else None
    supplement_meta = parse_json_bytes(args.supplement_meta.read_bytes()) if args.supplement_meta else None

    summary, slots = verify_all_slots(
        spec=spec,
        baseline_dir=args.baseline_dir,
        selected_dir=args.selected_dir,
        source_dir=args.source_dir,
        zip_dir=args.zip_dir,
        mode=args.mode,
        release_index=release_index,
        supplement_license_dir=args.supplement_license_dir,
        supplement_meta=supplement_meta,
        require_sidecars=args.require_sidecars,
        spec_raw=spec_raw,reference_raw=reference_raw,retained_zip_dir=args.retained_zip_dir,
    )

    if args.out_summary:
        args.out_summary.parent.mkdir(parents=True, exist_ok=True)
        args.out_summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.out_slots:
        args.out_slots.parent.mkdir(parents=True, exist_ok=True)
        args.out_slots.write_text(json.dumps(slots, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return exit_for(args.mode,summary["governance"]["status"])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError,KeyError,TypeError,AttributeError,StopIteration,OSError,zipfile.BadZipFile,RuntimeError) as e:
        print(json.dumps({"status":"HOLD_NOTICE_VERIFICATION_INPUT","errorType":type(e).__name__,
                          "actualFinalProductionClosed":0,"formalBindingCount":0}))
        sys.exit(2)
