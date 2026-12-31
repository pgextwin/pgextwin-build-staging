#!/usr/bin/env python3
"""Conditional wrappers 1A catalog input. Offline only; never authorizes or publishes."""
import argparse
import copy
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAJORS = [15, 16, 17, 18]
PROVIDER = "pgextwin-build"
OLD = (78, 347, 23, 2)
NAME = "wrappers"
BASE = "ea8a8715b4ecfb2584d6df335e077994287a4fce"
REG = "registry/current.json"
PREVIEW = "site/data/central-preview.json"
OMITTED = "site/data/not-included.json"
VERIFIER = "tools/registry-v1/test_inventory_consistency.py"
PINS = "tools/cli-fixture/source-pins.json"
META = "site/data/package-meta.json"
JA = "site/data/package-summaries-ja.json"
CATS = "site/data/package-categories.json"
LIMIT = "site/data/package-limitations.json"
SUMMARIES = "site/data/catalog-summaries.json"

def read(root, path):
    return json.loads((root / path).read_bytes())

def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("Count/preimage drift: " + before)
    return text.replace(before, after, 1)

def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])

def counts(registry, omitted):
    central = {p["id"] for p in registry["providers"] if p["origin"] == "central"}
    roster = {p["name"]: sorted({m for r in p["routes"] if r["providerId"] in central
                                for m in r["pgMajors"]}) for p in registry["packages"]
              if any(r["providerId"] in central for r in p["routes"])}
    non = omitted["items"]
    return roster, (len(roster), sum(map(len, roster.values())), len(non),
                    sum(x["category"] == "in-progress" for x in non))

def compiler(root):
    spec = importlib.util.spec_from_file_location("catalog_compiler", root / "tools/registry-v1/compile_feed.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def observation(root):
    reg, omitted, preview = [read(root, f) for f in (REG, OMITTED, PREVIEW)]
    roster, old = counts(reg, omitted)
    active = sorted(x["id"] for x in omitted["items"] if x["category"] == "in-progress")
    if old != OLD or preview["matrix"] != roster or active != ["pgsodium", "wrappers"] or NAME in roster:
        raise ValueError("Observed base differs from the current 1A-only scenario; do not reuse its count delta")
    commit = git(root, "rev-parse", "HEAD").decode().strip()
    feed = compiler(root).compile_feed(reg, catalog_commit=commit, catalog_repository_id=1512723737,
                                       build_repository_id=1512723678)
    out = dict(catalogHead=commit, current=dict(centralExtensions=old[0], centralSlots=old[1],
               nonIncludedTotal=old[2], inProgress=active, selectedFeedItems=len(feed["items"]),
               officialWatch=len(read(root, "site/data/official-watch.json")["items"])),
               conditional1AOnly=dict(centralExtensions=old[0]+1, centralSlots=old[1]+len(MAJORS),
               nonIncludedTotal=old[2]-1, inProgress=["pgsodium"],
               selectedFeedItemsIfApproved=len(feed["items"])+len(MAJORS)))
    return reg, omitted, preview, out

def live_verifier(old):
    # Preserve historical verifier and its pending/NOTICE roster semantics.
    # Update the EXISTING live check; no added CI job or signature check.
    start, end = old.index("def verify_surface("), old.index("def verify_pins(")
    part = old[start:end]
    for a,b in [(",names,78",",names,len(names)"),(",slots,347",",slots,len(slots)"),
                (",excluded,23",",excluded,len(excluded)")]:
        if a not in part:
            raise ValueError("live verifier drift: " + a)
        part = part.replace(a,b)
    # #2110 inserts data-origins and split central/external PG attributes.
    # Consume the central PG attribute when it exists; older generated pages
    # retain their existing data-pg semantics.
    part = replace_once(part,
        """rows=re.findall(r'data-name="([A-Za-z0-9_]+)" data-origin="central" data-pg="([0-9 ]*)"',text)""",
        """matches=re.findall(r'data-name="([A-Za-z0-9_]+)" data-origin="central"(?: data-origins="[^"]*")? data-pg="([0-9 ]*)"(?: data-pg-central="([0-9 ]*)")?',text)
            rows=[(n,central if central else majors) for n,majors,central in matches]""")
    old = old[:start] + part + old[end:]
    old = replace_once(old, 'len(names)==78 and len(ids)==23,"negative test surface row counts"',
        'len(names)==len(inventory[0]) and len(ids)==len(inventory[3]),"negative test surface row counts"')
    old = replace_once(old, "def main():", """def current_inventory(root, historical):
    # Approved manifest delta from the existing central-preview input.
    # Keep the frozen fixture and historical NOTICE cohort unchanged.
    p = root / "site/data/central-preview.json"
    if not p.is_file():
        return historical
    current = strict_json(p)
    delta = current.get("approvedInclusions", [])
    if not delta:
        return historical
    names, slots, notice, excluded = (set(v) for v in historical)
    require(len(delta)==1, "current 1A inventory delta count")
    row = delta[0]
    name = row["name"]
    require(name=="wrappers" and name==row["manifestName"] and name in excluded and name not in names
        and row["pgMajors"]==[15,16,17,18]
        and re.fullmatch(r"[0-9a-f]{40}",row["blob"])
        and re.fullmatch(r"[0-9a-f]{40}",row["buildCommit"]),
        "current approved Build manifest identity mismatch")
    names.add(name)
    slots.update(slot(name,m) for m in row["pgMajors"])
    excluded.remove(name)
    exact([slot(n,m) for n,ms in current["matrix"].items() for m in ms],slots,len(slots),
          "live central-preview vs approved inventory")
    return names, slots, notice, excluded

def main():""")
    old = replace_once(old, "inventory=verify_baseline(baseline)", "historical=verify_baseline(baseline)\n    inventory=current_inventory(root,historical)")
    old = replace_once(old, "verify_registry(projection,inventory)", "verify_registry(projection,historical)")
    old = replace_once(old, "change(clone);verify_registry(clone,inventory)", "change(clone);verify_registry(clone,historical)")
    old = replace_once(old, '"centralExtensions":78,"centralSlots":347,"noticeSlots":83,\n          "nonIncluded":23',
        '"centralExtensions":len(inventory[0]),"centralSlots":len(inventory[1]),"noticeSlots":len(inventory[2]),\n          "nonIncluded":len(inventory[3])')
    return old

def count_edits(root, new):
    n,s,non,ongoing = new
    out = {}
    def numbers(line):
        return re.sub(r"(?<!\d)(78|347|23)(?!\d)",lambda m: str({"78":n,"347":s,"23":non}[m.group()]),line)
    for f in ("README.md", "README_ja.md"):
        original = (root/f).read_text(encoding="utf-8")
        if [len(re.findall(r"(?<!\d)"+str(k)+r"(?!\d)",original)) for k in (78,347,23)] != [2,2,2]:
            raise ValueError("README count preimage changed: "+f)
        out[f]=numbers(original)
    f="tools/site/build_site.py"
    original=(root/f).read_text(encoding="utf-8")
    def site_line(line):
        if re.search(r"(?<!\d)(78|347|23)(?!\d)",line):
            allowed=("site/data/not-included.json", "desc=", "lead=", "features=[", "central_intro=",
                     "noninc_intro=", "watch_intro=", "assert len(central)==", "not-included.html")
            if not any(x in line for x in allowed):
                raise ValueError("Unexpected site fixed-value reference: "+line)
            return numbers(line)
        return line
    out[f]="".join(site_line(line) for line in original.splitlines(keepends=True))
    out[f]=replace_once(out[f],"i.get('category')=='in-progress')==2",f"i.get('category')=='in-progress')=={ongoing}")
    noninc_copy_files = [
        ("site/en/docs/faq.md", 1),
        ("site/ja/docs/faq.md", 2),
        ("site/en/docs/terms.md", 1),
        ("site/ja/docs/terms.md", 1),
        ("docs/website/website-copy-en.md", 2),
        ("docs/website/website-copy-ja.md", 2),
        (".github/ISSUE_TEMPLATE/feature_request_en.md", 1),
    ]
    for f, expected_hits in noninc_copy_files:
        original = (root / f).read_text(encoding="utf-8")
        if len(re.findall(r"(?<!\d)23(?!\d)", original)) != expected_hits:
            raise ValueError("Non-included count preimage changed: " + f)
        out[f] = re.sub(r"(?<!\d)23(?!\d)", str(non), original)
    f=".github/workflows/validate.yml"
    out[f]=numbers((root/f).read_text(encoding="utf-8"))
    out[VERIFIER]=live_verifier((root/VERIFIER).read_text(encoding="utf-8"))
    pins=read(root,PINS)
    for group in ("inventoryVerificationFiles","fullRosterNativeBridgeFiles"):
        if pins[group][VERIFIER] != hashlib.sha256((root/VERIFIER).read_bytes()).hexdigest():
            raise ValueError("Existing verifier preimage pin differs")
        pins[group][VERIFIER]=hashlib.sha256(out[VERIFIER].encode()).hexdigest()
    out[PINS]=json.dumps(pins,ensure_ascii=False,sort_keys=True,indent=2)+"\n"
    return out

def prepare(root, build, completed):
    reg, omitted, preview, state = observation(root)
    src = completed
    if src.get("ownerSelection") != "1A" or src.get("ownerSelectionConfirmed") is not True:
        raise ValueError("Owner-selected 1A input absent; no candidate files")
    pkg = src["approvedPackage"]
    if pkg["name"]!=NAME or len(pkg["routes"])!=1:
        raise ValueError("Expected only wrappers route")
    route=pkg["routes"][0]
    rel=route["release"]
    if route["providerId"]!=PROVIDER or route["pgMajors"]!=MAJORS or rel["version"]!="0.6.4" or rel["approval"]["status"]!="approved":
        raise ValueError("Existing approved 1A release route input absent")
    if sorted(a["pgMajor"] for a in rel["assets"])!=MAJORS or any(a["architecture"]!="x64" or a["assetKind"]!="zip" for a in rel["assets"]):
        raise ValueError("1A asset scope differs")
    commit=src["productionBuildCommit"]
    if not isinstance(commit,str) or not re.fullmatch(r"[0-9a-f]{40}",commit):
        raise ValueError("Actual production Build commit required")
    mfpath="extensions/wrappers/extension.json"
    raw=git(build,"show",commit+":"+mfpath)
    blob=git(build,"rev-parse",commit+":"+mfpath).decode().strip()
    mf=json.loads(raw)
    if mf.get("candidateOnly") or blob!=src["productionBuildManifestBlob"] or mf["name"]!=NAME or mf["postgresql"]["majors"]!=MAJORS:
        raise ValueError("Production Build manifest input mismatch")
    if mf["upstream"]["commit"]!="1f5b3f6905bd5b2c5d0299957c374994297cf373" or mf["upstream"]["version"]!="0.6.4":
        raise ValueError("Production Build manifest version/pin differs")
    # Do not mint approvals, fetch assets, sign, or claim the supplied record is genuine.
    # The existing registry compiler enforces its current reviewed metadata contract.
    reg["packages"].append(pkg)
    reg["packages"].sort(key=lambda x:x["name"])
    feed=compiler(root).compile_feed(reg,catalog_commit=state["catalogHead"],catalog_repository_id=1512723737,build_repository_id=1512723678)
    old_non=copy.deepcopy(omitted["items"])
    omitted["items"]=[i for i in old_non if i["id"]!=NAME]
    roster,new=counts(reg,omitted)
    if new!=(79,351,22,1) or sorted(x["id"] for x in omitted["items"] if x["category"]=="in-progress")!=["pgsodium"]:
        raise ValueError("Conditional count/ongoing record differs")
    assert len(feed["items"])==state["conditional1AOnly"]["selectedFeedItemsIfApproved"]
    preview["matrix"]=roster
    preview["approvedInclusions"]=[dict(name=NAME,manifestName=NAME,pgMajors=MAJORS,blob=blob,buildCommit=commit)]
    site=src["reviewedSite"]
    docs={REG:reg,OMITTED:omitted,PREVIEW:preview}
    for f,key,value in [(META,"packages",site["meta"]),(JA,"summaries",site["summaryJa"]),
                         (CATS,"packages",site["legacyCategories"])]:
        doc=read(root,f);doc[key][NAME]=value;docs[f]=doc
    lim=site.get("limitations")
    if (not isinstance(lim,dict)
        or not isinstance(lim.get("en"),str) or not lim["en"].strip() or "auth0_fdw" not in lim["en"]
        or not isinstance(lim.get("ja"),str) or not lim["ja"].strip() or "auth0_fdw" not in lim["ja"]):
        raise ValueError("1A auth0_fdw standalone limitation note (reviewedSite.limitations.en/ja) is required")
    doc=read(root,LIMIT);doc["packages"][NAME]=lim;docs[LIMIT]=doc
    csum=site.get("catalogSummary")
    if (not isinstance(csum,dict)
        or not isinstance(csum.get("summary_en"),str) or not csum["summary_en"].strip() or "auth0_fdw" not in csum["summary_en"]
        or not isinstance(csum.get("summary_ja"),str) or not csum["summary_ja"].strip() or "auth0_fdw" not in csum["summary_ja"]):
        raise ValueError("1A auth0_fdw standalone reviewed catalog summary (reviewedSite.catalogSummary.summary_en/summary_ja) is required")
    sdoc=read(root,SUMMARIES)
    matched=[item for item in sdoc["items"] if item.get("id")==NAME]
    if len(matched)!=1:
        raise ValueError("Expected single wrappers entry in catalog-summaries.json")
    matched[0]["summary_en"]=csum["summary_en"]
    matched[0]["summary_ja"]=csum["summary_ja"]
    output=count_edits(root,new)
    output.update({f:json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+"\n" for f,v in docs.items()})
    output[SUMMARIES]=json.dumps(sdoc,ensure_ascii=False,indent=2)+"\n"
    output[REG]=json.dumps(reg,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    return output,state

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--build",type=Path)
    p.add_argument("--completed-input",type=Path)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    root=a.catalog.resolve()
    if a.completed_input is None:
        if a.build or a.output:
            p.error("No completed input; read-only observation only")
        *_,state=observation(root)
        print(json.dumps(dict(candidateOnly=True,ownerSelectionConfirmed=False,prepared=False,**state),indent=2))
        return
    if not a.build or not a.output:
        p.error("Local production Build checkout and separate output directory required")
    out=a.output.resolve()
    if out.exists() or root in out.parents or a.build.resolve() in out.parents:
        p.error("Use a new directory outside both repositories")
    result,state=prepare(root,a.build.resolve(),read(a.completed_input.parent,a.completed_input.name))
    # Regenerate and verify the existing catalog entrypoints on an isolated copy.
    with tempfile.TemporaryDirectory(prefix="wrappers-catalog-overlay-") as t:
        scratch=Path(t)/"catalog"
        scratch.mkdir()
        for item in git(root,"ls-files","-z").decode().split("\0"):
            if not item:
                continue
            f=root/item
            if not f.is_file() or f.is_symlink():
                raise ValueError("Tracked catalog path is not an ordinary file: "+item)
            q=scratch/item;q.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(f,q)
        for f,content in result.items():
            q=scratch/f;q.write_text(content,encoding="utf-8",newline="\n")
        checks=[["tools/site/build_site.py"],["tools/site/build_site.py","--check"],
                [VERIFIER,"--root","."],["tools/registry-v1/test_contract.py"],
                ["tools/registry-v1/test_materialize_current_registry.py"],
                ["tools/registry-v1/test_build_registry_candidate.py"],
                ["tools/registry-v1/test_optional_parity_candidate.py"]]
        for args in checks:
            subprocess.run([sys.executable,"-B",*args],cwd=scratch,check=True)
        for f in (scratch/"site").rglob("*"):
            if f.is_file() and f.relative_to(scratch).as_posix() not in result:
                rel=f.relative_to(scratch).as_posix()
                if not (root/rel).exists() or f.read_bytes()!=(root/rel).read_bytes():
                    result[rel]=f.read_text(encoding="utf-8")
    out.mkdir(parents=False)
    for f,content in result.items():
        q=out/f;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(content,encoding="utf-8",newline="\n")
    print(json.dumps(dict(candidateOnly=True,prepared=True,formalPublication=False,files=sorted(result),checksCompleted=len(checks),**state),indent=2))

if __name__=="__main__":
    main()
