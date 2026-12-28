"""Approval-day full-chain rehearsal: disposable fixture trees only.

Uses fixed public existing inputs and test-only signatures. No live mode,
network, real owner values, real PG install, actual cutover or publication.
"""
import argparse
import base64
import contextlib
import copy
import hashlib
import html
import importlib
import io
import json
from pathlib import Path
import shutil
import sys
import tempfile
from unittest.mock import patch
import zipfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"g1-existing-inputs-offline-runner-v1"))
import g1_preapproval_offline_runner as existing

MARKER="FIXTURE-ONLY-NOT-A-RELEASE"
SUPPLEMENT=HERE/"supplement-fixed-sources.json"
SUPPLEMENT_SHA="0f6357a724418cdcabfbbbdbb1b7a1b2e4252dfc45f99cf84c39bbd82dada150"
FIXED_URL="https://pgextwin.github.io/catalog/feed/v1/current.json"
STAGES=("phase_b","registry","signed_feed_assets","cli_six_fixture",
        "docs_candidate","clean_docs","nonincluded_display","external_fixture")
ACTUAL={"G1":"0/1","PhaseB":"0/2","genuineRegistry":"0/1","genuineSignedFeed":"0/1",
        "productionCli":"0/6","docsCandidate":"60/68","docsCandidatePlacements":"74/84",
        "cleanDocs":"0/68","nonincludedDisplay":"8/29","SEO":"0/6",
        "upstreamApprovals":"0/79","upstreamSends":"0/79"}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()
def read_json(path):return json.loads(path.read_bytes())
def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
def save(path,value):put(path,canonical(value))
def file_path(root,relative):return existing.checked_relative(root,relative)

def snapshot(root):
    files={};dirs=[]
    for p in sorted(root.rglob("*")):
        require(not p.is_symlink(),"fixture symlink forbidden")
        k=p.relative_to(root).as_posix()
        if p.is_dir():dirs.append(k)
        else:require(p.is_file(),"fixture file type");files[k]=p.read_bytes()
    return files,dirs

def tree_digest(state):
    files,dirs=state
    return sha(canonical({"files":{k:sha(v) for k,v in files.items()},"dirs":dirs}))

def restore(root,before):
    # Only called for internally created temporary fixture roots.
    old_files,old_dirs=before
    files,dirs=snapshot(root)
    for k in files.keys()-old_files.keys():file_path(root,k).unlink()
    for k in sorted(set(dirs)-set(old_dirs),key=lambda s:s.count("/"),reverse=True):
        file_path(root,k).rmdir()
    for k in old_dirs:file_path(root,k).mkdir(parents=True,exist_ok=True)
    for k,v in old_files.items():put(file_path(root,k),v)
    require(snapshot(root)==before,"isolated fixture rollback did not restore exact files and directories")

def source_file(groups,key,basename):
    values=[p for p in groups[key].rglob(basename) if p.is_file()]
    require(len(values)==1,"fixed source path not unique")
    return values[0]

@contextlib.contextmanager
def prepared(bundle):
    # Reuse #1654 pin checking, patch chain and receipt checks. Supplement
    # contains only additional fixed public bytes, not private originals.
    m=existing.load_manifest()
    raw=SUPPLEMENT.read_bytes()
    require(sha(raw)==SUPPLEMENT_SHA,"supplement source manifest differs")
    sup=json.loads(raw)
    require(sup["schema"]=="pgextwin.approval-day-synthetic-existing-inputs/v1" and
            sup["fixtureOnly"] is True and sup["source1654Head"]=="7be13548228e105d1309475daafb662338276070"
            and sup["source1654ManifestSha256"]==existing.MANIFEST_SHA,"supplement source scope differs")
    require(importlib.metadata.version("cryptography")=="50.0.0","existing fixture dependency unavailable")
    with tempfile.TemporaryDirectory(prefix="approval-day-fixed-sources-") as td:
        temp=Path(td)
        base,n=existing.materialize(bundle,temp/"base",m)
        extra,k=existing.materialize(bundle,temp/"extra",sup)
        cli_binding=existing.verify_patch_chain(base,m);win=existing.verify_windows(m)
        for row in sup["sources"][0]["files"]:
            rel=row["path"];put(file_path(base["phase_b"],rel),file_path(extra["phase_extra"],rel).read_bytes())
        sys.path[:0]=[
            str(base["phase_b"]/"docs/phase-b-owner-fixture-e2e-v1"),
            str(base["cli"]/"tools/registry-v1"),
            str(source_file(extra,"pr_1614","apply_remaining8_direct_input.py").parent),
            str(source_file(extra,"pr_1599","run_not_included_29_en_ja_audit.py").parent)]
        phase=importlib.import_module("phase_b_owner_fixture_e2e")
        full=importlib.import_module("test_full_roster_offline")
        bridge=importlib.import_module("test_full_roster_native_bridge")
        doc_engine=importlib.import_module("apply_remaining8_direct_input")
        audit=importlib.import_module("run_not_included_29_en_ja_audit")
        docs=read_json(source_file(extra,"pr_1493","integrated-68-docs-84-slots-final-direct-input-manifest.json"))
        spec=read_json(source_file(extra,"pr_1614","direct-apply-input.json"));doc_engine.check_spec(spec)
        non=read_json(source_file(extra,"pr_1500","not-included-21-catalog-clean-candidate-patch-manifest.json"))
        dates=read_json(source_file(extra,"pr_1558","receipt.json"))
        virtual=read_json(source_file(extra,"pr_1561","receipt.json"))
        seed_path=source_file(extra,"seed29","not-included.json");seed=read_json(seed_path)
        require(sha(seed_path.read_bytes())==non["patchBundle"]["readOnlySeedPreimageCheck"]["sha256"],"canonical seed differs")
        require(FIXED_URL in source_file(extra,"fixed_feed","execution-input.json").read_text(),"existing fixed URL not bound")
        ext=read_json(source_file(extra,"pr_1494","post-public-external-verification-manifest.json"))
        yield {"phase":phase,"full":full,"bridge":bridge,"doc_engine":doc_engine,"audit":audit,
               "docs":docs,"spec":spec,"non":non,"dates":dates,"virtual":virtual,"seed":seed,
               "ext":ext,"windows":win,"cli_binding":cli_binding,"pinnedFiles":n+k,
               "pinnedSourceGroups":len(base)+len(extra)}

def slot_key(slot):return (slot["repo"],slot["path"])
def slot_file(root,slot):return file_path(root,slot["repo"].replace("/","__")+"/"+slot["path"])

def doc_scope(src):
    slots=src["docs"]["writeSlots"];spec=src["spec"]
    pending={(p["targetRepo"],p["targetPath"]):d["docId"] for d in spec["documents"] for p in d["placements"]}
    require(len(slots)==len(set(map(slot_key,slots)))==84 and len({s["docId"] for s in slots})==68,"fixed doc manifest scope differs")
    require(len(pending)==10 and len(set(pending.values()))==8,"fixed remaining docs scope differs")
    require(all(pending.get(slot_key(s),s["docId"])==s["docId"] for s in slots)
            and set(pending)<=set(map(slot_key,slots)),"remaining8 placement mismatch")
    ready=[s for s in slots if slot_key(s) not in pending]
    require(len(ready)==74 and len({s["docId"] for s in ready})==60,"prior docs fixture scope differs")
    return slots,ready,pending

def non_scope(src):
    canonical_rows=src["seed"]["items"]
    by={r["id"]:r for r in canonical_rows}
    new={r["id"]:r for r in src["non"]["items"]}
    old={r["id"]:r["lastReviewedOn"] for r in src["dates"]["rows"]}
    virtual={r["id"]:r["lastReviewedOn"] for r in src["virtual"]["directInput"]["records"]}
    require(len(canonical_rows)==len(by)==29 and len(new)==21 and len(old)==8 and not set(old)&set(new)
            and set(old)|set(new)==set(by) and old==virtual,"existing nonincluded scope differs")
    for k,r in new.items():
        require(all(r[f]==by[k][f] for f in ("displayName","reason","lastReviewedOn","officialUrl")),"existing 21 rows mismatch")
    require(all(old[k]==by[k]["lastReviewedOn"] for k in old) and
            src["virtual"]["observations"]["hypotheticalDateConnectionOperations"]==32,"existing eight dates differ")
    return by,new,old

def render_fixture_site(root,src,ids,complete):
    by,new,old=non_scope(src)
    # Render only the existing public data/labels, never draft new prose.
    save(root/"site/data/not-included.json",src["seed"])
    for lang,readme,other,heading in (("en","README.md","README_ja.md","## Non-included"),
                                   ("ja","README_ja.md","README.md","## 非収録")):
        lines=[]
        for key in ids:
            r=by[key]
            if complete and key in new:
                line=new[key]["enLineRendered" if lang=="en" else "jaLineRendered"]
            else:
                date=("" if not complete else
                       (" (Last checked: "+r["lastReviewedOn"]+")" if lang=="en" else "（最終確認日: "+r["lastReviewedOn"]+"）"))
                line=f"- {r['displayName'][lang]} ({key}) — {r['reason'][lang]}{date} <{r['officialUrl']}>"
            lines.append(line)
        content=heading+"\n"+"\n".join(lines)+"\n"
        put(root/readme,(MARKER+"\n[fixture]("+other+")\n\n"+content).encode())
        opposite="ja" if lang=="en" else "en"
        page=(f'<html lang="{lang}"><head><meta name="robots" content="noindex"></head><body>'
              f'<a href="../{opposite}/index.html">fixture</a><pre>\n'+html.escape(content)+"\n</pre>")
        # Fixture anchors exist, but the URL hosts are never contacted.
        page+="".join(f'<a href="{html.escape(by[k]["officialUrl"],quote=True)}">{html.escape(k)}</a>' for k in ids)
        put(root/"site"/lang/"index.html",(page+"</body></html>").encode())

def initialize(root,src):
    _,ready,_=doc_scope(src)
    for s in ready:put(slot_file(root/"candidate-docs",s),(MARKER+" "+s["docId"]+"\n").encode())
    by,new,old=non_scope(src)
    render_fixture_site(root/"site-fixture",src,list(old),False)
    for name,pg in (("vector",15),("h3",16)):
        put(root/"mock-pg"/str(pg)/"share/extension"/(name+".control"),(MARKER+" prior bytes").encode())
    initial=src["phase"].actual_input()[2]["exactTargets"]
    save(root/"identity-fixture.json",[{**r["current"],"fixtureOnly":True} for r in initial])

def phase_b(root,src,prev):
    e=src["phase"].rehearse(src["phase"].FIXTURE)
    require(e["mockCompletedActions"]==23 and e["fixtureAfterRuntime"]["resolvedOriginalPendingActions"]==14
            and e["actualG1"]=="0/1" and e["actualPhaseB"]=="0/2","Phase B synthetic bridge mismatch")
    identities=e["mockFinalIdentityReadbacks"]
    save(root/"identity-fixture.json",identities)
    e["fixturePublicationInputs"]={"{{CLI_VERSION}}":"0.0.0","{{CLI_RELEASE_TAG}}":"cli-v0.0.0","{{RELEASE_TAG}}":"v0.0.0",
        "{{RELEASE_DATE}}":"2099-01-01","{{REVIEW_DATE}}":"2099-01-01","{{EFFECTIVE_DATE}}":"2099-01-01","{{GA_ID}}":"G-FIXTURE123"}
    save(root/"phase-b.json",e)
    return {"phaseProofSha256":sha((root/"phase-b.json").read_bytes()),"mockCompletedActions":23}

def registry(root,src,prev):
    f=src["full"];b=src["bridge"]
    proof=read_json(root/"phase-b.json")
    require(sha((root/"phase-b.json").read_bytes())==prev["phaseProofSha256"],"prior Phase B output digest mismatch")
    ids={x["fullName"]:x["repositoryId"] for x in proof["mockFinalIdentityReadbacks"] if x["visibility"]=="public"}
    require(ids=={"pgextwin/build":1512723678,"pgextwin/catalog":1512723737},"mock cutover identities mismatch")
    binding={"build":{"mockCutoverId":ids["pgextwin/build"],"syntheticRegistryId":f.REVIEW["build_repository_id"]},
             "catalog":{"mockCutoverId":ids["pgextwin/catalog"],"syntheticRegistryId":f.REVIEW["catalog_repository_id"]}}
    require(all(x["mockCutoverId"]!=x["syntheticRegistryId"] for x in binding.values()),"fixture IDs not isolated")
    values=proof["fixturePublicationInputs"]
    baseline=f.strict_json(f.ROOT/f.DATA);inventory=f.verify_baseline(baseline)
    central,assets=f.make_fixture(baseline)
    require(all(p["routes"][0]["release"]["version"]==values["{{CLI_VERSION}}"] for p in central["packages"]),"fixture registry/version link differs")
    bridge=b.generate()
    chosen={(x["row"]["name"],x["row"]["pgMajor"]):x for x in bridge["records"] if x["revision"]==1}
    require(len(bridge["records"])==6 and set(chosen)=={("vector",15),("h3",16)},"native bridge fixture scope differs")
    mapping={}
    for package in central["packages"]:
        name=package["name"]
        for a in package["routes"][0]["release"]["assets"]:
            key=(name,a["pgMajor"])
            if key in chosen:
                raw=base64.b64decode(chosen[key]["zipBase64"],validate=True)
                require(sha(raw)==chosen[key]["row"]["sha256"],"native bridge ZIP hash mismatch")
                assets[key]=raw;a.update(sha256=sha(raw),bytes=len(raw))
            raw=assets[key];path="assets/"+a["assetName"]
            put(file_path(root,path),raw)
            mapping[f"{name}|{key[1]}"]={"path":path,"sha256":sha(raw),"bytes":len(raw),"url":a["downloadUrl"]}
    raw=f.materialize_current(baseline,central,None,**f.REVIEW)
    require(len(inventory[1])==len(mapping)==296 and len(json.loads(raw)["packages"])==63,"synthetic registry roster mismatch")
    put(root/"registry-fixture.json",raw);save(root/"asset-fixture-map.json",mapping)
    save(root/"bridge-revision1.json",list(chosen.values()))
    save(root/"identity-role-fixture-binding.json",binding)
    return {"registrySha256":sha(raw),"assetsMapSha256":sha((root/"asset-fixture-map.json").read_bytes()),"slots":296,
            "syntheticRoleBinding":binding,"fixtureDocValues":values}

def feed(root,src,prev):
    f=src["full"]
    raw=(root/"registry-fixture.json").read_bytes()
    require(sha(raw)==prev["registrySha256"] and sha((root/"asset-fixture-map.json").read_bytes())==prev["assetsMapSha256"],"registry/asset link differs")
    payload=f.canonical(f.compile_feed(json.loads(raw),**f.COMPILE))
    rows=json.loads(payload)["items"];indexed={(x["name"],x["pgMajor"]):x for x in rows}
    bridge=read_json(root/"bridge-revision1.json")
    require(all(x["authenticatedFixtureFeedSha256"]==sha(payload) and indexed[(x["row"]["name"],x["row"]["pgMajor"])]==x["row"] for x in bridge),
            "native bridge and actual compiled fixture feed not the same bytes")
    instance=f.FullRosterOffline();envelope,pin=instance.ephemeral_envelope(payload)
    auth=instance.verified(envelope,pin)
    require(auth==payload and len(indexed)==296,"ephemeral fixture signature mismatch")
    put(root/"feed-fixture.json",auth)
    # Public test material only, in disposable workspace; no private key saved.
    save(root/"test-envelope.json",{"envelope":envelope,"publicPin":pin})
    assets=read_json(root/"asset-fixture-map.json")
    for (name,pg),row in indexed.items():
        a=assets[f"{name}|{pg}"]
        require(a["sha256"]==row["sha256"] and a["url"]==row["downloadUrl"],"feed asset binding mismatch")
        v=f.connector.verify_real_feed(root/"feed-fixture.json",asset_path=file_path(root,a["path"]),extension=name,pg_major=pg)
        require(v["assetVerification"]["matched"] and not v["publicationAuthorized"] and not v["installAuthorized"],"fixture asset verification failed")
    return {"feedSha256":sha(auth),"slotsVerified":len(indexed),"ephemeralTestSignatureVerified":True,"fixtureDocValues":prev["fixtureDocValues"]}

def fixture_install_rollback(root,record,download):
    # This is intentionally NOT the Windows/native --apply implementation.
    sub=root/"mock-pg"/str(record["row"]["pgMajor"]);before=snapshot(sub)
    raw=download.read_bytes()
    require(sha(raw)==record["row"]["sha256"],"fixture install downloaded ZIP changed")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None and set(z.namelist())==set(record["members"]),"fixture ZIP members differ")
        for name in z.namelist():
            require(name.startswith("share/extension/"),"fixture member out of scope")
            data=z.read(name)
            require(sha(data)==record["members"][name],"fixture ZIP member hash mismatch")
            put(file_path(sub,name),data)
    require(all(sha(file_path(sub,name).read_bytes())==h for name,h in record["members"].items()),"fixture install readback mismatch")
    require(snapshot(sub)!=before,"fixture apply had no effect")
    restore(sub,before)
    return {"pgMajor":record["row"]["pgMajor"],"extension":record["row"]["name"],
            "fixtureMemberWrites":len(record["members"]),"fixtureRollbackExact":True,"nativeApplyExecuted":False}

def cli(root,src,prev):
    f=src["full"];path=root/"feed-fixture.json";env=read_json(root/"test-envelope.json")
    require(sha(path.read_bytes())==prev["feedSha256"],"feed digest differs")
    # A fixed fixture route maps the existing public URL to these local bytes;
    # no request is made to that URL.
    route={FIXED_URL:path.read_bytes()}
    require(f.FullRosterOffline().verified(env["envelope"],env["publicPin"])==route[FIXED_URL],"fixture fixed URL signature differs")
    listed=f.connector.list_real_feed(path)
    require((listed["extensionCount"],listed["packageCount"])==(63,296),"fixture list differs")
    assets=read_json(root/"asset-fixture-map.json");records=read_json(root/"bridge-revision1.json")
    results=[]
    for record in records:
        row=record["row"];a=assets[f"{row['name']}|{row['pgMajor']}"]
        def local_fetch(url,destination,**kwargs):
            require(url==a["url"],"fixture transport URL differs")
            raw=file_path(root,a["path"]).read_bytes()
            require(sha(raw)==a["sha256"],"fixture transport bytes differ")
            put(destination,raw)
            return {"url":url}
        out=root/"downloads"/str(row["pgMajor"])
        with patch.object(f.connector,"fetch_candidate_file",side_effect=local_fetch):
            d=f.connector.download_from_real_feed(path,extension=row["name"],pg_major=row["pgMajor"],dest_dir=out)
        require(d["actualSha256"]==row["sha256"],"download SHA differs")
        downloaded=file_path(out,row["assetName"])
        require(f.connector.verify_real_feed(path,asset_path=downloaded,extension=row["name"],pg_major=row["pgMajor"])["assetVerification"]["matched"],"download verification failed")
        results.append(fixture_install_rollback(root,record,downloaded))
    require(len(results)==2 and all(x["fixtureRollbackExact"] for x in results),"fixture install/rollback incomplete")
    save(root/"cli-fixture-result.json",{"feedSha256":prev["feedSha256"],"fixtureStages":["list","download","verify","apply_simulation","fixed_url_test_signature","rollback_simulation"],
          "results":results,"priorNativeWindowsEvidence":src["windows"],"nativeWindowsReexecuted":False,
          "fixtureDocValues":prev["fixtureDocValues"]})
    return {"cliResultSha256":sha((root/"cli-fixture-result.json").read_bytes()),"fixtureCliStages":6,
            "downloadVerifiedSlots":2,"fixtureInstallRollbackSlots":2,"realCliApplyExecuted":False}

def docs_candidate(root,src,prev):
    require(sha((root/"cli-fixture-result.json").read_bytes())==prev["cliResultSha256"],"CLI to docs binding differs")
    slots,ready,pending=doc_scope(src);spec=src["spec"];engine=src["doc_engine"]
    template=root/"doc-fixture-templates";out=root/"candidate-docs"
    for d in spec["documents"]:
        put(template/(d["docId"]+".md"),(MARKER+" "+d["docId"]+"\n"+"\n".join(d["requiredTokens"])+"\n").encode())
    # Only synthetic conformant values, never an actual Release/date/GA ID.
    values=read_json(root/"cli-fixture-result.json")["fixtureDocValues"]
    require(set(values)==set(spec["pendingTokens"]),"fixture doc values do not match existing token set")
    wave_a={k:v for k,v in values.items() if k!="{{GA_ID}}"}
    a=engine.apply_ready_documents(spec,wave_a,template,out)
    require((a["appliedDocuments"],a["appliedPlacements"],a["blockedDocuments"])==(6,8,2),"fixture Wave A mismatch")
    # Reuse the existing renderer on the two Wave B documents only.
    wave_b=copy.deepcopy(spec);wave_b["documents"]=[d for d in spec["documents"] if d["wave"]=="wave_b_post_cutover_seo"]
    b=engine.apply_ready_documents(wave_b,values,template,out)
    require((b["appliedDocuments"],b["appliedPlacements"],b["blockedDocuments"])==(2,2,0),"fixture Wave B mismatch")
    hashes={}
    for s in slots:
        raw=slot_file(out,s).read_bytes()
        require(MARKER.encode() in raw and b"{{" not in raw,"fixture docs marker or token mismatch")
        hashes[s["slotId"]]=sha(raw)
    save(root/"doc-fixture-hashes.json",hashes)
    return {"docs":68,"placements":84,"waveA":(6,8),"waveB":(2,2),"docHashesSha256":sha((root/"doc-fixture-hashes.json").read_bytes()),"genuineValuesInjected":False}

def clean_docs(root,src,prev):
    require(sha((root/"doc-fixture-hashes.json").read_bytes())==prev["docHashesSha256"],"candidate doc hash binding differs")
    hashes=read_json(root/"doc-fixture-hashes.json");slots,_,_=doc_scope(src)
    for s in slots:
        raw=slot_file(root/"candidate-docs",s).read_bytes()
        require(sha(raw)==hashes[s["slotId"]],"candidate fixture changed before clean copy")
        put(slot_file(root/"clean-docs-fixture",s),raw)
    require(all(sha(slot_file(root/"clean-docs-fixture",s).read_bytes())==hashes[s["slotId"]] for s in slots),"clean copy hash mismatch")
    return {"docs":68,"placements":84,"cleanTreeSha256":tree_digest(snapshot(root/"clean-docs-fixture"))}

def nonincluded(root,src,prev):
    require(tree_digest(snapshot(root/"clean-docs-fixture"))==prev["cleanTreeSha256"],"clean to site binding differs")
    by,new,old=non_scope(src)
    # Existing 21 recorded lines + 8 canonical recorded dates, in the
    # disposable display tree. This is not applying real HTML or a real patch.
    render_fixture_site(root/"site-fixture",src,list(by),True)
    audit=src["audit"].audit_catalog(root/"site-fixture");t=audit["totals"]
    require(t["rowsChecked"]==116 and t["enRowsChecked"]==t["jaRowsChecked"]==58 and
            all(t[k]==0 for k in ("missingIdCount","missingLastReviewedOnCount","missingOfficialUrlCount","fieldMismatchCount",
                "duplicateIdCount","duplicateDisplayNameCount","enJaCounterpartLinkMissingCount","enJaCounterpartLinkBrokenCount","htmlTagErrorCount",
                "markdownFenceOrEmptyLinkErrorCount")),"synthetic EN/JA display differs")
    save(root/"site-fixture-result.json",{"totals":t,"fixtureOnly":True})
    return {"fixtureDisplayed":29,"newFixtureDisplayed":21,"surfaceRows":116,
            "fiveFieldMatches":580,"siteTreeSha256":tree_digest(snapshot(root/"site-fixture"))}

def external(root,src,prev):
    require(tree_digest(snapshot(root/"site-fixture"))==prev["siteTreeSha256"],"site to exterior fixture differs")
    tracks=src["ext"]["tracks"]
    require([x["id"] for x in tracks]==["UNAUTH_SITE_AND_README","RELEASE_AND_SIGNED_FEED","WINDOWS_FRESH_INSTALL_E2E"]
            and all(len(x["executionSteps"])==5 for x in tracks),"existing external track scope differs")
    # Fresh local read-only checks, not external requests or a new Windows run.
    audit=src["audit"].audit_catalog(root/"site-fixture")
    require(audit["totals"]["rowsChecked"]==116 and audit["totals"]["fieldMismatchCount"]==0,"fixture site/readme readback differs")
    f=src["full"];env=read_json(root/"test-envelope.json");raw=(root/"feed-fixture.json").read_bytes()
    require(f.FullRosterOffline().verified(env["envelope"],env["publicPin"])==raw,"external fixture test signature differs")
    r=read_json(root/"cli-fixture-result.json")
    require(r["feedSha256"]==sha(raw) and all(x["fixtureRollbackExact"] for x in r["results"])
            and all(not x["nativeApplyExecuted"] for x in r["results"]),"external fixture install/rollback evidence differs")
    result={"fixtureTrackIds":[x["id"] for x in tracks],"fixtureTrackChecks":3,"actualExternalVerification":False,
            "nativeWindowsReexecuted":False,"priorWindowsRunMetadataMatches":src["windows"]["runMetadataMatches"]}
    save(root/"external-fixture-result.json",result)
    return result

FUNCTIONS=(phase_b,registry,feed,cli,docs_candidate,clean_docs,nonincluded,external)

class InjectedFailure(RuntimeError):pass

def run_sequence(src,fail_after=None):
    require(fail_after is None or fail_after in STAGES,"only known fixture failure point accepted")
    with tempfile.TemporaryDirectory(prefix="approval-day-disposable-fixture-") as td:
        root=Path(td);initialize(root,src)
        initial=snapshot(root);initial_sha=tree_digest(initial)
        results=[];prior=None;last=initial_sha
        try:
            with (patch("urllib.request.OpenerDirector.open",side_effect=AssertionError("no network in fixture")),
                  patch("socket.create_connection",side_effect=AssertionError("no network in fixture"))):
                for name,fn in zip(STAGES,FUNCTIONS):
                    before=tree_digest(snapshot(root))
                    require(before==last,"previous stage output tree digest changed")
                    result=fn(root,src,prior)
                    after=tree_digest(snapshot(root))
                    require(before!=after,"fixture stage did not produce an output")
                    results.append({"stage":name,"inputTreeSha256":before,"outputTreeSha256":after,"result":result})
                    last=after;prior=result
                    if name==fail_after:raise InjectedFailure(name)
        except InjectedFailure:
            restore(root,initial)
            return {"mode":MARKER,"status":"fixture_failure_restored","failedStage":fail_after,
                    "attemptedStages":[x["stage"] for x in results],"rollbackExact":snapshot(root)==initial,
                    "initialTreeSha256":initial_sha,"restoredTreeSha256":tree_digest(snapshot(root)),
                    "actual":ACTUAL.copy()}
        except Exception:
            restore(root,initial)
            raise
        return {"mode":MARKER,"status":"all_synthetic_stages_passed","stages":results,
                "chainMatches":all(a["outputTreeSha256"]==b["inputTreeSha256"] for a,b in zip(results,results[1:])),
                "sourceFilesMatched":src["pinnedFiles"],"sourceGroupsMatched":src["pinnedSourceGroups"],
                "nativeWindowsReexecuted":False,"actual":ACTUAL.copy(),"actualOperationsExecuted":False,
                "newFormalConditionsOrDenominatorsAdded":0}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fixture-only",required=True,action="store_true")
    p.add_argument("--bundle-root",required=True,type=Path)
    args=p.parse_args(argv)
    with prepared(args.bundle_root) as src:
        print(json.dumps(run_sequence(src),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
