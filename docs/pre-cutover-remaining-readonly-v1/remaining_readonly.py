#!/usr/bin/env python3
"""Supplement #1444: read-only observations, not new formal criteria."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

HEX40 = re.compile(r"^[0-9a-f]{40}$")
MAX_TEXT = 2 * 1024 * 1024
MAX_SCAN = 128 * 1024 * 1024
POINTS = ("LICENSE_NOTICE", "NO_SECRET_OLD_HISTORY_INTERNAL_MEMO",
          "ORG_APPEARANCE_AND_SETTING_INHERITANCE", "PAGES_ACTIONS_BRANCH_PROTECTION",
          "ROLLBACK_PROCEDURE")
REPOS = (("build", "pgextwin/build", 1405931353),
         ("catalog", "pgextwin/catalog", 1405939279),
         ("build-clean-candidate", "pgextwin/build-clean-candidate", 1512723678),
         ("catalog-clean-candidate", "pgextwin/catalog-clean-candidate", 1512723737))
CREDENTIAL_PATH = re.compile(r"(^|/)(?:\.env(?:\.[^/]+)?|credentials?(?:\.[^/]+)?|secrets?(?:\.[^/]+)?|[^/]+\.(?:pem|pfx|p12|key))(?:$|/)", re.I)
TEXT_EXT = {".md",".txt",".json",".jsonl",".yaml",".yml",".xml",".csv",".py",".ps1",
            ".psm1",".psd1",".cs",".csproj",".slnx",".sh",".sql",".c",".h",".cmake",
            ".toml",".ini",".html",".js",".cjs",".mjs",".css",".svg",".rst",".config"}
TEXT_NAMES = {"LICENSE","NOTICE","COPYING","README","Dockerfile","Makefile",".gitignore",".gitattributes"}
# Candidate signatures only. Never extract match groups, values, snippets or locations.
PATTERNS = {
    "key_material_marker": re.compile(rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"),
    "credential_like_literal": re.compile(
        rb"(?:\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{45,}|xox[baprs]-[A-Za-z0-9-]{15,}|(?:AKIA|ASIA)[A-Z0-9]{16})\b"
        rb"|\b(?:api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*[:=]\s*['\"][A-Za-z0-9_+/=.-]{12,}['\"])", re.I),
    "internal_only_text_marker": re.compile(
        rb"(?:\b(?:internal[ -]+only|private[ -]+memo|do[ -]+not[ -]+publish)\b|"
        + "内部メモ|公開禁止|社内限定".encode("utf-8") + rb")", re.I),
}
def git(root, *args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1",
               GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0")
    # Committed Git objects only: no worktree traversal, no checkout/fetch.
    return subprocess.run(["git","-C",str(root),*args], env=env, check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=35).stdout

def has_promisor(root):
    # Refuse a partial/promisor checkout rather than trigger a lazy object fetch.
    try:
        hits=git(root,"config","--local","--get-regexp",r"^(extensions\.partialclone|remote\..*\.promisor)$")
        return bool(hits.strip())
    except subprocess.CalledProcessError as exc:
        return False if exc.returncode==1 else None
    except (OSError,subprocess.SubprocessError):
        return None

def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def load_pinned_json(path, expected):
    if path is None:
        return None, "NOT_SUPPLIED"
    try:
        raw = Path(path).read_bytes()
        if git_blob_sha(raw) != expected:
            return None, "PIN_MISMATCH"
        return json.loads(raw), "MATCH"
    except (OSError, UnicodeError, ValueError):
        return None, "UNREADABLE"

def entries(root, head):
    result = {}
    for raw in git(root,"ls-tree","-r","-z",head).split(b"\0"):
        if not raw:
            continue
        meta, name = raw.split(b"\t",1)
        mode, kind, oid = meta.decode("ascii").split()
        result[name.decode("utf-8","surrogateescape")] = (mode, kind, oid)
    return result

def classify(raw):
    # A binary or Git LFS pointer is unreviewed, not a negative finding.
    if b"\0" in raw or raw.startswith(b"version https://git-lfs.github.com/spec/v1\n"):
        return None
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    return tuple(k for k, regex in PATTERNS.items() if regex.search(raw))

def summarize_content(root, tree):
    counts = {k:0 for k in PATTERNS}
    skipped = {"credential_named_path":0,"non_regular_blob":0,"unsupported_text_name":0,
               "bounded_size_or_budget":0,"binary_non_utf8_or_lfs":0,"unreadable":0}
    examined = total = 0
    for name, (mode, kind, oid) in sorted(tree.items()):
        if mode not in ("100644","100755") or kind != "blob":
            skipped["non_regular_blob"] += 1
            continue
        # Do not read content of named credential/key files/directories.
        if CREDENTIAL_PATH.search(name):
            skipped["credential_named_path"] += 1
            continue
        p = PurePosixPath(name)
        if p.suffix.lower() not in TEXT_EXT and p.name not in TEXT_NAMES:
            skipped["unsupported_text_name"] += 1
            continue
        try:
            size = int(git(root,"cat-file","-s",oid))
            if size < 0 or size > MAX_TEXT or total + size > MAX_SCAN:
                skipped["bounded_size_or_budget"] += 1
                continue
            raw = git(root,"cat-file","blob",oid)
            if len(raw) != size:
                skipped["unreadable"] += 1
                continue
            total += size
            result = classify(raw)
            if result is None:
                skipped["binary_non_utf8_or_lfs"] += 1
                continue
            examined += 1
            for k in result:
                counts[k] += 1
        except (OSError,subprocess.SubprocessError,ValueError):
            skipped["unreadable"] += 1
    return {"committedTreeEntryCount":len(tree),"textFilesExamined":examined,
            "classificationFileCounts":counts,"notExaminedOrNotText":skipped,
            "contentScanPerformed":examined > 0,"scope":"bounded current committed UTF-8 text only; not history, unsupported files, credentials or worktree",
            "valuesPathsSnippetsOutput":False,"absenceOfSecretsProven":False}

def check_license(root, tree, pins):
    rows = []
    for pin in pins:
        row = {"path":pin["path"],"knownPinMatched":None,"state":"ABSENT_OR_UNKNOWN"}
        item = tree.get(pin["path"])
        if item and item[0] in ("100644","100755") and item[1] == "blob":
            try:
                oid=item[2]
                if "gitBlob" in pin:
                    matched = oid == pin["gitBlob"]
                else:
                    size=int(git(root,"cat-file","-s",oid))
                    if size > MAX_TEXT:
                        raise ValueError("bounded license read")
                    raw=git(root,"cat-file","blob",oid)
                    matched = len(raw)==size and hashlib.sha256(raw).hexdigest()==pin["sha256"]
                row.update(knownPinMatched=matched,state="MATCH" if matched else "PIN_DIFFERS")
            except (OSError,subprocess.SubprocessError,ValueError):
                row["state"]="UNREADABLE"
        rows.append(row)
    return {"knownPins":len(rows),"matched":sum(r["knownPinMatched"] is True for r in rows),
            "rows":rows,"licenseLegalApprovalInferred":False}

def local_observation(root, expected_head, role, manifest, scan):
    if root is None or not expected_head or not HEX40.fullmatch(expected_head):
        return {"role":role,"state":"AUTHORIZED_CHECKOUT_AND_FULL_HEAD_NOT_SUPPLIED","head":None,"content":None,"licenseKnownPins":None,"history":None}
    try:
        head = git(root,"rev-parse","--verify","HEAD").decode("ascii").strip()
        if head != expected_head:
            return {"role":role,"state":"HEAD_DIFFERS_NO_CONTENT_READ","head":head,"content":None,"licenseKnownPins":None,"history":None}
        if has_promisor(root) is not False:
            return {"role":role,"state":"PARTIAL_OR_UNKNOWN_OBJECT_STORE_NO_BLOB_READ","head":head,"content":None,"licenseKnownPins":None,"history":None}
        tree=entries(root,head)
        local_refs=git(root,"rev-list","--all").decode("ascii").split()
        shallow=git(root,"rev-parse","--is-shallow-repository").decode("ascii").strip()=="true"
        roots=git(root,"rev-list","--max-parents=0",head).decode("ascii").split()
        known=manifest["historyReferences"][role]
        graph={"shallow":shallow,"localReachableCommitCount":len(local_refs),
               "currentRootCount":len(roots),"oldRepoRecordedHeadReachable":None if shallow else known["oldRepoHead"] in local_refs,
               "recordedCleanSeedReachable":None if shallow else known["recordedCleanSeed"] in local_refs,
               "provenanceApproved":None,"scope":"local committed refs only; no remote refs or history bodies; different root alone proves no import"}
        return {"role":role,"state":"LOCAL_COMMITTED_OBSERVATION","head":head,
                "content":summarize_content(root,tree) if scan else None,
                "licenseKnownPins":check_license(root,tree,manifest["existingLicensePins"][role]),
                "history":graph}
    except (OSError,subprocess.SubprocessError,UnicodeError,ValueError,KeyError):
        return {"role":role,"state":"LOCAL_UNREADABLE","head":None,"content":None,"licenseKnownPins":None,"history":None}

def profile_observation(root, expected_head, manifest):
    if root is None or not expected_head or not HEX40.fullmatch(expected_head):
        return {"state":"NOT_SUPPLIED","recordedProfileBlobMatch":None}
    try:
        head=git(root,"rev-parse","--verify","HEAD").decode("ascii").strip()
        if head != expected_head:
            return {"state":"HEAD_DIFFERS","recordedProfileBlobMatch":None}
        if has_promisor(root) is not False:
            return {"state":"PARTIAL_OR_UNKNOWN_OBJECT_STORE","recordedProfileBlobMatch":None}
        blob=manifest["profile"]["knownBlob"]
        row=entries(root,head).get(blob["path"])
        return {"state":"LOCAL_METADATA","head":head,
                "recordedProfileBlobMatch":None if not row else row[2]==blob["gitBlob"]}
    except (OSError,subprocess.SubprocessError,ValueError,KeyError):
        return {"state":"UNREADABLE","recordedProfileBlobMatch":None}

# Fixed safe endpoint projections. gh receives ordinary metadata, never secret/
# variable values, webhooks, raw profiles, private identities or auth credentials.
def gh_project(endpoint, projection):
    env=dict(os.environ,GH_PROMPT_DISABLED="1",GH_NO_UPDATE_NOTIFIER="1",NO_COLOR="1")
    try:
        res=subprocess.run(["gh","api","--hostname","github.com","--method","GET",endpoint,
                            "--jq",projection],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
        if res.returncode:
            code=re.search(rb"HTTP\s+([1-5]\d\d)",res.stderr)
            return {"state":"UNCONFIRMED","http":int(code.group(1)) if code else None,"observation":None}
        return {"state":"READ","http":200,"observation":json.loads(res.stdout)}
    except (OSError,subprocess.SubprocessError,UnicodeError,ValueError):
        return {"state":"UNCONFIRMED","http":None,"observation":None}

ACTIONS = "{enabled:.enabled,allowedActions:.allowed_actions,shaPinningRequired:.sha_pinning_required}"
PAGES = "{buildType:.build_type,httpsEnforced:.https_enforced,sourceIsMain:(.source.branch==\"main\"),sourceRoot:(.source.path==\"/\"),customDomainPresent:(.cname!=null and .cname!=\"\")}"
PROTECTION = "{requiredReviewConfigured:(.required_pull_request_reviews!=null),requiredCheckCount:((.required_status_checks.contexts//[])|length),requiredCheckObjects:((.required_status_checks.checks//[])|length),enforceAdmins:.enforce_admins.enabled,linearHistory:.required_linear_history.enabled}"
RULESETS = "[.[]|.enforcement]"
def settings_observation(query=gh_project):
    result=[]
    for role, repo, repo_id in REPOS:
        prefix="repos/"+repo
        info=query(prefix, "{id:.id,nameMatches:(.full_name=="+json.dumps(repo)+"),visibility:.visibility,private:.private,archived:.archived,defaultIsMain:(.default_branch==\"main\"),hasPages:.has_pages}")
        row={"role":role,"repositoryIdExpected":repo_id,"repository":info,"identityMatches":None,
             "main":None,"pages":None,"actions":None,"branchProtection":None,"rulesets":None}
        observed=info["observation"]
        if isinstance(observed,dict):
            row["identityMatches"]=observed.get("id")==repo_id and observed.get("nameMatches") is True
        if row["identityMatches"] is True:
            if observed.get("defaultIsMain") is True:
                row["main"]=query(prefix+"/branches/main","{head:.commit.sha,protected:.protected}")
                row["branchProtection"]=query(prefix+"/branches/main/protection",PROTECTION)
            row["pages"]=query(prefix+"/pages",PAGES)
            row["actions"]=query(prefix+"/actions/permissions",ACTIONS)
            # Bound pagination; count modes only, never names. An incomplete page
            # set is unknown instead of a fabricated zero or whole count.
            counts={"active":0,"evaluate":0,"disabled":0,"other":0}
            complete=False
            for page in range(1,11):
                r=query(prefix+"/rulesets?includes_parents=true&per_page=100&page="+str(page),RULESETS)
                if r["state"]!="READ" or not isinstance(r["observation"],list):
                    row["rulesets"]={"state":"UNCONFIRMED","http":r["http"],"modeCounts":None}
                    break
                items=r["observation"]
                for item in items: counts[item if isinstance(item,str) and item in counts else "other"]+=1
                if len(items)<100:
                    complete=True
                    row["rulesets"]={"state":"READ","http":200,"modeCounts":counts}
                    break
            if not complete and row["rulesets"] is None:
                row["rulesets"]={"state":"UNCONFIRMED_PAGINATION","http":200,"modeCounts":None}
        result.append(row)
    org=query("orgs/pgextwin","{id:.id,loginMatches:(.login==\"pgextwin\"),avatarPresent:(.avatar_url!=null),blogPresent:(.blog!=null and .blog!=\"\"),descriptionPresent:(.description!=null and .description!=\"\"),publicRepoCount:.public_repos}")
    org_ok=org["state"]=="READ" and isinstance(org["observation"],dict) and org["observation"].get("id")==338163763 and org["observation"].get("loginMatches") is True
    org_actions=query("orgs/pgextwin/actions/permissions",ACTIONS) if org_ok else None
    return {"repositories":result,"org":org,"orgActions":org_actions,"adminAppAssignments":None,
            "secretSettingsValuesRequested":False,"settingsInheritanceApproved":None,
            "http404MeansAbsent":False,"phaseBExecuted":False}

def notice_scope(path, build, manifest):
    index, state=load_pinned_json(path,manifest["noticeIndex"]["gitBlob"])
    if index is None:
        return {"priorIndexReadback":state,"scopeMatchesReviewedCandidateHead":None,"reopened":False}
    head=index.get("scope",{}).get("head")
    return {"priorIndexReadback":state,"indexHead":head,
            "scopeMatchesReviewedCandidateHead":None if not build.get("head") else head==build["head"],
            "recordedClosure":index.get("status",{}).get("formalNoticeClosure"),
            "recordedProduction":index.get("status",{}).get("formalProduction"),
            "freshProducerReverification":False,"reopened":False}

def verify_rollback_members(archive, rows):
    # The already-retained originals are read in place, never extracted.
    expected={"assets/"+str(a["assetId"])+".bin":a for a in rows}
    stats={"expected":len(rows),"matchedSize":0,"matchedSha256":0,"crcReadToEof":0,"allThreeMatched":0,
           "unexpectedMemberCount":None,"duplicateMemberCount":None,"actualRestoreExecuted":False}
    if len(expected)!=len(rows):
        return {**stats,"state":"MANIFEST_DUPLICATES"}
    try:
        with zipfile.ZipFile(archive) as z:
            infos=z.infolist()
            names=[i.filename for i in infos]
            stats["duplicateMemberCount"]=len(names)-len(set(names))
            stats["unexpectedMemberCount"]=sum(n not in expected for n in names)
            for name,a in expected.items():
                if names.count(name)!=1:
                    continue
                info=z.getinfo(name)
                if info.file_size!=a["bytes"]:
                    continue
                stats["matchedSize"]+=1
                h=hashlib.sha256(); count=0
                try:
                    with z.open(info) as member:
                        while True:
                            chunk=member.read(65536)
                            if not chunk: break
                            count+=len(chunk)
                            if count>a["bytes"]: raise ValueError("bounded member")
                            h.update(chunk)
                    if count!=a["bytes"]: continue
                    stats["crcReadToEof"]+=1
                    if h.hexdigest()==a["sha256"]:
                        stats["matchedSha256"]+=1
                        stats["allThreeMatched"]+=1
                except (OSError,ValueError,RuntimeError,zipfile.BadZipFile):
                    continue
        return {**stats,"state":"LOCAL_READ_ONLY"}
    except (OSError,ValueError,zipfile.BadZipFile):
        return {**stats,"state":"LOCAL_UNREADABLE"}

def rollback_observation(manifest_path, archive, manifest):
    recorded,state=load_pinned_json(manifest_path,manifest["rollbackManifest"]["gitBlob"])
    base={"existingManifestReadback":state,"priorSignatureReceiptPr":1112,"newSignatureVerification":False,"actualRestoreExecuted":False,"localOriginals":None}
    if recorded is None:
        return base
    rows=recorded["assets"]
    base["manifestRows"]=len(rows)
    if archive is not None and len(rows)==manifest["rollbackManifest"]["expectedAssets"]:
        base["localOriginals"]=verify_rollback_members(archive,rows)
    return base

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("build","catalog","profile"):
        p.add_argument("--"+key+"-checkout",type=Path)
        p.add_argument("--"+key+"-head")
    p.add_argument("--scan-tracked-text",action="store_true",help="only explicitly approved committed text; counts/categories only")
    p.add_argument("--notice-index",type=Path,help="local exact #1423 JSON only")
    p.add_argument("--rollback-manifest",type=Path,help="local exact #1109 JSON only")
    p.add_argument("--rollback-archive",type=Path,help="already retained private archive only, no extraction")
    p.add_argument("--gh-readonly",action="store_true",help="optional fixed public/admin-safe metadata GETs using existing authorized gh context")
    a=p.parse_args()
    m=json.loads(Path(__file__).with_name("remaining-input.json").read_bytes())
    b=local_observation(a.build_checkout,a.build_head,"build-clean-candidate",m,a.scan_tracked_text)
    c=local_observation(a.catalog_checkout,a.catalog_head,"catalog-clean-candidate",m,a.scan_tracked_text)
    profile=profile_observation(a.profile_checkout,a.profile_head,m)
    remote=settings_observation() if a.gh_readonly else None
    result={"schema":"pgextwin.pre-cutover-remaining-observations/v1","existingInputPr":1444,
            "points":{
              POINTS[0]:{"knownLicensePins":[b["licenseKnownPins"],c["licenseKnownPins"]],"priorNotice":notice_scope(a.notice_index,b,m),"pass":None},
              POINTS[1]:{"local":[b,c],"pass":None},
              POINTS[2]:{"profile":profile,"remoteOrg":None if remote is None else {"org":remote["org"],"orgActions":remote["orgActions"],"appAssignments":None},
                         "pass":None},
              POINTS[3]:{"metadata":None if remote is None else remote["repositories"],"no404AbsenceInference":True,"pass":None},
              POINTS[4]:{"existingProcedurePrs":[1417,1309],"material":rollback_observation(a.rollback_manifest,a.rollback_archive,m),"pass":None}},
            "existingStatus":m["existingStatus"],"unconfirmed":m["adminRemaining"],
            "sourceContentOrSecretsPrinted":False,"actualInspectionAccepted":None,
            "formalGateAdded":False,"actualMutations":False}
    print(json.dumps(result,ensure_ascii=True,sort_keys=True,indent=2))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
