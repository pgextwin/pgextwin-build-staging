#!/usr/bin/env python3
"""Offline read-only rehearsal. No package or SBOM is written, installed or published.
The retained ZIPs are historical inputs, never formal candidates. Only metadata is emitted.
"""
import argparse
import copy
import hashlib
import io
import json
import re
import runpy
import warnings
import zipfile
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

def demand(ok, label):
    if not ok:
        raise ValueError(label)

def sha(b):
    return hashlib.sha256(b).hexdigest()

def desc(b):
    return {"bytes": len(b), "sha256": sha(b)}

def git_blob(b):
    return hashlib.sha1(b"blob " + str(len(b)).encode() + b"\0" + b).hexdigest()

def strict_object(pairs):
    out = {}
    for k, v in pairs:
        demand(k not in out, "duplicate JSON key")
        out[k] = v
    return out

def parse(b):
    return json.loads(b.decode("utf-8-sig") if isinstance(b, bytes) else b,
                      object_pairs_hook=strict_object)

def zip_entries(b, expected):
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        names = z.namelist()
        demand(len(names) == len(set(names)) == len({n.upper() for n in names}), "duplicate ZIP names")
        demand(set(names) == set(expected), "unexpected ZIP member roster")
        demand(z.testzip() is None, "ZIP CRC")
        return {n: z.read(n) for n in names}

def packed(entries):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for n, b in sorted(entries.items()):
            i = zipfile.ZipInfo(n, date_time=(1980,1,1,0,0,0))
            i.compress_type = zipfile.ZIP_DEFLATED
            i.external_attr = 0o644 << 16
            z.writestr(i, b)
    return buf.getvalue()

def check_hash_map(actual, expected):
    demand({k:desc(v) for k,v in actual.items()} == expected, "member bytes/SHA mismatch")

def verify_checksums(outer, checksums_name, expected_names):
    rows = outer[checksums_name].decode("utf-8-sig").splitlines()
    pairs = [re.fullmatch(r"([0-9a-f]{64})  (.+)", r) for r in rows]
    demand(all(pairs) and len(pairs) == len(expected_names), "checksum roster")
    m = {p[2]: p[1] for p in pairs}
    demand(set(m) == set(expected_names) and len(m) == len(pairs), "checksum names")
    demand(all(sha(outer[n]) == h for n,h in m.items()), "checksum bytes")
    return m

def sbom_root(s, name, inner):
    demand(s["spdxVersion"] == "SPDX-2.3" and s["dataLicense"] == "CC0-1.0", "SPDX document identity")
    demand("Tool: syft-1.54.1" in s["creationInfo"]["creators"], "generator")
    stem = name.removesuffix(".zip")
    root = [p for p in s["packages"] if p.get("name") == stem]
    demand(len(root) == 1 and root[0]["versionInfo"] == "2.12.1" and root[0]["supplier"] == "Organization: pgextwin", "SPDX source package")
    h = [c["checksumValue"] for c in root[0]["checksums"] if c["algorithm"] == "SHA256"]
    demand(h == [sha(inner)], "SBOM source package SHA-256 mismatch")
    return root[0]

def held_registry(reg):
    demand(reg["releaseEligible"] is False, "private registry releaseEligible")
    slots = [t for p in reg["packages"] for t in p["targets"]]
    demand(len(reg["packages"]) == 63 and len(slots) == 296, "central dimensions")
    demand(all(t["assetSHA256"] is None for t in slots), "private registry cannot bind rehearsal hashes")

def expand(info, up, pg, tested):
    tok = {"upstreamRepository":up["repository"],"upstreamRef":up["ref"],
           "upstreamCommit":up["commit"],"version":up["version"],
           "pgMajor":str(pg),"pgTested":tested}
    def sub(m):
        demand(m[1] in tok, "unrecognized packageInfo token")
        return tok[m[1]]
    return ("\r\n".join(re.sub(r"\{([^{}]+)\}", sub, s) for s in info) + "\r\n").encode("utf-8")

def require_same_metadata(old, corrected, exact_text, install, notice):
    demand(set(old) == set(corrected), "inner package roster")
    demand({k for k in old if old[k] != corrected[k]} == {"PACKAGE-INFO.txt"}, "unexpected modified content")
    demand(corrected["PACKAGE-INFO.txt"] == exact_text, "mis-rendered text")
    demand(all(corrected[n] == old[n] for n in install + notice + ["PACKAGE-INFO.json"]), "install, notice, or provenance mismatch")

def run(spec, build, catalog, paths):
    expected_private = spec["privateInputs"]
    root = build / "extensions/plpgsql_check"
    registry_path = catalog / "registry/private/central-candidates.json"
    roster_path = build / "metadata/staging-candidate-roster.json"
    schema_path = build / "schema/package-info.schema.json"
    manifest_path = root / "extension.json"
    license_path = root / "licenses/LICENSE"
    notice_path = build / "THIRD-PARTY-NOTICES.md"
    watched = [manifest_path, license_path, notice_path, roster_path, registry_path, schema_path,
               build / "scripts/windows-package.ps1", build / "scripts/validate-sbom.py"] + list(paths.values())
    before = {p:desc(p.read_bytes()) for p in watched}
    old_manifest_bytes = manifest_path.read_bytes()
    old_manifest = parse(old_manifest_bytes)
    demand(git_blob(old_manifest_bytes) == spec["oldManifestBlob"] and sha(old_manifest_bytes) == spec["oldManifestSha256"], "exact manifest preimage")
    demand(old_manifest["upstream"] == spec["source"] and old_manifest["packaging"]["sqlVersion"] == "2.12", "manifest source/SQL version")
    demand(old_manifest["packaging"]["packageInfo"][12] == spec["oldLine"], "exact JSON pointer")
    old_text, new_text = (s.encode() for s in (spec["oldLine"], spec["newLine"]))
    demand(old_manifest_bytes.count(old_text) == 1, "one metadata-only preimage")
    corrected_manifest_bytes = old_manifest_bytes.replace(old_text,new_text,1)
    corrected_manifest = parse(corrected_manifest_bytes)
    intended = copy.deepcopy(old_manifest)
    intended["packaging"]["packageInfo"][12] = spec["newLine"]
    demand(corrected_manifest == intended, "one-field manifest delta")
    demand(old_manifest["license"]["verifyAgainstUpstream"] is True, "license verification retained")
    demand(old_manifest["license"]["files"] == [{"repositoryPath":"licenses/LICENSE","upstreamPath":"LICENSE"}], "license pin retained")
    demand(sha(license_path.read_bytes()) == spec["notice"]["licenseSha256"] and "| plpgsql_check | [LICENSE](extensions/plpgsql_check/licenses/LICENSE) |" in notice_path.read_text(), "license and root notice identity")
    for path,key in [(schema_path,"packageInfoSchemaSha256"),(build/"scripts/windows-package.ps1","windowsPackageSourceSha256"),(build/"scripts/validate-sbom.py","validateSbomSourceSha256"),(registry_path,"registrySha256")]:
        demand(sha(path.read_bytes()) == expected_private[key], "fixed validation/source input " + key)
    schema = parse(schema_path.read_bytes())
    Draft202012Validator.check_schema(schema)
    validate = Draft202012Validator(schema, format_checker=FormatChecker())
    # Use real candidate roster and private registry; never insert scratch hashes.
    registry = parse(registry_path.read_bytes())
    held_registry(registry)
    plist = [x for x in registry["packages"] if x["id"] == "plpgsql_check"]
    demand(len(plist) == 1 and len(plist[0]["targets"]) == 5, "exact five private registry rows")
    targets = {x["pgMajor"]:x for x in plist[0]["targets"]}
    roster = parse(roster_path.read_bytes())
    build_rows = {x["pgMajor"]:x for x in roster["slots"] if x["name"]=="plpgsql_check"}
    demand(set(build_rows) == set(targets) == set(paths) == {15,16,17,18,19}, "five-version inputs")
    draft_roster = copy.deepcopy(roster)
    for r in draft_roster["slots"]:
        if r["name"] == "plpgsql_check":
            demand(r["recipeSHA256"] == spec["oldManifestSha256"], "actual prior recipe hash")
            r["recipeSHA256"] = sha(corrected_manifest_bytes)
    delta = [(a["name"],a["pgMajor"]) for a,b in zip(roster["slots"],draft_roster["slots"]) if a!=b]
    demand(set(delta) == {("plpgsql_check",pg) for pg in paths}, "exact five recipe rows change")
    for a,b in zip(roster["slots"],draft_roster["slots"]):
        demand({k:v for k,v in a.items() if k!="recipeSHA256"} == {k:v for k,v in b.items() if k!="recipeSHA256"}, "no identity/recipe path change")
    install=[x["destination"] for x in old_manifest["packaging"]["files"] if "install" in x["targets"]]
    notices=[x["destination"] for x in old_manifest["packaging"]["files"] if "zip" in x["targets"] and "install" not in x["targets"]]
    demand(set(install)=={"lib/plpgsql_check.dll","share/extension/plpgsql_check--2.12.sql","share/extension/plpgsql_check.control"} and set(notices)=={"LICENSE","UPSTREAM-README.md"}, "install/notice map")
    expected={"PACKAGE-INFO.txt","PACKAGE-INFO.json",*install,*notices}
    rows=[]
    for s in sorted(spec["slots"],key=lambda x:x["pg"]):
        pg=s["pg"]; tested=s["pgVersion"]; checks=[]
        def check(ok,label):
            demand(ok, f"PG{pg}: {label}")
            checks.append(label)
        raw=paths[pg].read_bytes()
        check(desc(raw)=={k:s["supply"][k] for k in ("bytes","sha256")},"historical whole transport pinned")
        outer=zip_entries(raw,s["outerMembers"])
        check_hash_map(outer,s["outerMembers"]);checks.append("outer CRC and three member digests")
        names=(s["innerName"],s["spdxName"])
        verify_checksums(outer,"SHA256SUMS.txt",names);checks.append("two exact old checksums")
        old=zip_entries(outer[names[0]],s["innerMembers"])
        check_hash_map(old,s["innerMembers"]);checks.append("old inner CRC and seven member digests")
        check(set(old)==expected,"manifest-derived seven-member map")
        check(old["LICENSE"]==license_path.read_bytes() and sha(old["UPSTREAM-README.md"])==spec["notice"]["readmeSha256"],"two exact notice bytes")
        meta=parse(old["PACKAGE-INFO.json"])
        check(validate.is_valid(meta),"actual PACKAGE-INFO schema")
        check(meta["upstream"]==spec["source"] and meta["postgresql"]["major"]==pg and meta["postgresql"]["testedVersion"]==tested and meta["package"]=={"name":"plpgsql_check","platform":"windows","architecture":"x64"},"package source/PG/architecture")
        check(meta["workflowRun"]["id"]==s["supply"]["run"] and meta["workflowRun"]["attempt"]==s["supply"]["attempt"] and meta["source"]["packagingCommit"]==s["supply"]["head"] and meta["buildInfrastructure"]["commit"]==s["supply"]["head"],"historical provenance not promoted")
        target=targets[pg]; b=build_rows[pg]
        shared=("pgMajor","postgresqlVersion","source","sourceHost","upstreamVersion","upstreamRef","upstreamCommit","recipeKind")
        check(all(b[k]==target[k] for k in shared) and target["assetSHA256"] is None and target["architecture"]=="x64","eight actual private Build/Catalog fields")
        original_text=expand(old_manifest["packaging"]["packageInfo"],spec["source"],pg,tested)
        corrected_text=expand(corrected_manifest["packaging"]["packageInfo"],spec["source"],pg,tested)
        check(original_text==old["PACKAGE-INFO.txt"],"reference renderer reproduces old exact CRLF")
        check(corrected_text==original_text.replace(old_text,new_text,1) and corrected_text.count(new_text)==1 and old_text not in corrected_text,"renderer one-line label correction")
        current=dict(old);current["PACKAGE-INFO.txt"]=corrected_text
        scratch=packed(current); roundtrip=zip_entries(scratch,expected)
        require_same_metadata(old,roundtrip,corrected_text,install,notices)
        checks.append("roundtrip only PACKAGE-INFO.txt changed")
        check(scratch==packed(current) and sha(scratch)!=sha(outer[names[0]]),"scratch deterministic and distinct old ZIP")
        check(roundtrip["PACKAGE-INFO.json"]==old["PACKAGE-INFO.json"] and validate.is_valid(parse(roundtrip["PACKAGE-INFO.json"])),"JSON/provenance exact retained, schema valid")
        check(all(roundtrip[k]==old[k] for k in install),"three install members exact")
        check(all(roundtrip[k]==old[k] for k in notices),"two notice members exact")
        # Verify the old real SBOM only against its own original; never rewrite it.
        spdx=parse(outer[names[1]])
        root_sbom=sbom_root(spdx,names[0],outer[names[0]])
        files=spdx["files"]
        actual_dll=[f for f in files if f["fileName"]=="lib/plpgsql_check.dll"]
        check(len(actual_dll)==1 and [c["checksumValue"] for c in actual_dll[0]["checksums"] if c["algorithm"]=="SHA256"]==[sha(old["lib/plpgsql_check.dll"])],"old actual SPDX DLL checksum")
        check(all(p.get("licenseConcluded")=="NOASSERTION" and p.get("licenseDeclared")=="NOASSERTION" for p in spdx["packages"]) and root_sbom["licenseConcluded"]=="NOASSERTION" and all(f.get("licenseConcluded")=="NOASSERTION" and f.get("licenseInfoInFiles")==["NOASSERTION"] for f in files) and spdx["dataLicense"]=="CC0-1.0","actual SPDX license fields preserved")
        neg=[]
        def reject(label,func):
            try: func()
            except (ValueError,zipfile.BadZipFile): neg.append(label)
            else: raise ValueError("unexpected accepted negative: "+label)
        reject("old SBOM rejected on scratch ZIP SHA",lambda:sbom_root(spdx,names[0],scratch))
        reject("old SHA256SUMS rejected on scratch ZIP",lambda:verify_checksums({**outer,names[0]:scratch},"SHA256SUMS.txt",names))
        reject("old BSD label is not corrected metadata",lambda:require_same_metadata(old,old,corrected_text,install,notices))
        bad=dict(roundtrip);bad["LICENSE"]=bad["LICENSE"]+b"\n"
        reject("altered license denied",lambda:require_same_metadata(old,bad,corrected_text,install,notices))
        bad2=dict(roundtrip);bad2[install[0]]=bad2[install[0]]+b"\0"
        reject("altered install member denied",lambda:require_same_metadata(old,bad2,corrected_text,install,notices))
        reject("missing license denied", lambda:zip_entries(packed({k:v for k,v in current.items() if k!="LICENSE"}),expected))
        invalid=copy.deepcopy(meta);invalid["license"]="MIT"
        reject("uncontracted JSON license field denied",lambda:demand(validate.is_valid(invalid),"schema additional field"))
        reg_bad=copy.deepcopy(registry); candidate=next(t for p in reg_bad["packages"] if p["id"]=="plpgsql_check" for t in p["targets"] if t["pgMajor"]==pg);candidate["assetSHA256"]=sha(scratch)
        reject("scratch digest denied as private registry asset",lambda:held_registry(reg_bad))
        # Archive duplicate check exercised separately, not written to disk.
        dup=io.BytesIO()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with zipfile.ZipFile(dup,"w") as z:
                for n,v in sorted(current.items()): z.writestr(n,v)
                z.writestr("LICENSE",current["LICENSE"])
        reject("duplicate member denied",lambda:zip_entries(dup.getvalue(),expected))
        rows.append({"pg":pg,"pgVersion":tested,"historicalSupply":s["supply"],
                     "diagnosticPr":s["diagnosticPr"],"diagnosticHead":s["diagnosticHead"],
                     "oldInner":desc(outer[names[0]]),"originalText":desc(original_text),
                     "rehearsalText":desc(corrected_text),"inMemoryScratchZipNotFormalAsset":desc(scratch),
                     "changedMember":"PACKAGE-INFO.txt","unchangedMembers":{k:desc(roundtrip[k]) for k in sorted(expected-{"PACKAGE-INFO.txt"})},
                     "oldSpdx":desc(outer[names[1]]),"oldSbomSourceShaMismatchOnScratch":True,
                     "historicalJsonProvenancePreserved":True,"recipeSha256":sha(corrected_manifest_bytes),
                     "registryAssetSha256":None,"freshSyftOnFinalZip":False,"formalBindingCount":0,
                     "checks":checks,"negativeDenied":neg})
    demand(before=={p:desc(p.read_bytes()) for p in watched},"all input bytes unchanged")
    return {"schema":"pgextwin.plpgsql-check.metadata-rehearsal-receipt/v1",
            "result":"PASS_PRIVATE_IN_MEMORY_METADATA_REHEARSAL_FINAL_BINDING_HOLD",
            "oldManifest":desc(old_manifest_bytes),"rehearsalManifest":desc(corrected_manifest_bytes),
            "manifestDeltaPointer":"/packaging/packageInfo/12",
            "privateRecipeHashRowsChangedInMemory":len(delta),
            "privateRegistryRowsBound":0,"actualOriginalInputsUnchanged":len(watched),
            "rows":rows,"positiveChecks":sum(len(r["checks"]) for r in rows),
            "negativeChecksDenied":sum(len(r["negativeDenied"]) for r in rows),
            "historicalOriginalsVerified":len(rows),"metadataRehearsalPassed":len(rows),
            "installMembersUnchanged":len(rows)*len(install),"noticeMembersUnchanged":len(rows)*len(notices),
            "historicalMetadataJsonUnchanged":len(rows),"finalGeneratedZipCount":0,
            "finalFreshSbomCount":0,"formalBindingCount":0,"privateRegistryReleaseEligible":False,
            "scratchZipWritten":False,"downloaded":False,"runtimeExecuted":False}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument("--spec",type=Path)
    source.add_argument("--spec-json")
    p.add_argument("--build",type=Path,required=True)
    p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--original",action="append",required=True,help="PG=path; one exact ZIP per PG major")
    args=p.parse_args()
    spec=parse(args.spec.read_bytes() if args.spec else args.spec_json)
    paths={}
    for a in args.original:
        k,v=a.split("=",1);pg=int(k);demand(pg not in paths,"duplicate PG input");paths[pg]=Path(v)
    print(json.dumps(run(spec,args.build,args.catalog,paths),indent=2,sort_keys=True))

if __name__ == "__main__":
    main()
