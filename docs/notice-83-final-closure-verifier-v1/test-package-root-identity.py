#!/usr/bin/env python3
"""Offline NOTICE component target/root identity regression.

Uses exact #601/#617/#628 input bytes, the existing in-memory fixture harness,
and four already retained pg_cron originals. Changed ZIPs and sidecars are
synthetic in memory; no new package, final-producer proof or actual operation.
"""
import argparse,ast,copy,hashlib,io,json,pathlib,types,zipfile

PARENT="1b36e58218123a6e2a2ff12d59c21809813b4887"
LEGACY="8e1bb562b9bd7d608ad27e345d6a56b072258f46"
HARNESS="3dec7a8514da08cd6072ab0394b44a30a968b0f3"
PROVIDER_LOCK="554bb8a4c206d691081a7144232e9e1343536114"
MANIFEST="0853ad186a01b68d21daf71e7c64f6d87d75a338"
SCHEMA="4037e41cb0fe660b1ba9b2d8bfdbdb7ddb9a1e06"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def blob(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def js(x):return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def module(name,raw):
    m=types.ModuleType(name);exec(compile(raw,name+".py","exec"),m.__dict__);return m
def run(parent,new,legacy,harness,spec_raw,ref_raw,schema_raw,provider_raw,manifest_raw,actual_dirs):
    assert blob(parent)==PARENT and blob(legacy)==LEGACY and blob(harness)==HARNESS
    assert blob(provider_raw)==PROVIDER_LOCK and blob(manifest_raw)==MANIFEST and blob(schema_raw)==SCHEMA
    old=module("parent628",parent);fix=module("fixed",new);legacy_mod=module("legacy617",legacy);h=module("prior_harness",harness)
    spec=old.parse_json_bytes(spec_raw)
    source_schema=json.loads(schema_raw)
    package=source_schema["properties"]["package"]
    assert set(package["required"])=={"name","platform","architecture"}
    assert package["properties"]["platform"]=={"const":"windows"} and package["properties"]["architecture"]=={"const":"x64"}
    assert source_schema["properties"]["upstream"]["properties"]["version"]["type"]=="string"
    groups={};detail={}
    def check(group,label,ok):
        assert ok,(group,label);groups.setdefault(group,[]).append(label)
    a,af=old.reviewed_reference(spec,spec_raw,ref_raw,None)
    b,bf=fix.reviewed_reference(spec,spec_raw,ref_raw,None)
    check("unchangedLockedScope","exact #601/#617 reference 83/17/33",a==b and not af and not bf and len(a)==83
        and len(spec["groups"])==17 and sum(len(g["sources"]) for g in spec["groups"])==33)
    for m in (old,fix,legacy_mod):
        m.Path=h.VPath;m.tempfile=types.SimpleNamespace(TemporaryDirectory=h.VT)
    # One small complete *fixture* with both original proof routes.
    def evaluate(mod,change_info=None,change_doc=None,sidecar_mode="local",old_proof=True,notice_change=False):
        root=h.VPath("/virtual");h.VPath.files={};h.VPath.dirs={"/virtual"}
        b,s,d,z,r=[root/k for k in ("base","sel","src","zip","retained")]
        for q in (b,s,d,z,r):q.mkdir()
        license=b"FIXTURE LICENSE";delta=b"FIXTURE NOTICE";opt=b"FIXTURE OPTIONAL"
        bm={"upstream":{"repository":"fixture/demo","version":"1.0","commit":"a"*40},
            "postgresql":{"majors":[18]},"license":{"verifyAgainstUpstream":True,"files":[]},
            "packaging":{"files":[{"source":"build","path":"demo.dll","destination":"lib/demo.dll","targets":["install","zip"]},
                {"source":"license","path":"licenses/LICENSE","destination":"LICENSE","targets":["zip"]},
                {"source":"license","path":"licenses/OPTIONAL","destination":"OPTIONAL","targets":["zip"],"optional":True}]}}
        sm=copy.deepcopy(bm);sm["packaging"]["files"].append({"source":"license","path":"licenses/NOTICE","destination":"NOTICE","targets":["zip"]})
        sm["license"]["files"].append({"repositoryPath":"licenses/NOTICE","sha256":sha(delta)})
        br=js(bm);sr=js(sm);(b/"demo.json").write_bytes(br);(s/"demo.json").write_bytes(sr);(d/"demo__NOTICE").write_bytes(delta)
        lock={"groups":[{"extension":"demo","baselineManifestSha256":sha(br),"manifestBlob":blob(sr),"majors":[18],
            "sources":[{"destination":"NOTICE","majors":[18],"sourceKind":"license","path":"licenses/NOTICE",
                "blob":blob(delta),"bytes":len(delta),"sha256":sha(delta),"manifestPin":sha(delta)}]}]}
        orig={"lib/demo.dll":b"fixture","LICENSE":license,"OPTIONAL":opt}
        original=mod.make_deterministic_zip(orig)
        ref=[{"slot":"demo|18","zip":{"outer":mod.desc_bytes(original)},"actualZipAudit":{"unchangedSupplementedFromRepo":{}},
            "closureProof":{"referenceFullNoticeSliceWithRepoSupplementDescriptor":{"slice":mod.desc_bytes(
                mod.make_deterministic_zip({"LICENSE":license,"OPTIONAL":opt,"NOTICE":delta})), "memberCount":3}}}]
        name="demo-pg18.zip";(r/name).write_bytes(original)
        info={"package":{"name":"demo","platform":"windows","architecture":"x64"},
            "postgresql":{"major":18},"upstream":{"version":"1.0","commit":"a"*40}}
        if change_info: change_info(info)
        entries={**orig,"NOTICE":b"wrong" if notice_change else delta,"PACKAGE-INFO.json":js(info)}
        candidate=mod.make_deterministic_zip(entries);digest=sha(candidate);(z/name).write_bytes(candidate)
        doc={"spdxVersion":"SPDX-2.3","dataLicense":"CC0-1.0","SPDXID":"SPDXRef-DOCUMENT",
            "documentNamespace":"urn:fixture:notice","creationInfo":{"creators":["Tool: syft-1.54.1"]},
            "documentDescribes":["SPDXRef-root"],"packages":[{"SPDXID":"SPDXRef-root","name":"demo-pg18",
                "versionInfo":"1.0","supplier":"Organization: pgextwin","checksums":[{"algorithm":"SHA256","checksumValue":digest}]}]}
        if change_doc:change_doc(doc)
        side_name=doc["packages"][0]["name"]+".zip" if sidecar_mode=="transport_alias" else name
        (z/(name+".sha256")).write_text(digest+("" if sidecar_mode=="hash_only" else "  "+side_name)+"\n")
        (z/"demo-pg18.spdx.json").write_bytes(js(doc))
        result,rows=mod.verify_all_slots(lock,b,s,d,z,mode="final-closure",
            retained_zip_dir=r if old_proof else None,fixture_reference=ref)
        proof=rows[0]["closureProof"]
        assert result["governance"]["fixtureOnly"] and result["counts"]["finalProductionZipClosedSlots"]==0
        assert mod.exit_for("final-closure",result["governance"]["status"])==2
        return {"component":result["counts"]["finalNoticeComponentMatchedSlots"],
            "sameZipChecksum":proof["sidecarStatus"]["sha256SidecarOk"],"linkedSpdx":proof["sidecarStatus"]["sbomSidecarLinked"],
            "unchangedProof":proof["unchangedByteProof"]["state"],"formal":0,"final":0}
    def paired(**kwargs):return evaluate(old,**kwargs),evaluate(fix,**kwargs)
    mutations=[
      ("wrong package platform",dict(change_info=lambda i:i["package"].update(platform="linux"))),
      ("wrong package architecture",dict(change_info=lambda i:i["package"].update(architecture="arm64"))),
      ("missing package platform",dict(change_info=lambda i:i["package"].pop("platform"))),
      ("missing package architecture",dict(change_info=lambda i:i["package"].pop("architecture"))),
      ("numeric PACKAGE-INFO version",dict(change_info=lambda i:i["upstream"].update(version=1.0))),
      ("root SPDXID also declared by unrelated package",dict(change_doc=lambda doc:doc["packages"].append({"SPDXID":"SPDXRef-root","name":"unrelated-dependency"}))),
      ("root SPDXID also declared by file",dict(change_doc=lambda doc:doc.update(files=[{"SPDXID":"SPDXRef-root","fileName":"fixture.txt"}]))),
      ("root SPDXID also declared by snippet",dict(change_doc=lambda doc:doc.update(snippets=[{"SPDXID":"SPDXRef-root"}]))),
      ("package SPDXID aliases document",dict(change_doc=lambda doc:(doc["packages"][0].update(SPDXID="SPDXRef-DOCUMENT"),doc.update(documentDescribes=["SPDXRef-DOCUMENT"])))),
      ("malformed optional file element collection",dict(change_doc=lambda doc:doc.update(files={"SPDXID":"SPDXRef-root"}))),
      ("malformed optional snippet element collection",dict(change_doc=lambda doc:doc.update(snippets={"SPDXID":"SPDXRef-root"}))),
    ]
    for label,args in mutations:
        a,b=paired(**args);detail[label]={"prior":a,"corrected":b}
        check("oldIncorrectComponentMatched",label,a["component"]==1 and a["sameZipChecksum"] and a["linkedSpdx"] and a["final"]==0)
        check("correctedComponentNotMatched",label,b["component"]==0 and b["sameZipChecksum"] and not b["linkedSpdx"] and b["final"]==0)
    def related(doc):
        doc.pop("documentDescribes");doc["relationships"]=[{"spdxElementId":"SPDXRef-DOCUMENT","relationshipType":"DESCRIBES","relatedSpdxElement":"SPDXRef-root"}]
        doc["packages"].append({"SPDXID":"SPDXRef-dependency","name":"dependency"})
        doc["files"]=[{"SPDXID":"SPDXRef-file","fileName":"fixture.txt"}];doc["snippets"]=[{"SPDXID":"SPDXRef-snippet"}]
    for label,args in [
       ("canonical target and root",{}),("pinned reference slice",dict(old_proof=False)),
       ("DESCRIBES relationship and distinct element IDs",dict(change_doc=related)),
       ("allowed renamed local transport",dict(change_doc=lambda d:d["packages"][0].update(name="demo-v1.0-pg18-windows-x64"),sidecar_mode="transport_alias")),
       ("hash-only checksum",dict(sidecar_mode="hash_only"))]:
        a,b=paired(**args);check("normalFixture",label,a==b and b["component"]==1)
    for label,args in [
        ("wrong PostgreSQL major",dict(change_info=lambda i:i["postgresql"].update(major=17))),
        ("wrong upstream commit",dict(change_info=lambda i:i["upstream"].update(commit="b"*40))),
        ("wrong SPDX archive checksum",dict(change_doc=lambda d:d["packages"][0]["checksums"][0].update(checksumValue="0"*64))),
        ("second described same-name root",dict(change_doc=lambda d:d["packages"].append(copy.deepcopy(d["packages"][0])))),
        ("selected NOTICE changed",dict(notice_change=True))]:
        a,b=paired(**args);check("existingRefusal",label,a==b and b["component"]==0)
    # Exact parent regression, plus the old #617 reproduction suite from
    # the original #628 harness. No new actual retained #617 ZIP fetch.
    before=old.run_self_test();after=fix.run_self_test()
    check("prior628SelfTests","all existing fixture cases unchanged",before==after and before["selfTest"]=="PASS"
        and len(before["componentCases"])==25 and len(before["negativeCases"])==7)
    h.old=legacy_mod;legacy_self=legacy_mod.run_self_test();old_repro=h.oldcases()
    assert legacy_self["selfTest"]=="PASS"
    expected={"altered_unchanged_and_unlinked_sbom_old_count":1,
      "arbitrary_one_slot_retained_claim":"PASS_83_RETAINED_AUDIT_78_DIRECT_83_WITH_REPO_LICENSE_SUPPLEMENT_FINAL_0_OF_83_HOLD",
      "duplicate_json_old_accepted":True,"duplicate_spec_old_slot_count":2,"empty_checksum_old_exception":"IndexError",
      "file_dir_collision_old_accepted":True,"missing_both_sidecars_old_count":1,
      "missing_retained_zip_old_status":"PASS_83_RETAINED_AUDIT_78_DIRECT_83_WITH_REPO_LICENSE_SUPPLEMENT_FINAL_0_OF_83_HOLD",
      "prefix_collision_old_accepted":True,"unsafe_directory_old_accepted":True,"wrong_supplement_old_count":1}
    check("prior617Reproduction","existing #617 11 observed defects identical",old_repro==expected)
    # Old actual pg_cron prior bytes only (not #617 official retained release
    # corpus or new final package). Manifest is the exact #601 baseline pin.
    manifest=json.loads(manifest_raw);g=next(x for x in spec["groups"] if x["extension"]=="pg_cron")
    assert sha(manifest_raw)==g["baselineManifestSha256"]
    providers=json.loads(provider_raw)["retainedBridgeLock"]["providers"]
    actual=0
    for row in providers:
        if not row["provider_slot_key"].startswith("pg_cron|"):continue
        raw=None
        for directory in actual_dirs:
            for path in directory.glob("*"+str(row["retained_artifact_id"])+"*.zip"):
                if path.is_file() and not path.is_symlink() and path.stat().st_size==row["outer_bytes"]:
                    data=path.read_bytes()
                    if sha(data)==row["outer_sha256"]:raw=data;break
            if raw is not None:break
        assert raw is not None,"exact retained pg_cron original missing"
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            name=row["inner_path"];inner=z.read(name);assert len(inner)==row["inner_bytes"] and sha(inner)==row["inner_sha256"]
            sbom=z.read(name[:-4]+".spdx.json")
            checks=[line for line in z.read("SHA256SUMS.txt").splitlines() if line.split() and line.split()[-1].lstrip(b"*")==name.encode()]
            assert len(checks)==1 and checks[0].split()[0].decode().lower()==sha(inner)
        members=old.read_zip_entries(inner);pg=int(row["provider_slot_key"].split("|")[1])
        a=old.verify_checksum_and_spdx(checks[0],sbom,sha(inner),name,"pg_cron",pg,manifest,members)
        b=fix.verify_checksum_and_spdx(checks[0],sbom,sha(inner),name,"pg_cron",pg,manifest,members)
        check("actualRetainedSidecarRegression",row["provider_slot_key"],a==b=={"sha256SidecarOk":True,"sbomSidecarLinked":True})
        actual+=1
    assert actual==4
    def functions(source):
        return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)}
    a,b=functions(parent),functions(new)
    check("unchangedContract","only component identity and fixture example changed",
          set(a)==set(b) and {k for k in a if a[k]!=b[k]}=={"verify_checksum_and_spdx","run_self_test"})
    return {"status":"PASS_OFFLINE_NOTICE_TARGET_ROOT_ID_ONLY","passed":sum(map(len,groups.values())),
        "counts":{k:len(v) for k,v in groups.items()},"cases":groups,"componentCounterexamples":detail,
        "prior628SelfTest":after,"prior617Reproductions":old_repro,
        "actualRetainedOldSidecarsReviewed":actual,"exactNoticeSlots":83,
        "newActualFinalProductionNoticeClosed":0,"formalBindingCount":0,"dispatches":0}
def main():
    p=argparse.ArgumentParser()
    for n in ("prior","corrected","legacy617","prior-harness","input-lock","retained-reference-index",
              "package-info-schema","provider-lock","cron-baseline-manifest"):
        p.add_argument("--"+n,type=pathlib.Path,required=True)
    p.add_argument("--retained-dir",type=pathlib.Path,action="append",default=[])
    a=p.parse_args();print(json.dumps(run(a.prior.read_bytes(),a.corrected.read_bytes(),a.legacy617.read_bytes(),a.prior_harness.read_bytes(),
       a.input_lock.read_bytes(),a.retained_reference_index.read_bytes(),a.package_info_schema.read_bytes(),
       a.provider_lock.read_bytes(),a.cron_baseline_manifest.read_bytes(),a.retained_dir),sort_keys=True,indent=2))
if __name__=="__main__":main()
