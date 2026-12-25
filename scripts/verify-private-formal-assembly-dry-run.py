#!/usr/bin/env python3
"""Read-only source assembly rehearsal. Never writes trees, builds, or publishes.
Exports aggregate planning data to stdout; this is not final release admission.
"""
import argparse
import collections
import copy
import hashlib
import json
import pathlib
import re
import subprocess
import sys

LAYERS = (584, 585, 587, 594)
REPOS = ("build", "catalog", "site", "profile")
RUNNER = "scripts/invoke-central-build.ps1"

class Hold(Exception):
    pass

def need(ok, code):
    if not ok:
        raise Hold(code)

def hash_bytes(b):
    return {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
            "blob": hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}

def safe_rel(s):
    p = pathlib.PurePosixPath(s)
    need(isinstance(s,str) and not p.is_absolute() and str(p)==s and "\\" not in s
         and all(x not in ("",".","..",".git") for x in p.parts), "UNSAFE_REHEARSAL_PATH")
    return p

def read_regular(root, path):
    root = root.resolve(strict=True)
    p = root.joinpath(safe_rel(path))
    need(p.is_file() and not p.is_symlink(), "REQUIRED_REGULAR_SOURCE_MISSING")
    need(p.resolve(strict=True).is_relative_to(root), "REHEARSAL_PATH_ESCAPED")
    # No symlink parent in the approved tree.
    need(all(not q.is_symlink() for q in p.parents if q != root.parent and q.is_relative_to(root)),
         "REHEARSAL_PARENT_LINK")
    return p.read_bytes()

def git(repo, *args):
    return subprocess.check_output(["git","--no-optional-locks","--no-replace-objects",
                                    "-C",str(repo),*args],stderr=subprocess.DEVNULL)

def snapshot(root):
    """Tracked/staged paths as they exist in the authorized private worktree.
    Includes its staged source candidate, not just the Git HEAD.
    Untracked artifacts, .git and credentials are never traversed.
    """
    need(root.is_dir(),"REPO_NOT_PROVIDED")
    paths = []
    for entry in git(root,"ls-files","--stage","-z").split(b"\0"):
        if not entry: continue
        meta, rawpath = entry.split(b"\t",1)
        mode, _, stage = meta.split()
        need(mode in (b"100644",b"100755") and stage==b"0","TRACKED_MODE_OR_INDEX_CONFLICT")
        paths.append(rawpath.decode("utf-8"))
    need(len(set(paths))==len(paths),"DUPLICATE_TRACKED_PATH")
    return {path:read_regular(root,path) for path in paths}

def fingerprint(mapping):
    return hashlib.sha256(json.dumps({p:hash_bytes(b) for p,b in mapping.items()},
                         sort_keys=True,separators=(",",":")).encode()).hexdigest()

def apply_anchors(raw, edits):
    result=raw
    for e in edits:
        old,new=e["old"].encode(),e["new"].encode()
        need(old and result.count(old)==1,"SHARED_RUNNER_ANCHOR_ABSENT_OR_AMBIGUOUS")
        result=result.replace(old,new,1)
    for_rev=result
    for e in reversed(edits):
        old,new=e["old"].encode(),e["new"].encode()
        need(new and for_rev.count(new)==1,"SHARED_RUNNER_REVERSE_ANCHOR")
        for_rev=for_rev.replace(new,old,1)
    need(for_rev==raw,"SHARED_RUNNER_REVERSE_NOT_EXACT")
    return result

def exact_slot_major(value):
    need(type(value) is int,"SLOT_MAJOR_INTEGER")
    return value

def slot_key(x):
    need(type(x["name"]) is str and bool(x["name"]),"SLOT_NAME_STRING")
    return x["name"],exact_slot_major(x["pgMajor"])

def read_json_bytes(data):
    def pairs(v):
        d={}
        for k,x in v:
            need(k not in d,"DUPLICATE_JSON_KEY")
            d[k]=x
        return d
    def invalid(_):
        raise Hold("NONFINITE_JSON")
    return json.loads(data,object_pairs_hook=pairs,parse_constant=invalid)

def validate_rosters(original, after, catalog, lock):
    src = read_json_bytes(original["metadata/staging-candidate-roster.json"])
    dst = copy.deepcopy(src)
    cat = read_json_bytes(catalog["registry/private/central-candidates.json"])
    need(src["schema"]=="pgextwin.staging-candidate-plan/v1" and src["lane"]=="LOCAL_PLAN_ONLY"
         and src["dispatchAuthorized"] is False and src["publicationAuthorized"] is False,
         "BASE_IS_NOT_PRIVATE_PLAN")
    need(cat["schema"]=="pgextwin.private-central-input/v1","CATALOG_PRIVATE_SCHEMA")
    need(cat["releaseEligible"] is False,"CATALOG_ALREADY_RELEASE_ELIGIBLE")
    # The existing candidate PG metadata is the version authority for these
    # rows. Equal copies of an incorrect PG minor in Build and Catalog do not
    # establish the same reviewed PG slot. Archive-only rows are not added.
    metadata=read_json_bytes(original["metadata/postgresql.json"])
    need(type(metadata["schemaVersion"]) is int and metadata["schemaVersion"]==1
         and type(metadata["postgresql"]) is list,"PG_METADATA_SCHEMA")
    versions={}
    for target in metadata["postgresql"]:
        major=exact_slot_major(target["major"])
        minor=target["minor"]
        need(major not in versions and type(minor) is str
             and re.fullmatch(str(major)+r"\.[0-9]+",minor) is not None,"PG_METADATA_VERSION_IDENTITY")
        versions[major]=minor
    need(all(int(k) in versions for k in lock["expectedSlotsByMajor"]),"PG_METADATA_SLOT_MISSING")
    oldrows=src["slots"]
    need(type(oldrows) is list,"BASE_SLOT_LIST")
    keys=[slot_key(x) for x in oldrows]
    need(len(keys)==len(set(keys))==lock["expectedCentralSlots"],"BASE_SLOT_CARDINALITY")
    need(len({k[0] for k in keys})==lock["expectedExtensionCount"],"BASE_EXTENSION_CARDINALITY")
    need(collections.Counter(str(v) for _,v in keys)==lock["expectedSlotsByMajor"],"BASE_MAJOR_CARDINALITY")
    cp={}
    package_ids=set()
    need(type(cat["packages"]) is list,"CATALOG_PACKAGE_LIST")
    for package in cat["packages"]:
        name=package["id"]
        need(type(name) is str and bool(name) and name not in package_ids,
             "DUPLICATE_OR_INVALID_CATALOG_PACKAGE")
        package_ids.add(name)
        need(type(package["targets"]) is list and bool(package["targets"]),"CATALOG_TARGET_LIST")
        for a in package["targets"]:
            key=(name,exact_slot_major(a["pgMajor"]))
            need(key not in cp,"DUPLICATE_CATALOG_SLOT")
            cp[key]=a
    need(package_ids=={k[0] for k in keys},"CATALOG_BUILD_PACKAGE_SET_MISMATCH")
    need(set(cp)==set(keys),"CATALOG_BUILD_SLOT_SET_MISMATCH")
    fields=("pgMajor","postgresqlVersion","source","sourceHost","upstreamVersion",
            "upstreamRef","upstreamCommit","recipeKind")
    changed_rows=0
    for old,new in zip(oldrows,dst["slots"]):
        key=slot_key(old)
        cp_row=cp[key]
        need(cp_row["assetSHA256"] is None and cp_row["architecture"]=="x64","CATALOG_NOT_UNBOUND")
        need(all(type(old[k]) is str and bool(old[k]) and type(cp_row[k]) is str
                 for k in fields if k!="pgMajor"),"CATALOG_BUILD_PIN_STRING_TYPES")
        need(all(old[k]==cp_row[k] for k in fields),"CATALOG_BUILD_PIN_MISMATCH")
        need(old["postgresqlVersion"]==versions[key[1]],"PG_METADATA_SLOT_VERSION_MISMATCH")
        path=old["recipe"]
        need(path in original and path in after,"RECIPE_PATH_MISSING")
        need(hash_bytes(original[path])["sha256"]==old["recipeSHA256"],"PRIVATE_ROSTER_PREIMAGE_DRIFT")
        m=read_json_bytes(after[path])
        majors=m["postgresql"]["majors"]
        need(type(majors) is list and all(type(v) is int for v in majors)
             and len(majors)==len(set(majors)),"MATERIALIZED_MANIFEST_MAJOR_IDENTITY")
        need(m["name"]==old["name"] and key[1] in majors,
             "MATERIALIZED_MANIFEST_SLOT_MISMATCH")
        u=m["upstream"]
        v=u.get("perPostgresql",{}).get(str(old["pgMajor"]),u)
        got=(u["repository"],u.get("host","github.com"),v["version"],v["ref"],v["commit"],m["build"]["distribution"])
        expected=tuple(old[k] for k in ("source","sourceHost","upstreamVersion","upstreamRef","upstreamCommit","recipeKind"))
        need(got==expected,"MATERIALIZED_MANIFEST_PIN_MISMATCH")
        need(m["windows"]["architecture"]=="x64","MATERIALIZED_ARCHITECTURE_MISMATCH")
        new["recipeSHA256"]=hash_bytes(after[path])["sha256"]
        changed_rows+=new["recipeSHA256"]!=old["recipeSHA256"]
    # The refreshed roster exists in memory only. It represents manifest bytes,
    # never a proof of the complete effective recipe, runtime, assets or signature.
    return dst,{"slotKeys":len(keys),"extensionKeys":len({k[0] for k in keys}),
                "buildCatalogFieldComparisons":len(keys)*len(fields),
                "materializedManifestPinRows":len(keys),
                "refreshedManifestShaRows":changed_rows,"formalAssetBindings":0}

def compose(root, lock, supplied):
    roots={n:root/n for n in REPOS}
    original={n:snapshot(p) for n,p in roots.items()}
    baseline={n:fingerprint(v) for n,v in original.items()}
    baseline_counts={n:len(v) for n,v in original.items()}
    needle=b"DEPENDENCY_RUNTIME_HOLD"
    license_gate=b"Invoke-PackageLicenseVerification"
    after=dict(original["build"])
    public_runner=git(roots["build"],"show",lock["publicSourceBaseHead"]+":"+RUNNER)
    need(git(roots["build"],"rev-parse","HEAD").decode().strip()==lock["publicSourceBaseHead"],
         "PRIVATE_BUILD_BASE_HEAD_DRIFT")
    need(after[RUNNER].count(needle)==1,"PRIVATE_DEPENDENCY_GUARD_MISSING")
    need(after[RUNNER].count(license_gate)==1,"PRIVATE_LICENSE_GATE_MISSING")
    counts=collections.Counter()
    seen=set()
    try:
        for entry in lock["sourceEntries"]:
            n,p=entry["pr"],entry["path"]
            need(n in LAYERS and (n,p) not in seen,"LAYER_DUPLICATE_OR_UNKNOWN")
            need(not seen or LAYERS.index(n)>=LAYERS.index(previous_n),"LAYER_ORDER")
            previous_n=n;seen.add((n,p))
            need((n,p) in supplied,"PUBLIC_SOURCE_BYTES_NOT_PROVIDED")
            b=supplied[(n,p)]
            need(hash_bytes(b)=={x:entry[x] for x in ("bytes","sha256","blob")},"PUBLIC_SOURCE_IDENTITY")
            prior=entry["expectedPublicPreimage"]
            if entry["mode"]=="exact-anchor-transplant":
                need(p==RUNNER and n in (587,594),"UNDECLARED_SHARED_TRANSPLANT")
                need(hash_bytes(public_runner)==prior,"PUBLIC_RUNNER_PREIMAGE_DRIFT")
                edits=lock["sharedRunnerAnchors"][str(n)]
                public_runner=apply_anchors(public_runner,edits)
                need(public_runner==b,"PUBLIC_RUNNER_POSTIMAGE_DIVERGENCE")
                after[p]=apply_anchors(after[p],edits)
                need(after[p].count(needle)==1 and after[p].count(license_gate)==1,"PRIVATE_GUARD_REMOVED")
            else:
                need(entry["mode"]=="select_exact_public_blob","UNKNOWN_LAYER_MODE")
                actual=hash_bytes(after[p]) if p in after else None
                need(actual==prior,"PRIVATE_OR_PRECEDING_LAYER_PREIMAGE_DRIFT")
                after[p]=b
            counts[str(n)]+=1
        # #593 is a metadata-only correction, not a donor-source transplant.
        c=lock["plpgsqlCheckCorrection"]
        p=c["path"]
        need(hash_bytes(after[p])==c["expectedPublicPreimage"],"PLPGSQL_MANIFEST_PREIMAGE_DRIFT")
        old=after[p]
        m=read_json_bytes(old)
        need(m["packaging"]["packageInfo"][12]==c["oldValue"],"PLPGSQL_EXPECTED_LABEL_NOT_FOUND")
        old_literal=json.dumps(c["oldValue"],ensure_ascii=False).encode()
        new_literal=json.dumps(c["proposedValue"],ensure_ascii=False).encode()
        need(old.count(old_literal)==1,"PLPGSQL_LABEL_AMBIGUOUS")
        proposed=old.replace(old_literal,new_literal,1)
        expected=copy.deepcopy(m)
        expected["packaging"]["packageInfo"][12]=c["proposedValue"]
        need(read_json_bytes(proposed)==expected and proposed.replace(new_literal,old_literal,1)==old,
             "PLPGSQL_CORRECTION_NOT_LABEL_ONLY")
        after[p]=proposed
        # Explicit source/expected license original is not edited here.
        need(after["extensions/plpgsql_check/licenses/LICENSE"]==
             original["build"]["extensions/plpgsql_check/licenses/LICENSE"],"PLPGSQL_ORIGINAL_LICENSE_ALTERED")
        roster, summary=validate_rosters(original["build"],after,original["catalog"],lock)
        changed=set(after)^set(original["build"])
        changed|={p for p in set(after)&set(original["build"]) if after[p]!=original["build"][p]}
        intended={e["path"] for e in lock["sourceEntries"]}|{p}
        need(changed<=intended and len(intended)==67,"UNPLANNED_SOURCE_PATH_CHANGE")
        need(len(seen)==72 and len(supplied)==72,"SOURCE_LAYER_COUNT_MISMATCH")
        need(lock["ownerDecisionQ3c"]["formalApproval"] is False,"FORMAL_APPROVAL_NOT_IN_THIS_REHEARSAL")
        # Do not apply Q3C technical controls or any package/asset changes implicitly.
        need(after["extensions/q3c/extension.json"]==original["build"]["extensions/q3c/extension.json"],
             "Q3C_DESIGN_IMPLICITLY_APPLIED")
        return {"status":"STATIC_ASSEMBLY_PLAN_PASS_FORMAL_HOLD","sourceLayersVerified":dict(counts),
                "publicSourceEntriesVerified":len(seen),"distinctSelectedSourcePaths":len(intended),
                "actualInMemoryChangedPathCount":len(changed),"sourceCatalog":summary,
                "baseTrackedFileCounts":baseline_counts,"privateSharedRunnerGuardsRetained":True,
                "q3cInclusionDecision":lock["ownerDecisionQ3c"]["decision"],
                "q3cCorrespondingSourceImplementationVerified":False,
                "plpgsqlCorrection":"IN_MEMORY_LABEL_ONLY",
                "formalEligible":False,"formalBindingCount":0,"builds":0,"dispatches":0,
                "recomputedManifestRosterIsNotEffectiveRecipe":True,
                "materializedSourceTreeIsInMemoryOnly":True}
    finally:
        # Verify source rollback/abort was a no-op on actual four worktrees.
        current={n:fingerprint(snapshot(p)) for n,p in roots.items()}
        need(current==baseline,"BASE_DRIFT_DURING_REHEARSAL")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate-root",type=pathlib.Path,required=True)
    p.add_argument("--layer-source-root",type=pathlib.Path,required=True,
        help="Private local export of exact public donors, <PR>/<relative path>.")
    p.add_argument("--lock",type=pathlib.Path,required=True)
    a=p.parse_args()
    try:
        lock=read_json_bytes(a.lock.read_bytes())
        need(lock["schema"]=="pgextwin.preformal-read-only-assembly-rehearsal/v1","LOCK_SCHEMA")
        material={(e["pr"],e["path"]):read_regular(a.layer_source_root/str(e["pr"]),e["path"])
                  for e in lock["sourceEntries"]}
        result=compose(a.candidate_root,lock,material)
        result["fourWorktreesUnchanged"]=True
        print(json.dumps(result,sort_keys=True))
    except (Hold,KeyError,ValueError,OSError,subprocess.CalledProcessError) as exc:
        print(json.dumps({"status":"HOLD_NOT_RUN","reason":str(exc) if isinstance(exc,Hold)
                          else type(exc).__name__,"formalBindingCount":0,"dispatches":0}))
        sys.exit(2)

if __name__=="__main__":
    main()
