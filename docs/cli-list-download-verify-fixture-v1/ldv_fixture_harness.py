#!/usr/bin/env python3
"""Offline TEST-ONLY list/download/verify connected fixture rehearsal.

Reuses #1446's independently pinned synthetic-cryptography oracle and the exact
existing compiler/packer. No network/client endpoint is enabled; the transport
is a closed fixture map. This tests the candidate flow, not .NET/Sigstore,
a production feed, real asset acquisition, install, or authorization.
"""
import argparse
import base64
import copy
import hashlib
import importlib.util
import io
import json
import pathlib
import shutil
import sys
import tempfile
import zipfile
from cryptography.exceptions import InvalidSignature
from jsonschema import Draft202012Validator

SOURCE_FIXTURE_BLOB = "adc257dcbd54e207519996873ee18ec2da42fe67"
RECEIPT_FIELDS = {"schemaVersion","catalogCommit","catalogReleaseTag","catalogSha256","catalogAuthenticated",
                  "verificationLevel","artifactSignatureVerified","installAuthorized","publicationAuthorized",
                  "executionAuthorized","assetCount","requestedTarget","packages"}
RECEIPT_ITEM_FIELDS = ("name","origin","category","pgMajor","architecture","assetKind","providerId","aliases",
                       "version","packagingRevision","releaseTag","assetName","bytes","sha256","downloadUrl",
                       "license","repositoryId","releaseId","assetId")
OPTIONAL_AXES = ("parity","sourcePatch","parityReasons")
FEED_FILE = "CATALOG-ENVELOPE.json"
RECEIPT_FILE = "DOWNLOAD-INFO.json"

def require(condition,reason):
    if not condition:raise ValueError(reason)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def import_fixture(path):
    data=path.read_bytes()
    require(hashlib.sha1(b"blob "+str(len(data)).encode("ascii")+b"\x00"+data).hexdigest()==SOURCE_FIXTURE_BLOB,
            "exact #1446 test-only harness preimage required")
    s=importlib.util.spec_from_file_location("fixture1446",path)
    module=importlib.util.module_from_spec(s)
    s.loader.exec_module(module)
    return module

class FixtureTransport:
    """No socket, HTTP library, DNS, redirect, or fallback is available."""
    def __init__(self,endpoint,envelope,assets):
        self.endpoint=endpoint
        self.envelope=envelope
        self.assets=assets
        self.requests=[]
    def get_feed(self,url):
        self.requests.append(("feed",url))
        require(url==self.endpoint,"fixture feed endpoint differs")
        return self.envelope
    def get_original(self,url):
        self.requests.append(("asset",url))
        require(url in self.assets,"not a known fixture asset URL")
        return self.assets[url]

def relative(row):
    slot="standalone" if row["pgMajor"] is None else "pg"+str(row["pgMajor"])
    return "/".join((slot,row["architecture"],row["name"],row["assetName"]))

def named(row,target):
    return row["name"].casefold()==target.casefold() or any(a["name"].casefold()==target.casefold() for a in row["aliases"])

def select(feed,*,verb,query=None,target=None,pg=None,origin=None,arch=None,category=None,bulk=False):
    # A fixture model of the existing selector; the separate C# candidate tests
    # exercise the real V1Program.Parse/Choose. No alternate CLI option is exposed.
    if pg is not None:require(pg in feed["supportedPgMajors"],"fixture major out of roster")
    rows=[r for r in feed["items"] if
          (origin in (None,"all") or r["origin"]==origin) and
          (arch in (None,"all") or r["architecture"]==arch) and
          (category is None or r["category"]==category) and
          (pg is None or r["pgMajor"]==pg) and
          (target is None or named(r,target)) and
          (query is None or query.casefold() in " ".join([r["name"],r["displayName"],r["summary"],*[a["name"] for a in r["aliases"]]]).casefold())]
    if verb=="download" and not bulk:
        require(pg is not None or not any(r["pgMajor"] is not None for r in rows),"fixture versioned package needs explicit major")
        require(len(rows)<=1,"fixture target ambiguous")
    return rows

def receipt_row(row):
    return {**{k:row[k] for k in RECEIPT_ITEM_FIELDS},**{k:row[k] for k in OPTIONAL_AXES if k in row},
            "relativePath":relative(row)}

def receipt(feed,feed_raw,rows,target):
    return {"schemaVersion":"pgextwin.download.receipt/v1","catalogCommit":feed["catalogCommit"],
            "catalogReleaseTag":feed["releaseTag"],"catalogSha256":sha(feed_raw),
            "catalogAuthenticated":True,"verificationLevel":"INTEGRITY_ONLY",
            "artifactSignatureVerified":False,"installAuthorized":False,"publicationAuthorized":False,
            "executionAuthorized":False,"assetCount":len(rows),"requestedTarget":None if target is None else target.casefold(),
            "packages":[receipt_row(r) for r in rows]}

def check_original(raw,row):
    require(len(raw)==row["bytes"] and sha(raw)==row["sha256"],"fixture original byte pin mismatch")
    # Harmless synthetic ZIPs only; exact production original structure verifier
    # is exercised in the C# candidate, not replaced by this fixture check.
    require(row["assetKind"]=="zip" and raw[:4]==b"PK\x03\x04","fixture ZIP only")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        require(z.testzip() is None and z.namelist()==["FIXTURE-ONLY.txt"],"fixture ZIP bad CRC/member")

class FixtureFlow:
    def __init__(self,oracle,compiler,packer,registry,assets,root_cert,root_digest,receipt_schema):
        self.oracle=oracle;self.compiler=compiler;self.packer=packer
        self.registry=registry;self.assets=assets;self.root_cert=root_cert;self.root_digest=root_digest
        self.receipt_schema=receipt_schema
    def authenticate(self,envelope):
        # All crypto here is the explicit separate #1446 oracle, never a proof
        # accepted by V1Feed. Registry and fixture asset map are independent of
        # the download receipt and the local output directory.
        self.oracle.verify_fixture_only(self.compiler,self.packer,envelope,self.registry,self.assets,
                                       self.root_cert,self.root_digest,self.oracle.FIXTURE_TIME)
        raw=self.oracle.unb64(self.packer.parse_bytes(envelope)["feedBytesBase64"])
        return self.packer.parse_bytes(raw),raw
    def list(self,t,**filters):
        envelope=t.get_feed(self.oracle.FIXED_FEED_ENDPOINT)
        feed,_=self.authenticate(envelope)
        return select(feed,verb="list",**filters)
    def download(self,t,destination,*,target=None,pg=None,origin=None,arch=None,bulk=False):
        envelope=t.get_feed(self.oracle.FIXED_FEED_ENDPOINT)
        feed,raw=self.authenticate(envelope)
        rows=select(feed,verb="download",target=target,pg=pg,origin=origin,arch=arch,bulk=bulk)
        require(bool(rows),"fixture no match")
        require(destination.parent.is_dir() and not any(p.name.casefold()==destination.name.casefold() for p in destination.parent.iterdir()),"fixture destination already exists")
        stage=pathlib.Path(tempfile.mkdtemp(prefix=".fixture-stage-",dir=destination.parent))
        try:
            for row in rows:
                got=t.get_original(row["downloadUrl"])
                expected_identity=tuple(row[k] for k in ("repositoryId","releaseId","assetId"))
                require(got["identity"]==expected_identity and got["url"]==row["downloadUrl"],
                        "fixture provider/asset identity mismatch")
                check_original(got["raw"],row)
                path=stage/relative(row);path.parent.mkdir(parents=True,exist_ok=True)
                with path.open("xb") as f:f.write(got["raw"])
            with (stage/FEED_FILE).open("xb") as f:f.write(envelope)
            rec=receipt(feed,raw,rows,target)
            Draft202012Validator(self.receipt_schema).validate(rec)
            with (stage/RECEIPT_FILE).open("xb") as f:f.write(self.compiler.canonical(rec))
            require(not destination.exists(),"fixture overwritten destination")
            stage.rename(destination)
        finally:
            if stage.exists():shutil.rmtree(stage)
        return rows
    def verify(self,directory):
        # No transport parameter or network. Re-authenticate preserved exact
        # envelope BEFORE trusting a single receipt field or reading any asset.
        require(directory.is_dir() and not directory.is_symlink(),"fixture invalid directory")
        for special in (directory/FEED_FILE,directory/RECEIPT_FILE):
            require(special.is_file() and not special.is_symlink(),"fixture required original missing")
        feed,raw=self.authenticate((directory/FEED_FILE).read_bytes())
        rec=self.packer.parse_bytes((directory/RECEIPT_FILE).read_bytes())
        Draft202012Validator(self.receipt_schema).validate(rec)
        require(set(rec)==RECEIPT_FIELDS,"fixture receipt fields")
        want_head=receipt(feed,raw,[],None)
        require(all(rec[k]==want_head[k] for k in RECEIPT_FIELDS-{"assetCount","requestedTarget","packages"}),
                "fixture receipt catalog identity mismatch")
        require(type(rec["assetCount"]) is int and 1<=rec["assetCount"]<=len(feed["items"]) and rec["assetCount"]==len(rec["packages"]),
                "fixture receipt count mismatch")
        expected={relative(r):r for r in feed["items"]}
        checked=[];files={FEED_FILE,RECEIPT_FILE};folders=set()
        for given in rec["packages"]:
            name=given["relativePath"]
            require(name in expected and name not in files,"fixture duplicate, unknown or noncanonical path")
            row=expected[name]
            require(given==receipt_row(row),"fixture receipt differs from signed pin")
            parts=name.split("/")
            for i in range(1,len(parts)):
                rel="/".join(parts[:i]);p=directory/rel
                require(p.is_dir() and not p.is_symlink(),"fixture required parent missing or linked")
                folders.add(rel)
            path=directory/name
            require(path.is_file() and not path.is_symlink(),"fixture original missing or linked")
            check_original(path.read_bytes(),row)
            files.add(name);checked.append(row)
        if rec["requestedTarget"] is not None:
            require(len(checked)==1 and named(checked[0],rec["requestedTarget"]),"fixture requested alias binding mismatch")
        actual_files=set();actual_folders=set()
        for p in directory.rglob("*"):
            require(not p.is_symlink(),"fixture unexpected link")
            n=p.relative_to(directory).as_posix()
            (actual_folders if p.is_dir() else actual_files).add(n)
        require(files==actual_files and folders==actual_folders,"fixture unexpected file or directory")
        return checked

def run(root,prior_path):
    sys.dont_write_bytecode=True
    oracle=import_fixture(prior_path)
    variant,pins=oracle.path_pins(root)
    sys.path.insert(0,str(root/"tools/registry-v1"))
    import compile_feed as compiler
    import pack_envelope as packer
    import test_contract as contract
    require(pathlib.Path(compiler.__file__).resolve()==root/"tools/registry-v1/compile_feed.py" and
            pathlib.Path(packer.__file__).resolve()==root/"tools/registry-v1/pack_envelope.py" and
            pathlib.Path(contract.__file__).resolve()==root/"tools/registry-v1/test_contract.py","unexpected fixture source import")
    registry,assets=oracle.registry_with_assets(contract)
    raw=compiler.canonical(compiler.compile_feed(registry,catalog_commit=oracle.FIXTURE_COMMIT,
                catalog_repository_id=oracle.CATALOG_FIXTURE_ID,build_repository_id=oracle.BUILD_FIXTURE_ID))
    feed=packer.parse_bytes(raw)
    rootkey,rootcert=oracle.make_root();leafkey,leaf=oracle.make_leaf(rootkey,rootcert)
    registry_digest=sha(compiler.canonical(registry))
    bundle=oracle.make_bundle(compiler,raw,registry_digest,leafkey,leaf)
    envelope=packer.encode(raw,compiler.canonical(bundle))
    root_digest=oracle.fixture_cert_der_sha(rootcert)
    all_assets={r["downloadUrl"]:{"url":r["downloadUrl"],"identity":tuple(r[k] for k in ("repositoryId","releaseId","assetId")),"raw":assets[r["assetName"]]} for r in feed["items"]}
    schema=json.loads((root/"tools/registry-v1/schema/receipt-v1.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    flow=FixtureFlow(oracle,compiler,packer,registry,assets,rootcert,root_digest,schema)
    checks={}
    def test(name,condition):
        require(condition,name);checks[name]=True
    def denied(name,action,reason=None):
        try:action()
        except (ValueError,InvalidSignature,FileNotFoundError,KeyError,TypeError,zipfile.BadZipFile) as exc:
            if reason is not None:require(reason in str(exc),name+" wrong denial reason")
            checks[name]=True;return
        raise AssertionError(name+" unexpectedly succeeded")
    def transport(w=envelope,a=None):
        return FixtureTransport(oracle.FIXED_FEED_ENDPOINT,w,copy.deepcopy(all_assets) if a is None else a)
    t=transport()
    rows=flow.list(t,pg=18,origin="external")
    test("fixture fixed feed -> auth -> list external PG18",len(rows)==1 and rows[0]["origin"]=="external" and rows[0]["pgMajor"]==18)
    test("list obtains one fixture envelope and no assets",t.requests==[("feed",oracle.FIXED_FEED_ENDPOINT)])
    test("fixture list all 6 signed selected rows",len(flow.list(transport()))==6)
    test("fixture list no matching query",not flow.list(transport(),query="definitely-absent-fixture"))
    test("fixture list central PG19 exact",len(flow.list(transport(),pg=19,origin="central"))==1)
    test("fixture list standalone excludes PG18",not flow.list(transport(),pg=18,origin="standalone"))
    badsig=copy.deepcopy(bundle)
    sig=bytearray(oracle.unb64(badsig["dsseEnvelope"]["signatures"][0]["sig"]));sig[-1]^=1
    badsig["dsseEnvelope"]["signatures"][0]["sig"]=oracle.b64(sig)
    badenv=packer.encode(raw,compiler.canonical(badsig));badt=transport(badenv)
    denied("fixture list rejects wrong proof before selection",lambda:flow.list(badt))
    test("wrong proof hit only fixture feed",badt.requests==[("feed",oracle.FIXED_FEED_ENDPOINT)])
    _,wrongroot=oracle.make_root()
    other=FixtureFlow(oracle,compiler,packer,registry,assets,wrongroot,root_digest,schema)
    denied("fixture list wrong independent trust rejected",lambda:other.list(transport()),"trust root mismatch")
    ek,expired=oracle.make_leaf(rootkey,rootcert,start=oracle.FIXTURE_TIME-oracle.timedelta(hours=2),end=oracle.FIXTURE_TIME-oracle.timedelta(seconds=1))
    expired_env=packer.encode(raw,compiler.canonical(oracle.make_bundle(compiler,raw,registry_digest,ek,expired)))
    denied("fixture list expired cert at verified fixture time rejected",lambda:flow.list(transport(expired_env)),"outside validity")
    with tempfile.TemporaryDirectory(prefix="pgextwin-ldv-fixture-") as d:
        parent=pathlib.Path(d)
        def snapshot(path):
            return {p.relative_to(path).as_posix():sha(p.read_bytes()) for p in path.rglob("*") if p.is_file()}
        one=parent/"single";one_t=transport()
        selected=flow.download(one_t,one,target="route_example",pg=19)
        test("single download exactly signed selected central ZIP",len(selected)==1 and selected[0]["origin"]=="central" and len(one_t.requests)==2)
        test("download saved byte-identical fixture envelope",(one/FEED_FILE).read_bytes()==envelope)
        test("original bytes and receipt pin preserved", (one/relative(selected[0])).read_bytes()==assets[selected[0]["assetName"]] and packer.parse_bytes((one/RECEIPT_FILE).read_bytes())["packages"]==[receipt_row(selected[0])])
        before=snapshot(one);requests=list(one_t.requests)
        test("saved envelope independently reauthenticated then verify",flow.verify(one)==selected)
        test("verify is offline and read-only",snapshot(one)==before and one_t.requests==requests)
        all_dir=parent/"all";all_t=transport()
        all_rows=flow.download(all_t,all_dir,origin="all",arch="all",bulk=True)
        test("bulk download reads exactly 6 selected fixture originals",len(all_rows)==6 and len(all_t.requests)==7 and set(r["downloadUrl"] for r in all_rows)=={u for k,u in all_t.requests if k=="asset"})
        test("bulk verify all original bytes and exact rows",flow.verify(all_dir)==all_rows)
        rec=packer.parse_bytes((all_dir/RECEIPT_FILE).read_bytes())
        test("receipt scope remains fixture integrity only, no install/publication/asset signature",rec["verificationLevel"]=="INTEGRITY_ONLY" and all(rec[k] is False for k in ("artifactSignatureVerified","installAuthorized","publicationAuthorized","executionAuthorized")))
        denied("download refuses missing explicit major",lambda:flow.download(transport(),parent/"missing-major",target="route_example"),"explicit major")
        denied("download refuses occupied output",lambda:flow.download(transport(),one,target="route_example",pg=19),"destination already exists")
        test("existing output unchanged on refusal",snapshot(one)==before)
        # Check auth failures before asset acquisition or any staged output.
        t=transport(badenv);dest=parent/"bad-proof"
        denied("download rejects tampered feed proof",lambda:flow.download(t,dest,target="route_example",pg=19))
        test("bad proof never requests asset or creates output",not dest.exists() and t.requests==[("feed",oracle.FIXED_FEED_ENDPOINT)])
        # Corrupt the second fixture asset response; first may be staged but
        # final directory must be absent and owned temporary stage removed.
        data=copy.deepcopy(all_assets);url=feed["items"][1]["downloadUrl"];data[url]["raw"]+=b"tamper"
        dest=parent/"corrupt-bulk"
        denied("bulk corrupted fixture byte denied",lambda:flow.download(transport(a=data),dest,origin="all",arch="all",bulk=True),"byte pin mismatch")
        test("bulk failure removes stage and never promotes partial output",not dest.exists() and not list(parent.glob(".fixture-stage-*")))
        data=copy.deepcopy(all_assets);url=selected[0]["downloadUrl"];data[url]["identity"]=(999,999,999)
        denied("fixture transport asset ID mismatch denied",lambda:flow.download(transport(a=data),parent/"wrong-id",target="route_example",pg=19),"identity mismatch")
        def alter(name,f,reason=None):
            copied=parent/name;shutil.copytree(one,copied)
            f(copied)
            denied(name,lambda:flow.verify(copied),reason)
        def change_rec(path,f):
            r=packer.parse_bytes((path/RECEIPT_FILE).read_bytes());f(r);(path/RECEIPT_FILE).write_bytes(compiler.canonical(r))
        alter("verify-tampered-envelope",lambda p:(p/FEED_FILE).write_bytes(badenv))
        alter("verify-expired-fixture-proof",lambda p:(p/FEED_FILE).write_bytes(expired_env),"outside validity")
        denied("verify independently pinned wrong root rejects saved batch",lambda:other.verify(one),"trust root mismatch")
        alter("verify-altered-receipt-sha",lambda p:change_rec(p,lambda r:r["packages"][0].update(sha256="d"*64)),"signed pin")
        alter("verify-altered-receipt-id",lambda p:change_rec(p,lambda r:r["packages"][0].update(assetId=999)),"signed pin")
        alter("verify-altered-receipt-catalog",lambda p:change_rec(p,lambda r:r.update(catalogSha256="c"*64)),"catalog identity")
        alter("verify-duplicate-path",lambda p:change_rec(p,lambda r:(r["packages"].append(copy.deepcopy(r["packages"][0])),r.update(assetCount=2))),"duplicate")
        alter("verify-wrong-request-target",lambda p:change_rec(p,lambda r:r.update(requestedTarget="other_fixture")),"requested alias")
        alter("verify-altered-local-original",lambda p:(p/relative(selected[0])).write_bytes(b"PK\x03\x04bad"),"byte pin")
        alter("verify-missing-original",lambda p:(p/relative(selected[0])).unlink(),"original missing")
        alter("verify-unlisted-file",lambda p:(p/"extra.txt").write_bytes(b"fixture only"),"unexpected file")
        alter("verify-unlisted-directory",lambda p:(p/"extra-dir").mkdir(),"unexpected file")
        test("all flow tests preserve original successful batch",snapshot(one)==before)
    test("existing fixture source and pins unchanged",oracle.path_pins(root)==(variant,pins))
    return {"schema":"pgextwin.ldv-connected-test-fixture-observation/v1","sourceVariant":variant,
            "exact1446FixtureBlob":SOURCE_FIXTURE_BLOB,"sourcePinsMatched":len(pins),"checks":checks,
            "checksPassed":sum(checks.values()),"authenticatedFixtureFeedRows":6,
            "singleFixtureDownloadsVerified":1,"bulkFixtureDownloadsVerified":6,
            "fixtureTransportOnly":True,"fixtureCertificateTestOnly":True,
            "actualCLIListDownloadVerify":None,"actualProductionSigstoreVerified":None,
            "networkRequests":0,"realArtifactGets":0,"actualSignedFeedGenerated":False,
            "realKeyAccessed":False,"realSignatureGenerated":False,
            "fixtureKeysPersisted":False,"fixtureArchivesOrFeedPublished":False,"actualInstall":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-root",type=pathlib.Path,required=True)
    parser.add_argument("--prior-harness",type=pathlib.Path,default=pathlib.Path(__file__).resolve().parents[1]/"cli1-signed-feed-fixture-v1"/"fixture_harness.py")
    args=parser.parse_args()
    result=run(args.catalog_root.resolve(),args.prior_harness.resolve())
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0
if __name__=="__main__":sys.exit(main())
