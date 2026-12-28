#!/usr/bin/env python3
"""Read-only exact-byte verifier/producer for build PR #8 candidate packages.
Does not turn branch-run attestations or Actions artifacts into Release inputs.
"""
import argparse
import ast
import base64
import contextlib
import hashlib
import io
import json
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

MAJORS = (15, 16, 17, 18, 19)
EXT = "odbc_fdw"
MEMBERS = {
    "LICENSE", "PACKAGE-INFO.json", "PACKAGE-INFO.txt", "UPSTREAM-README.md",
    "lib/odbc_fdw.dll", "LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION",
    "LICENSES/TDS-FDW-LICENSE", "share/extension/odbc_fdw.control",
    *("share/extension/odbc_fdw--" + s + ".sql" for s in (
        "0.2.0--0.3.0", "0.2.0--0.4.0", "0.3.0--0.4.0", "0.4.0--0.5.0",
        "0.5.0--0.5.1", "0.5.1--0.5.2", "0.5.2")),
}
def need(condition, message):
    if not condition:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()

def blob(raw):
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()

def unique(pairs):
    out = dict(pairs)
    need(len(out) == len(pairs), "duplicate JSON key")
    return out

def read_json(raw):
    return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)

def zip_members(raw):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        names = z.namelist()
        need(len(names) == len(set(names)), "duplicate ZIP member")
        need(z.testzip() is None, "ZIP CRC failure")
        need(all(not n.startswith(("/", "\\")) and ".." not in PurePosixPath(n).parts
                 and "\\" not in n and not n.endswith("/") for n in names), "unexpected ZIP member name")
        return {n:z.read(n) for n in names}

def check_outer(raw, meta):
    need(len(raw) == meta["size"] and "sha256:" + sha(raw) == meta["digest"],
         "outer artifact size/SHA mismatch")
    entries = zip_members(raw)
    need(set(entries) == set(meta["members"]), "outer members mismatch")
    for name, want in meta["members"].items():
        content = entries[name]
        need(len(content) == want["bytes"] and sha(content) == want["sha256"],
             "outer member SHA/size mismatch: " + name)
    return entries

class MemberPath(io.BytesIO):
    """Read-only byte-backed Path interface for existing validate-sbom.py."""
    def __init__(self, name, data):
        super().__init__(data)
        self.name = name
        self.stem = PurePosixPath(name).stem
    def is_file(self):
        return True
    def read_text(self, encoding="utf-8"):
        return self.getvalue().decode(encoding)
    def open(self, mode):
        need(mode == "rb", "validator requested write")
        return io.BytesIO(self.getvalue())

def pinned_tool_sources(manifest, sources):
    for path, expected in manifest["tools"].items():
        need(path in sources and blob(sources[path]) == expected,
             "existing validator Git blob mismatch: " + path)
    return sources

def run_existing_sbom(source, zip_name, zip_raw, sbom_name, sbom_raw, version):
    ns = {"__name__":"candidate_existing_sbom"}
    exec(compile(source, "validate-sbom.py", "exec"), ns)
    member_bytes = {zip_name:zip_raw, sbom_name:sbom_raw}
    ns["Path"] = lambda n: MemberPath(n, member_bytes[n])
    save = sys.argv
    try:
        sys.argv = ["validate-sbom.py", "--zip", zip_name, "--sbom", sbom_name,
                    "--expected-extension", EXT, "--expected-version", version]
        log = io.StringIO()
        with contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
            try:
                ns["main"]()
            except SystemExit as exc:
                raise ValueError("existing SBOM validator rejected: " + log.getvalue()) from exc
        need("SBOM validation passed." in log.getvalue(), "SBOM validator did not pass")
    finally:
        sys.argv = save

def existing_notice_check(source, schema_raw):
    # Reuse exact emit/check functions; schema comes from the same pinned build tree.
    from jsonschema import Draft202012Validator
    schema = read_json(schema_raw)
    Draft202012Validator.check_schema(schema)
    tree = ast.parse(source)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                and node.name in {"emit", "check"}]
    need({node.name for node in selected} == {"emit","check"}, "notice validator not found")
    ns = {"hashlib":hashlib, "validator":Draft202012Validator(schema)}
    exec(compile(ast.Module(body=selected,type_ignores=[]), "receipt.py", "exec"), ns)
    return ns["check"]

def check_subject(bundle, name, digest, manifest):
    stmt = read_json(base64.b64decode(bundle["dsseEnvelope"]["payload"], validate=True))
    need(stmt["_type"] == "https://in-toto.io/Statement/v1" and
         stmt["predicateType"] == "https://slsa.dev/provenance/v1", "candidate provenance type")
    need(stmt["subject"] == [{"name":name,"digest":{"sha256":digest}}], "candidate provenance subject")
    b = stmt["predicate"]["buildDefinition"]
    workflow = b["externalParameters"]["workflow"]
    need(workflow == {"ref":manifest["ref"], "repository":"https://github.com/"+manifest["buildRepository"],
                      "path":manifest["workflow"]}, "candidate branch provenance identity")
    need(b["internalParameters"]["github"]["repository_id"] == str(manifest["buildRepositoryId"]),
         "candidate provenance repository ID")
    need(any(d.get("digest",{}).get("gitCommit") == manifest["buildHead"]
             for d in b["resolvedDependencies"]), "candidate provenance build commit")
    # This is content/identity validation only; does not verify the signature or a release-tag authority.

def verify_slot(manifest, row, package_raw, notice_raw, sources, notice_check):
    pg = row["pgMajor"]
    for meta in (row["package"],row["notice"]):
        need(meta["head"] == manifest["buildHead"] and meta["run"] == manifest["runId"]
             and meta["repoId"] == manifest["buildRepositoryId"], "artifact binding mismatch")
    need(row["package"]["name"] == f"odbc_fdw-pg{pg}-windows-x64" and
         row["notice"]["name"] == f"notice-odbc_fdw-pg{pg}-receipt-1", "slot artifact identity")
    p = check_outer(package_raw,row["package"])
    n = check_outer(notice_raw,row["notice"])
    source = manifest["upstream"]
    stem = f"odbc_fdw-{source['commit']}-pg{pg}-windows-x64"
    zip_name, side_name = stem+".zip", stem+".zip.sha256"
    sbom_name, proof_name = stem+".spdx.json", stem+".slsa.sigstore.json"
    need(set(p)=={zip_name,side_name,sbom_name,proof_name}, "candidate four-file inventory")
    zraw=p[zip_name]; zsha=sha(zraw)
    need(zsha==row["expectedZipSha256"] and p[side_name].decode("ascii").split()==[zsha,zip_name],
         "candidate ZIP/checksum mismatch")
    z=zip_members(zraw)
    need(set(z)==MEMBERS, "inner package inventory mismatch")
    meta=read_json(z["PACKAGE-INFO.json"])
    need(meta["schemaVersion"]==1 and meta["buildMode"]=="normal" and
         meta["package"]=={"name":EXT,"platform":"windows","architecture":"x64"}, "package info identity")
    need(meta["upstream"]=={"repository":source["repository"],"ref":source["commit"],
                            "version":source["version"],"commit":source["commit"]}, "fork source identity")
    need(meta["source"]=={"packagingRepository":manifest["buildRepository"],
                          "packagingCommit":manifest["buildHead"]}, "packaging source identity")
    need(meta["buildInfrastructure"]=={"repository":manifest["buildRepository"],
              "commit":manifest["buildHead"],"workflow":manifest["workflow"]},"build infrastructure identity")
    wr=meta["workflowRun"]
    need(wr["id"]==manifest["runId"] and wr["attempt"]==manifest["attempt"] and
         wr["ref"]==manifest["ref"] and wr["event"]=="workflow_dispatch","candidate run identity")
    pgmeta=meta["postgresql"]
    need(pgmeta["major"]==pg,"package PostgreSQL slot")
    lines=dict(tuple(line.split(":",1)[j].strip() for j in (0,1))
               for line in z["PACKAGE-INFO.txt"].decode("utf-8-sig").splitlines() if ":" in line)
    for label,value in {"Upstream repository":source["repository"],"Upstream ref":source["commit"],
                        "Upstream commit":source["commit"],"Upstream version":source["version"],
                        "SQL default_version":source["sqlVersion"],"PostgreSQL major":str(pg),
                        "PostgreSQL tested":pgmeta["testedVersion"]}.items():
        need(lines.get(label)==value,"PACKAGE-INFO.txt mismatch: "+label)
    need(re.search(r"(?m)^default_version\s*=\s*'"+re.escape(source["sqlVersion"])+r"'\s*$",
         z["share/extension/odbc_fdw.control"].decode("utf-8-sig")), "SQL control version")
    for name, digest in manifest["licenseSha256"].items():
        need(sha(z[name])==digest,"license member mismatch: "+name)
    run_existing_sbom(sources["scripts/validate-sbom.py"],zip_name,zraw,sbom_name,p[sbom_name],source["version"])
    spdx=read_json(p[sbom_name])
    dll_sha=sha(z["lib/odbc_fdw.dll"])
    files=[f for f in spdx["files"] if f["fileName"]=="lib/odbc_fdw.dll"]
    need(len(files)==1 and any(c["algorithm"]=="SHA256" and c["checksumValue"]==dll_sha
                              for c in files[0]["checksums"]),"SPDX native file digest mismatch")
    check_subject(read_json(p[proof_name]),zip_name,zsha,manifest)
    need(set(n)=={"notice-producer-receipt.json","notice-producer-evidence.json"},"NOTICE artifact inventory")
    receipt=read_json(n["notice-producer-receipt.json"])
    evidence=read_json(n["notice-producer-evidence.json"])
    verification=evidence["verification"]
    v={k:verification[k] for k in ("context","upstreamResult","zipSha256","licenseSetSha256")}
    expected={"run":evidence["run"],"recipe":evidence["recipe"],"verification":v,"package":evidence["package"]}
    notice_check(receipt,expected,zraw)
    need(evidence["formalBindingCount"]==0 and evidence["status"]=="CAPTURED_SAME_BUILD_OBSERVATIONS","candidate NOTICE status")
    need(receipt["head"]==manifest["buildHead"] and receipt["runId"]==manifest["runId"]
         and receipt["slot"]==f"odbc_fdw|{pg}" and receipt["artifactId"]==row["package"]["id"]
         and receipt["artifactSha256"]==row["package"]["digest"].split(":",1)[1]
         and receipt["recipeSha256"]==row["expectedRecipeSha256"]
         and receipt["licenseSetSha256"]==row["expectedLicenseSetSha256"],"NOTICE exact artifact/recipe binding")
    facts=evidence["observedRecipeFacts"]
    need(facts["sourceCommit"]==source["commit"] and facts["workflowSha"]==manifest["buildHead"] and
         facts["matrixRow"]["major"]==pg and sha(canonical(facts))==receipt["recipeSha256"],"effective recipe digest")
    member_shas=verification["memberSha256"]
    need(sha(canonical(member_shas))==receipt["licenseSetSha256"],"NOTICE license set digest")
    for name,digest in member_shas.items():
        need(sha(z[name])==digest,"NOTICE observed member mismatch: "+name)
    ll=verification["verifiedLicenseList"]
    need(ll["packagingCommit"]==manifest["buildHead"] and ll["upstreamCommit"]==source["commit"],"NOTICE license list source identity")
    need({i["zipPath"]:i["sha256"] for i in ll["licenses"]}==manifest["licenseSha256"],"NOTICE license list coverage")
    for i in ll["licenses"]:
        need(len(z[i["zipPath"]])==i["size"],"NOTICE license size")
    return {"pgMajor":pg,"sourceCommit":source["commit"],"packageArtifactId":row["package"]["id"],
            "noticeArtifactId":row["notice"]["id"],"candidateAsset":{"assetName":zip_name,"bytes":len(zraw),"sha256":zsha},
            "sidecars":{name:{"bytes":len(p[name]),"sha256":sha(p[name])} for name in (side_name,sbom_name,proof_name)},
            "dllSha256":dll_sha,"innerMembers":len(z),"recipeSha256":receipt["recipeSha256"],
            "licenseSetSha256":receipt["licenseSetSha256"],"releaseAsset":None}

def verify_all(manifest, artifacts, sources):
    need(manifest["candidateOnly"] is True and manifest["formalBindingCount"]==0 and
         manifest["releaseAsset"] is None,"not candidate-only manifest")
    need(tuple(row["pgMajor"] for row in manifest["slots"])==MAJORS,"slot inventory/order")
    expected_ids=[row[k]["id"] for row in manifest["slots"] for k in ("package","notice")]
    need(len(expected_ids)==len(set(expected_ids)) and set(artifacts)==set(expected_ids),"artifact ID inventory")
    sources=pinned_tool_sources(manifest,sources)
    nc=existing_notice_check(sources["scripts/notice-receipt/receipt.py"],sources["scripts/notice-receipt/schema.json"])
    rows=[verify_slot(manifest,row,artifacts[row["package"]["id"]],artifacts[row["notice"]["id"]],sources,nc)
          for row in manifest["slots"]]
    return {"schema":"odbc-fdw-fork-candidate-build-input-v1","candidateOnly":True,
            "buildRepository":manifest["buildRepository"],"buildHead":manifest["buildHead"],
            "runId":manifest["runId"],"upstream":manifest["upstream"],"slots":rows,
            "candidateVerified":len(rows),"formalBindingCount":0,"releaseAsset":None,
            "provenanceSignatureVerified":False,"provenanceRef":manifest["ref"],
            "publicationsPerformed":0}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--manifest",required=True,type=Path)
    p.add_argument("--artifact-dir",required=True,type=Path,help="downloaded Actions outer ZIPs named by exact numeric artifact ID")
    p.add_argument("--build-tree",required=True,type=Path,help="build PR #8 checkout with pinned validators")
    a=p.parse_args()
    m=read_json(a.manifest.read_bytes())
    ids=[row[k]["id"] for row in m["slots"] for k in ("package","notice")]
    artifacts={id:(a.artifact_dir/f"{id}.zip").read_bytes() for id in ids}
    sources={name:(a.build_tree/name).read_bytes() for name in m["tools"]}
    print(json.dumps(verify_all(m,artifacts,sources),sort_keys=True,indent=2))

if __name__=="__main__":
    main()
