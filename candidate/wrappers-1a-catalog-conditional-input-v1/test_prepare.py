#!/usr/bin/env python3
"""Local test fixtures only. No production/registry evidence is fabricated or saved."""
import argparse
import copy
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

def run(*args, cwd=None, env=None):
    return subprocess.check_output(list(map(str,args)),cwd=cwd,text=True,env=env)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--catalog",type=Path,required=True)
    p.add_argument("--combined-site-patch",type=Path)
    a=p.parse_args()
    root=a.catalog.resolve()
    script=Path(__file__).with_name("prepare.py")
    majors=[15,16,17,18]
    observed=json.loads(run(sys.executable,"-B",script,"--catalog",root))
    assert observed["current"]["centralExtensions"]==78 and observed["current"]["centralSlots"]==347
    assert observed["current"]["nonIncludedTotal"]==23 and observed["current"]["inProgress"]==["pgsodium","wrappers"]
    assert observed["current"]["selectedFeedItems"]==369 and observed["current"]["officialWatch"]==5
    assert observed["conditional1AOnly"]==dict(centralExtensions=79,centralSlots=351,nonIncludedTotal=22,inProgress=["pgsodium"],selectedFeedItemsIfApproved=373)
    with tempfile.TemporaryDirectory(prefix="wrapper-catalog-tests-") as tmp:
        t=Path(tmp)
        env={**os.environ,"GIT_AUTHOR_NAME":"Fixture","GIT_AUTHOR_EMAIL":"fixture@example.invalid",
             "GIT_COMMITTER_NAME":"Fixture","GIT_COMMITTER_EMAIL":"fixture@example.invalid"}
        # Synthetic Git object and package metadata exercise the offline tools only.
        # Never reuse these placeholder review/asset values outside this temp directory.
        build=t/"synthetic-build";build.mkdir();run("git","init","-q",build)
        mf=build/"extensions/wrappers/extension.json";mf.parent.mkdir(parents=True)
        mf.write_text(json.dumps({"name":"wrappers","upstream":{"version":"0.6.4","commit":"1f5b3f6905bd5b2c5d0299957c374994297cf373"},"postgresql":{"majors":majors}}))
        run("git","add",".",cwd=build);run("git","-c","commit.gpgsign=false","commit","-qm","Synthetic test only",cwd=build,env=env)
        reg=json.loads((root/"registry/current.json").read_bytes())
        pkg=copy.deepcopy(next(q for q in reg["packages"] if q["name"]=="hypopg"))
        pkg["name"]="wrappers";pkg["displayName"]="Fixture";pkg["summary"]="Fixture only"
        pkg["routes"]=pkg["routes"][:1];r=pkg["routes"][0];r["pgMajors"]=majors
        rel=r["release"];rel["version"]="0.6.4";rel["packagingRevision"]=1;rel["license"]="Apache-2.0"
        tag="wrappers/v0.6.4-windows.1";prefix="https://github.com/pgextwin/build/releases/download/"+tag+"/"
        rel["assets"]=[dict(aliases=[],architecture="x64",assetId=900000001+i,assetKind="zip",
            assetName=f"wrappers-v0.6.4-pg{pg}-windows-x64.zip",bytes=123,downloadUrl=prefix+f"wrappers-v0.6.4-pg{pg}-windows-x64.zip",
            pgMajor=pg,releaseId=900000000,releaseTag=tag,repositoryId=1512723678,sha256="1"*64,zipProfile="standard") for i,pg in enumerate(majors)]
        rel["evidenceRefs"]=[dict(kind=k,sha256="2"*64,url=prefix+"TEST-"+k) for k in ["license","provenance","sbom"]]
        spec=importlib.util.spec_from_file_location("compile_feed_fixture",root/"tools/registry-v1/compile_feed.py")
        mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
        provider=next(x for x in reg["providers"] if x["id"]==r["providerId"])
        rel["approval"]=dict(status="approved",reviewedBy="fixture-only",reviewedAt="2026-12-31",reviewDigest=None)
        rel["approval"]["reviewDigest"]=mod.compute_approval_binding("wrappers",provider,r)
        fixture={"ownerSelection":"1A","ownerSelectionConfirmed":True,"approvedPackage":pkg,
                 "productionBuildCommit":run("git","rev-parse","HEAD",cwd=build).strip(),
                 "productionBuildManifestBlob":run("git","rev-parse","HEAD:extensions/wrappers/extension.json",cwd=build).strip(),
                 "reviewedSite":{"meta":{"officialUrl":"https://github.com/supabase/wrappers","upstreamUpdatedOn":"2026-12-31","packagePublishedOn":"2026-12-31","hasPatches":False},
                 "summaryJa":"テスト専用","legacyCategories":["integration-fdw"],
                 "limitations":{"en":"Fixture only: auth0_fdw standalone (PG15-18).","ja":"テスト専用: auth0_fdw 単体（PG15-18）限定。"},
                 "catalogSummary":{"summary_en":"Fixture only: auth0_fdw standalone build of Supabase Wrappers.","summary_ja":"テスト専用: Supabase Wrappers の auth0_fdw 単体構成。"}}}
        f=t/"synthetic-input.json";f.write_text(json.dumps(fixture))
        bad=t/"unapproved.json";bad.write_text(json.dumps(dict(fixture,ownerSelectionConfirmed=False)))
        reject=subprocess.run([sys.executable,"-B",str(script),"--catalog",str(root),"--build",str(build),"--completed-input",str(bad),"--output",str(t/"rejected")],capture_output=True)
        assert reject.returncode and not (t/"rejected").exists()
        for neg_name, mut in [
            ("missing-limitations", lambda d: d["reviewedSite"].__setitem__("limitations", None)),
            ("generic-limitations-no-auth0", lambda d: d["reviewedSite"].__setitem__("limitations", {"en": "Fixture only", "ja": "テスト専用"})),
            ("missing-catalog-summary", lambda d: d["reviewedSite"].__setitem__("catalogSummary", None)),
            ("catalog-summary-en-no-auth0", lambda d: d["reviewedSite"]["catalogSummary"].__setitem__("summary_en", "Fixture only")),
            ("catalog-summary-ja-no-auth0", lambda d: d["reviewedSite"]["catalogSummary"].__setitem__("summary_ja", "テスト専用")),
            ("catalog-summary-both-no-auth0", lambda d: d["reviewedSite"].__setitem__("catalogSummary", {"summary_en": "Fixture only", "summary_ja": "テスト専用"})),
        ]:
            neg_doc = copy.deepcopy(fixture)
            mut(neg_doc)
            neg_in = t / f"{neg_name}.json"
            neg_in.write_text(json.dumps(neg_doc))
            neg_out = t / f"rejected-{neg_name}"
            neg_r = subprocess.run([sys.executable,"-B",str(script),"--catalog",str(root),"--build",str(build),"--completed-input",str(neg_in),"--output",str(neg_out)],capture_output=True)
            assert neg_r.returncode and not neg_out.exists(), f"{neg_name} should fail-closed"
            if neg_name.startswith("catalog-summary-"):
                assert b"1A auth0_fdw standalone reviewed catalog summary" in neg_r.stderr, neg_name
                print(neg_name+": fail-closed; output absent")
        roots=[("current",root)]
        if a.combined_site_patch:
            patched=t/"site-preview"
            run("git","clone","-q","--shared",root,patched)
            run("git","apply","--check",a.combined_site_patch.resolve(),cwd=patched)
            run("git","apply",a.combined_site_patch.resolve(),cwd=patched)
            roots.append(("combined-site-patch",patched))
        for label,base in roots:
            out=t/("output-"+label)
            print(run(sys.executable,"-B",script,"--catalog",base,"--build",build,"--completed-input",f,"--output",out))
            new=json.loads((out/"site/data/not-included.json").read_bytes())
            old=json.loads((base/"site/data/not-included.json").read_bytes())
            assert new["items"]==[x for x in old["items"] if x["id"]!="wrappers"]
            matrix=json.loads((out/"site/data/central-preview.json").read_bytes())
            assert matrix["matrix"]["wrappers"]==majors and len(matrix["matrix"])==79
            for lang in ["en","ja"]:
                html=(out/f"site/{lang}/index.html").read_text()
                assert re.search(r'data-name="wrappers" data-origin="central"(?: data-origins="[^"]*")? data-pg="15 16 17 18"',html)
                ongoing=(out/f"site/{lang}/in-progress.html").read_text()
                excluded=(out/f"site/{lang}/not-included.html").read_text()
                assert 'data-id="pgsodium"' in ongoing and 'data-id="wrappers"' not in ongoing
                assert len(re.findall(r'data-id="([A-Za-z0-9_]+)"',excluded))==22
            for rel in ["site/en/docs/faq.md","site/ja/docs/faq.md","site/en/docs/terms.md","site/ja/docs/terms.md",
                        "docs/website/website-copy-en.md","docs/website/website-copy-ja.md",".github/ISSUE_TEMPLATE/feature_request_en.md",
                        "site/en/docs/faq.html","site/ja/docs/faq.html","site/en/docs/terms.html","site/ja/docs/terms.html"]:
                txt=(out/rel).read_text(encoding="utf-8")
                assert re.search(r"(?<!\d)22(?!\d)",txt),f"{rel} missing 22"
                assert not re.search(r"(?<!\d)23(?!\d)",txt),f"{rel} still contains stale 23"
            lim_out=json.loads((out/"site/data/package-limitations.json").read_bytes())
            assert "auth0_fdw" in lim_out["packages"]["wrappers"]["en"] and "auth0_fdw" in lim_out["packages"]["wrappers"]["ja"]
            csum_out=json.loads((out/"site/data/catalog-summaries.json").read_bytes())
            wsum=next(x for x in csum_out["items"] if x["id"]=="wrappers")
            assert wsum["summary_en"]==fixture["reviewedSite"]["catalogSummary"]["summary_en"]
            assert wsum["summary_ja"]==fixture["reviewedSite"]["catalogSummary"]["summary_ja"]
            for path in ["registry/current.pending.json","tools/registry-v1/inventory-review-baseline.json","site/data/official-watch.json"]:
                assert not (out/path).exists(),path
            print(label+": conditional overlay exact; existing live and historical check invocations passed")
        assert run("git","status","--porcelain",cwd=root)==""
    print("fixture-only verification complete; no actual catalog or release inputs written")
if __name__=="__main__":
    main()
