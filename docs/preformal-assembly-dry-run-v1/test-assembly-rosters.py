#!/usr/bin/env python3
"""Read-only regression of #596 source assembly slot identity.

Only the explicitly supplied existing private four candidate worktrees are
read through the existing tracked-file reader. Mutations are in-memory copies;
no tree, source, package, Build/Catalog registration, or approval is written.
Public donor exports are optional for the complete source-overlay replay.
"""
import argparse
import copy
import json
from pathlib import Path
import types

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"scripts/verify-private-formal-assembly-dry-run.py"
LOCK=ROOT/"docs/preformal-assembly-dry-run-v1/assembly-source-lock.json"
R="metadata/staging-candidate-roster.json"
C="registry/private/central-candidates.json"
M="metadata/postgresql.json"


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def module(name, data):
    m=types.ModuleType(name)
    exec(compile(data,name,"exec"),m.__dict__)
    return m


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",",":")).encode()


def prepare(m, baseline, baseline_catalog, case):
    build=dict(baseline);catalog=dict(baseline_catalog);after=dict(build)
    roster=json.loads(build[R]);cat=json.loads(catalog[C]);metadata=json.loads(build[M])
    first=roster["slots"][0]
    target_package=next(p for p in cat["packages"] if p["id"]==first["name"])
    target=next(t for t in target_package["targets"] if t["pgMajor"]==first["pgMajor"])
    recipe=first["recipe"]
    manifest=json.loads(build[recipe])

    if case=="wrong_roster_schema":
        roster["schema"]="unrelated.staging-plan/v1"
    elif case=="wrong_private_lane":
        roster["lane"]="NOT_LOCAL_PLAN"
    elif case=="wrong_catalog_schema":
        cat["schema"]="unrelated.central-input/v1"
    elif case=="float_build_major":
        first["pgMajor"]=float(first["pgMajor"])
    elif case=="float_catalog_major":
        target["pgMajor"]=float(target["pgMajor"])
    elif case=="float_both_majors":
        first["pgMajor"]=float(first["pgMajor"])
        target["pgMajor"]=float(target["pgMajor"])
    elif case=="float_manifest_major":
        manifest["postgresql"]["majors"]=[float(major) for major in manifest["postgresql"]["majors"]]
    elif case=="duplicate_manifest_major":
        manifest["postgresql"]["majors"] += manifest["postgresql"]["majors"][:1]
    elif case=="split_duplicate_catalog_package":
        require(len(target_package["targets"])>1,"fixture package must have multiple PG rows")
        duplicate=copy.deepcopy(target_package)
        duplicate["targets"]=[target_package["targets"].pop()]
        cat["packages"].append(duplicate)
    elif case=="empty_extra_catalog_package":
        cat["packages"].append({"id":"fixture-other-empty-package","targets":[]})
    elif case=="wrong_minor_in_both":
        wrong="%d.999" % first["pgMajor"]
        require(wrong!=first["postgresqlVersion"],"fixture version actually differs")
        first["postgresqlVersion"]=wrong
        target["postgresqlVersion"]=wrong
    elif case=="duplicate_metadata_major":
        metadata["postgresql"].append(copy.deepcopy(metadata["postgresql"][-1]))
    elif case=="wrong_metadata_minor_type":
        row=next(t for t in metadata["postgresql"] if t["major"]==first["pgMajor"])
        row["minor"]=float(row["minor"])
    elif case=="nonfinite_catalog_json":
        cat["sourceMatrixSHA256"]=float("inf")
    elif case=="numeric_recipe_kind_everywhere":
        manifest["build"]["distribution"]=7
        for row in roster["slots"]:
            if row["recipe"]==recipe:
                row["recipeKind"]=7
                cp=next(p for p in cat["packages"] if p["id"]==row["name"])
                next(t for t in cp["targets"] if t["pgMajor"]==row["pgMajor"])["recipeKind"]=7
    elif case=="baseline":
        return build,after,catalog
    elif case=="catalog_order_independent":
        cat["packages"].reverse()
        for package in cat["packages"]:
            package["targets"].reverse()
    elif case=="manifest_major_order_independent":
        manifest["postgresql"]["majors"].reverse()
    elif case=="catalog_asset_present":
        target["assetSHA256"]="f"*64
    elif case=="catalog_field_disagrees":
        target["upstreamRef"]="unrelated-fixture-ref"
    elif case=="duplicate_catalog_slot":
        target_package["targets"].append(copy.deepcopy(target))
    elif case=="duplicate_build_slot":
        roster["slots"].append(copy.deepcopy(first))
    elif case=="wrong_manifest_arch":
        manifest["windows"]["architecture"]="arm64"
    elif case=="wrong_manifest_major":
        manifest["postgresql"]["majors"].remove(first["pgMajor"])
    elif case=="incorrect_preimage":
        first["recipeSHA256"]="0"*64
    elif case=="base_dispatch_authorized":
        roster["dispatchAuthorized"]=True
    elif case=="catalog_release_eligible":
        cat["releaseEligible"]=True
    elif case=="duplicate_json_key":
        build[R]=b'{"schema":"wrong",'+encode(roster)[1:]
        after[R]=build[R]
        return build,after,catalog
    else:
        raise AssertionError("unknown fixture case")

    # Only overlay manifest is changed for these fixtures. The original
    # locked manifest bytes and original recipe digests remain untouched.
    if case in ("float_manifest_major","duplicate_manifest_major","manifest_major_order_independent",
                "numeric_recipe_kind_everywhere","wrong_manifest_arch","wrong_manifest_major"):
        after[recipe]=encode(manifest)
    build[R]=encode(roster);after[R]=build[R]
    build[M]=encode(metadata);after[M]=build[M]
    catalog[C]=encode(cat)
    return build,after,catalog


NEW_CASES={
    "wrong_roster_schema":"BASE_IS_NOT_PRIVATE_PLAN",
    "wrong_private_lane":"BASE_IS_NOT_PRIVATE_PLAN",
    "wrong_catalog_schema":"CATALOG_PRIVATE_SCHEMA",
    "float_build_major":"SLOT_MAJOR_INTEGER",
    "float_catalog_major":"SLOT_MAJOR_INTEGER",
    "float_both_majors":"SLOT_MAJOR_INTEGER",
    "float_manifest_major":"MATERIALIZED_MANIFEST_MAJOR_IDENTITY",
    "duplicate_manifest_major":"MATERIALIZED_MANIFEST_MAJOR_IDENTITY",
    "split_duplicate_catalog_package":"DUPLICATE_OR_INVALID_CATALOG_PACKAGE",
    "empty_extra_catalog_package":"CATALOG_TARGET_LIST",
    "wrong_minor_in_both":"PG_METADATA_SLOT_VERSION_MISMATCH",
    "duplicate_metadata_major":"PG_METADATA_VERSION_IDENTITY",
    "wrong_metadata_minor_type":"PG_METADATA_VERSION_IDENTITY",
    "nonfinite_catalog_json":"NONFINITE_JSON",
    "numeric_recipe_kind_everywhere":"CATALOG_BUILD_PIN_STRING_TYPES",
}
OLD_REJECTIONS={
    "catalog_asset_present":"CATALOG_NOT_UNBOUND",
    "catalog_field_disagrees":"CATALOG_BUILD_PIN_MISMATCH",
    "duplicate_catalog_slot":"DUPLICATE_CATALOG_SLOT",
    "duplicate_build_slot":"BASE_SLOT_CARDINALITY",
    "wrong_manifest_arch":"MATERIALIZED_ARCHITECTURE_MISMATCH",
    "wrong_manifest_major":"MATERIALIZED_MANIFEST_SLOT_MISMATCH",
    "incorrect_preimage":"PRIVATE_ROSTER_PREIMAGE_DRIFT",
    "base_dispatch_authorized":"BASE_IS_NOT_PRIVATE_PLAN",
    "catalog_release_eligible":"CATALOG_ALREADY_RELEASE_ELIGIBLE",
    "duplicate_json_key":"DUPLICATE_JSON_KEY",
}
POSITIVE=("baseline","catalog_order_independent","manifest_major_order_independent")


def verdict(m, baseline, catalog, lock, case, rejection=None):
    args=prepare(m,baseline,catalog,case)
    try:
        _,out=m.validate_rosters(*args,lock)
    except m.Hold as exc:
        require(rejection is not None and str(exc)==rejection,
                f"{case}: unexpected HOLD {exc}")
        return
    require(rejection is None,f"{case}: false static slot-identity acceptance")
    require(out["slotKeys"]==296 and out["extensionKeys"]==63
            and out["buildCatalogFieldComparisons"]==2368
            and out["materializedManifestPinRows"]==296
            and out["formalAssetBindings"]==0,"candidate component summary")


def layer_verdict(m, root, lock, donors):
    r=m.compose(root,lock,donors)
    require(r["status"]=="STATIC_ASSEMBLY_PLAN_PASS_FORMAL_HOLD"
            and r["publicSourceEntriesVerified"]==72
            and r["distinctSelectedSourcePaths"]==67
            and r["privateSharedRunnerGuardsRetained"] is True
            and r["formalEligible"] is False and r["formalBindingCount"]==0
            and r["sourceCatalog"]["slotKeys"]==296
            and r["sourceCatalog"]["buildCatalogFieldComparisons"]==2368
            and r["sourceCatalog"]["refreshedManifestShaRows"]==90,
            "actual source overlay replay")
    return r


def run_tests(m, root, lock, prior=None, donors=None):
    before={n:m.snapshot(root/n) for n in m.REPOS}
    digests={n:m.fingerprint(v) for n,v in before.items()}
    for case in POSITIVE:
        verdict(m,before["build"],before["catalog"],lock,case)
        if prior:
            verdict(prior,before["build"],before["catalog"],lock,case)
    for case,code in NEW_CASES.items():
        verdict(m,before["build"],before["catalog"],lock,case,code)
        if prior:
            verdict(prior,before["build"],before["catalog"],lock,case)
    for case,code in OLD_REJECTIONS.items():
        verdict(m,before["build"],before["catalog"],lock,case,code)
        if prior:
            verdict(prior,before["build"],before["catalog"],lock,case,code)
    layers=0
    if donors is not None:
        now=layer_verdict(m,root,lock,donors)
        layers=1
        if prior:
            previous=layer_verdict(prior,root,lock,donors)
            require(now==previous,"full overlay non-regression summary")
    after={n:m.fingerprint(m.snapshot(root/n)) for n in m.REPOS}
    require(after==digests,"four worktrees unchanged")
    return {"newlyRejected":len(NEW_CASES),"priorFalseAccepted":len(NEW_CASES) if prior else None,
            "priorNegativeRegression":len(OLD_REJECTIONS),"normalRosterCases":len(POSITIVE),
            "newChecksPassed":len(NEW_CASES)+len(OLD_REJECTIONS)+len(POSITIVE)+layers+1,
            "priorReproductionAndRegressions":len(NEW_CASES)+len(OLD_REJECTIONS)+len(POSITIVE)+layers if prior else None,
            "trackedCandidateFiles":sum(map(len,before.values())),"fourWorktreesUnchanged":True,
            "exactActualSourceOverlayReplayed":layers==1,"formalBindingCount":0,
            "actualHostAdmissions":0,"actualFinalOutputs":0,"scope":"READ_ONLY_PRIVATE_SOURCE_REHEARSAL"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate-root",type=Path,required=True)
    p.add_argument("--script",type=Path,default=SCRIPT)
    p.add_argument("--lock",type=Path,default=LOCK)
    p.add_argument("--prior-script",type=Path)
    p.add_argument("--layer-source-root",type=Path)
    a=p.parse_args()
    m=module("assembly",a.script.read_bytes())
    lock=json.loads(a.lock.read_bytes())
    prior=module("prior",a.prior_script.read_bytes()) if a.prior_script else None
    donors={(e["pr"],e["path"]):m.read_regular(a.layer_source_root/str(e["pr"]),e["path"])
            for e in lock["sourceEntries"]} if a.layer_source_root else None
    print(json.dumps(run_tests(m,a.candidate_root,lock,prior,donors),sort_keys=True))


if __name__=="__main__":
    main()
