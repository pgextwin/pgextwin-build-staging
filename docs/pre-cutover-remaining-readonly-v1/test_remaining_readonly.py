#!/usr/bin/env python3
"""Offline test-only input and privacy projection checks; no live GitHub GET."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
from contextlib import redirect_stdout
import zipfile
from unittest.mock import patch
import remaining_readonly as r

def run(manifest, seed_checkout=None, notice=None, rollback=None):
    checks={}
    def check(name,value):
        if name in checks: raise AssertionError("duplicate")
        checks[name]=bool(value)
    check("existing_five_points",len(r.POINTS)==5 and manifest["existingStatus"]["actualInspection"]=="0/1")
    check("pinned_profile_and_license_scope",len(manifest["existingLicensePins"]["catalog-clean-candidate"])==9 and len(manifest["existingLicensePins"]["build-clean-candidate"])==1)
    check("synthetic_credentials_classification",
          "credential_like_literal" in r.classify(b"api_key = '"+b"SYNTHETIC"*3+b"'"))
    check("synthetic_token_marker_classification","credential_like_literal" in r.classify(b"ghp_"+b"Z"*36))
    check("synthetic_private_key_marker_classification","key_material_marker" in r.classify(b"-----BEGIN PRIVATE KEY-----"))
    check("internal_marker_only_is_candidate","internal_only_text_marker" in r.classify(b"INTERNAL ONLY"))
    check("benign_text_and_binary_unconfirmed",r.classify(b"normal documentation")==() and r.classify(b"abc\0def") is None and r.classify(b"\xff") is None)
    check("lfs_pointer_not_counted_as_content",r.classify(b"version https://git-lfs.github.com/spec/v1\n") is None)
    fake={
        "safe.md":("100644","blob","safe"),
        "synthetic-private/.env":("100644","blob","credential"),
        "link.txt":("120000","blob","link"),
        "opaque.bin":("100644","blob","binary"),
        "too-large.txt":("100644","blob","large"),
        "unreadable.md":("100644","blob","bad"),
        "candidate.md":("100644","blob","candidate"),
    }
    raw={"safe":b"ordinary documentation","candidate":b"private memo"}
    calls=[]
    def fake_git(_root,*argv):
        calls.append(argv)
        if argv[-1]=="large": return str(r.MAX_TEXT+1).encode("ascii")
        if argv[-1]=="bad": raise OSError("dummy withheld path")
        return str(len(raw[argv[-1]])).encode("ascii") if argv[1]=="-s" else raw[argv[-1]]
    with patch.object(r,"git",fake_git):
        result=r.summarize_content(Path("not-read"),fake)
    encoded=json.dumps(result)
    check("classification_counts_not_secret_values_paths_snippets",result["textFilesExamined"]==2 and
        result["classificationFileCounts"]["internal_only_text_marker"]==1 and
        "private memo" not in encoded and "candidate.md" not in encoded and ".env" not in encoded)
    check("credential_path_link_binary_never_opened",all(a[-1] not in {"credential","link","binary"} for a in calls))
    check("coverage_budget_and_unreadable_separate",result["notExaminedOrNotText"]["bounded_size_or_budget"]==1 and
        result["notExaminedOrNotText"]["unreadable"]==1 and result["absenceOfSecretsProven"] is False)
    check("no_local_input_not_a_pass",r.local_observation(None,None,"catalog-clean-candidate",manifest,True)["content"] is None)
    with patch.object(r,"git",lambda *_:b"a"*40+b"\n"):
        result=r.local_observation(Path("not-read"),"b"*40,"catalog-clean-candidate",manifest,True)
    check("wrong_head_not_scanned",result["state"]=="HEAD_DIFFERS_NO_CONTENT_READ" and result["content"] is None)
    with patch.object(r,"git",lambda *_:b"a"*40+b"\n"),patch.object(r,"has_promisor",lambda *_:True):
        result=r.local_observation(Path("not-read"),"a"*40,"catalog-clean-candidate",manifest,True)
    check("promisor_checkout_not_scanned",result["state"]=="PARTIAL_OR_UNKNOWN_OBJECT_STORE_NO_BLOB_READ")

    # Fake projected metadata results. No endpoint is called on GitHub.
    g_calls=[]
    def reply(obj,status=200):
        return {"state":"READ" if status==200 else "UNCONFIRMED","http":status,"observation":obj if status==200 else None}
    def query(e,p):
        g_calls.append((e,p))
        if e=="repos/pgextwin/build":
            return reply({"id":1405931353,"nameMatches":True,"defaultIsMain":True})
        if e=="repos/pgextwin/catalog":
            return reply({"id":0,"nameMatches":False,"defaultIsMain":True})
        if e=="orgs/pgextwin":
            return reply({"id":338163763,"loginMatches":True})
        if e.endswith("/branches/main"): return reply({"head":"a"*40,"protected":True})
        if "/rulesets?" in e: return reply(["active","disabled"])
        return reply(None,404)
    remote=r.settings_observation(query)
    check("http404_unknown",remote["repositories"][0]["pages"]["state"]=="UNCONFIRMED" and not remote["http404MeansAbsent"])
    check("repo_identity_mismatch_no_followup",not any(e.startswith("repos/pgextwin/catalog/") for e,_ in g_calls))
    check("private_access_unknown_no_absence_or_followups",remote["repositories"][3]["identityMatches"] is None and
        remote["repositories"][3]["actions"] is None and not any(e.startswith("repos/pgextwin/catalog-clean-candidate/") for e,_ in g_calls))
    check("rulesets_count_modes_only",remote["repositories"][0]["rulesets"]["modeCounts"]=={"active":1,"evaluate":0,"disabled":1,"other":0})
    check("no_secret_or_mutation_endpoints",all(not any(word in e for word in ("/secrets","/variables","/hooks","/installations","/dispatches","/deployments")) for e,_ in g_calls) and not remote["secretSettingsValuesRequested"])
    check("org_admin_assignments_unconfirmed",remote["adminAppAssignments"] is None and remote["settingsInheritanceApproved"] is None)
    def pages_full(e,p):
        return reply(["active"]*100) if "/rulesets?" in e else query(e,p)
    full=r.settings_observation(pages_full)
    check("bounded_ruleset_pagination_unknown",full["repositories"][0]["rulesets"]["state"]=="UNCONFIRMED_PAGINATION")
    with patch.object(r.subprocess,"run",return_value=subprocess.CompletedProcess([],1,b"",b"dummy secret-path HTTP 403")) as proc:
        obs=r.gh_project("repos/pgextwin/build/pages",r.PAGES)
    check("gh_explicit_get_and_no_raw_error",obs=={"state":"UNCONFIRMED","http":403,"observation":None} and
        proc.call_args.args[0][:6]==["gh","api","--hostname","github.com","--method","GET"])
    check("no_new_history_provenance_decision",manifest["historyReferences"]["build-clean-candidate"]["recordedCleanSeed"]!="7c0402135dfc4930f88bd1c49566ca4c1f482d02")
    # Synthetic archive only. No originals extracted.
    p1=b"synthetic first old fixture";p2=b"synthetic second old fixture"
    rows=[{"assetId":1,"bytes":len(p1),"sha256":hashlib.sha256(p1).hexdigest()},
          {"assetId":2,"bytes":len(p2),"sha256":hashlib.sha256(p2).hexdigest()}]
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w",compression=zipfile.ZIP_STORED) as z:
        z.writestr("assets/1.bin",p1);z.writestr("assets/2.bin",p2)
    good=r.verify_rollback_members(io.BytesIO(buf.getvalue()),rows)
    check("rollback_read_only_sha_size_crc",good["allThreeMatched"]==2 and good["crcReadToEof"]==2 and good["matchedSize"]==2 and not good["actualRestoreExecuted"])
    corrupt=buf.getvalue().replace(p1,b"Z"+p1[1:],1)
    bad=r.verify_rollback_members(io.BytesIO(corrupt),rows)
    check("rollback_corrupt_crc_not_counted",bad["allThreeMatched"]==1 and bad["crcReadToEof"]==1)
    wrong=[dict(rows[0],sha256="0"*64),rows[1]]
    check("rollback_crc_not_sha",r.verify_rollback_members(io.BytesIO(buf.getvalue()),wrong)["allThreeMatched"]==1)
    with patch.object(Path,"read_bytes",return_value=b"{}"):
        check("unmatched_source_pin_not_accepted",r.load_pinned_json(Path("not-read"),"0"*40)==(None,"PIN_MISMATCH"))
    check("rollback_absent_inputs_unconfirmed",r.rollback_observation(None,None,manifest)["localOriginals"] is None)
    check("notice_index_absent_no_reopen",r.notice_scope(None,{"head":None},manifest)["reopened"] is False)
    if notice is not None:
        check("exact_prior_notice_index_pin",r.git_blob_sha(notice)==manifest["noticeIndex"]["gitBlob"])
        with patch.object(Path,"read_bytes",return_value=notice):
            n=r.notice_scope(Path("not-read"),{"head":manifest["noticeIndex"]["buildHead"]},manifest)
        check("notice_existing_scope_no_new_verification",n["scopeMatchesReviewedCandidateHead"] is True and n["recordedClosure"]=="83/83" and not n["freshProducerReverification"])
    if rollback is not None:
        check("exact_prior_rollback_manifest_pin",r.git_blob_sha(rollback)==manifest["rollbackManifest"]["gitBlob"])
        with patch.object(Path,"read_bytes",return_value=rollback):
            prior=r.rollback_observation(Path("not-read"),None,manifest)
        check("prior_manifest_28_not_real_restore",prior["manifestRows"]==28 and prior["localOriginals"] is None and not prior["actualRestoreExecuted"])
    out=io.StringIO()
    with patch.object(Path,"read_bytes",return_value=json.dumps(manifest).encode("utf-8")), \
         patch.object(sys,"argv",["remaining_readonly.py"]), \
         patch.object(r,"settings_observation",side_effect=AssertionError("online not requested")), redirect_stdout(out):
        rc=r.main()
    default=json.loads(out.getvalue())
    check("actual_default_cli_offline_and_no_pass",rc==0 and len(default["points"])==5 and
        all(p["pass"] is None for p in default["points"].values()) and not default["actualMutations"])
    seed=None
    if seed_checkout:
        seed=r.local_observation(seed_checkout,"f672a1ba79ab6382ae07f112f2b61f31a76af0ba","catalog-clean-candidate",manifest,True)
        check("real_recovered_seed_license_pins",seed["licenseKnownPins"]["matched"]==9 and seed["licenseKnownPins"]["knownPins"]==9)
        check("real_recovered_seed_text_coverage",seed["content"]["contentScanPerformed"] and seed["content"]["valuesPathsSnippetsOutput"] is False and
            seed["content"]["textFilesExamined"]+sum(seed["content"]["notExaminedOrNotText"].values())==seed["content"]["committedTreeEntryCount"])
        check("seed_history_not_formal_provenance",seed["history"]["provenanceApproved"] is None)
    return {"passed":sum(checks.values()),"total":len(checks),"checks":checks,
            "recoveredSeedOnly":None if seed is None else {"head":seed["head"],"licensePinsMatched":seed["licenseKnownPins"]["matched"],"contentCounts":seed["content"]},
            "actualCurrentCleanTreeRead":False,"actualAdminSettingsRead":False,"actualRollbackArchiveRead":False,"actualCutoverExecuted":False}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--seed-checkout",type=Path)
    p.add_argument("--notice",type=Path)
    p.add_argument("--rollback",type=Path)
    a=p.parse_args()
    m=json.loads(Path(__file__).with_name("remaining-input.json").read_bytes())
    result=run(m,a.seed_checkout,a.notice.read_bytes() if a.notice else None,a.rollback.read_bytes() if a.rollback else None)
    print(json.dumps(result,indent=2))
    raise SystemExit(result["passed"]!=result["total"])
