#!/usr/bin/env python3
"""Fixture-only signed-feed execution harness.

Exercise exact existing registry compiler, envelope packer, schemas and
source-level CLI verification contract. Use ephemeral synthetic X.509/DSSE only.
This is NOT Sigstore, GitHub OIDC, Rekor, TUF, a production verifier, a signer
for any real asset, a feed publication tool, or an additional release condition.
No key/bundle/feed is written or output. No network or installation.
"""
from __future__ import annotations
import argparse
import base64
import copy
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import unittest
import zipfile

# Existing installed test libraries; never install/fetch tools in this harness.
from cryptography import x509
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID
from jsonschema import Draft202012Validator

SEED_PINS = {
    "dotnet/src/PgExtWin.Cli/V1Feed.cs": "e07eae268f897638c99ad446e4cba0292000135396d422bd347acf4f32f35a32",
    "tools/registry-v1/compile_feed.py": "56d0efee3906a7bc2fbeca2b487dad36f701c754ef6f02b15cf3bc5eff1faf42",
    "tools/registry-v1/pack_envelope.py": "a93cb030eb58e11429a94603fd2887670479bcf42f35441c80813ac42d19fe1e",
    "tools/registry-v1/test_contract.py": "69256015ea6a55eb1e2d2455f09e3825f4af6df5095e0d567e3ea0c463f89117",
    "tools/registry-v1/schema/registry-v1.schema.json": "cde87fbf4b2264ab4858c8211a96883d492806bddc8dec1b17837f014a2eae05",
    "tools/registry-v1/schema/feed-v1.schema.json": "db6701183692f3c9a8c74a8b9ccd24466a198817cfc9981e3098ce9b5eaf5308",
    "tools/registry-v1/schema/envelope-v1.schema.json": "5a90076518799d407cc7ced3a074a60093818b14e4a65c9443f14b14e7c354ec",
    "tools/registry-v1/schema/receipt-v1.schema.json": "36e568892ec41bbb4e4cf50cad6f8866918f341fb4a407fb6c3dd448ad693854"
}
PARITY_PINS = {
    "dotnet/src/PgExtWin.Cli/V1Feed.cs": "880017a49ad4a3143291ee75514b9f0a697686eff4f50fdf5bad24d7170c117b",
    "tools/registry-v1/compile_feed.py": "6d7e457fe3f1337b6bf532dfbdc0ba6871f2ea9ca092ab1ec687dc192930eb20",
    "tools/registry-v1/pack_envelope.py": "a93cb030eb58e11429a94603fd2887670479bcf42f35441c80813ac42d19fe1e",
    "tools/registry-v1/test_contract.py": "69256015ea6a55eb1e2d2455f09e3825f4af6df5095e0d567e3ea0c463f89117",
    "tools/registry-v1/schema/registry-v1.schema.json": "ff5a496c6c5b1dce98466127133e86f8f60d2823c416acf5540b7ee9a65a844a",
    "tools/registry-v1/schema/feed-v1.schema.json": "c19c4d2f5404bccaf59e5cc5420da44c0abda4fd498e1a53e8ee1c71f622804d",
    "tools/registry-v1/schema/envelope-v1.schema.json": "5a90076518799d407cc7ced3a074a60093818b14e4a65c9443f14b14e7c354ec",
    "tools/registry-v1/schema/receipt-v1.schema.json": "2f3218ea9bfb119882f7a04d7741411202571ec0a3f2d75c6399741d925f2a45"
}
FIXED_FEED_ENDPOINT = "https://pgextwin.github.io/catalog/feed/v1/current.json"
PRODUCTION_SAN = "https://github.com/pgextwin/catalog/.github/workflows/cli-signed-catalog-feed.yml@refs/heads/main"
FIXTURE_SAN = "https://fixture.invalid/pgextwin/test-only/feed"
FIXTURE_ISSUER = "https://fixture.invalid/test-only/oidc"
FIXTURE_TIME = datetime(2026, 12, 21, 12, tzinfo=timezone.utc)
CATALOG_FIXTURE_ID = 101
BUILD_FIXTURE_ID = 102
FIXTURE_COMMIT = "a" * 40
DSSE_TYPE = "application/vnd.in-toto+json"
PREDICATE = "https://slsa.dev/provenance/v1"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def b64(raw):
    return base64.b64encode(raw).decode("ascii")

def unb64(value):
    raw = base64.b64decode(value, validate=True)
    if b64(raw) != value:
        raise ValueError("noncanonical fixture base64")
    return raw

def require(condition, message):
    if not condition:
        raise ValueError(message)

def path_pins(root):
    observed = {p:sha((root/p).read_bytes()) for p in SEED_PINS}
    if observed == SEED_PINS:
        return "1186_seed", observed
    if observed == PARITY_PINS:
        return "1443_candidate_postimage", observed
    raise ValueError("Fixture source bytes differ from either recorded source set; recheck source, not a release verdict")

def exact_cli_contract(root):
    text=(root/"dotnet/src/PgExtWin.Cli/V1Feed.cs").read_text(encoding="utf-8")
    # Static readback of unchanged production contract, not execution of Sigstore.
    markers = {
        "fixedEndpoint": f'private const string Endpoint = "{FIXED_FEED_ENDPOINT}";',
        "noRedirect": "AllowAutoRedirect = false",
        "productionSan": f'private const string San = "{PRODUCTION_SAN}";',
        "issuer": 'Issuer = "https://token.actions.githubusercontent.com"',
        "repositoryUri": 'SourceRepositoryUri = "https://github.com/pgextwin/catalog"',
        "repositoryId": "SourceRepositoryIdentifier = ids.Catalog.ToString",
        "ref": 'SourceRepositoryRef = "refs/heads/main"',
        "runner": 'RunnerEnvironment = "github-hosted"',
        "transparency": "RequireTransparencyLog = true",
        "timestamp": "proof.VerifiedTimestamps.Count == 0",
        "commit": 'sourceDigest != catalogCommit && sourceDigest != "sha1:" + catalogCommit',
        "predicate": 'proof.Statement?.PredicateType != "https://slsa.dev/provenance/v1"',
        "subject": 'subjects[0].Name != "catalog-latest.json"',
        "subjectDigest": 'attestedSha != feedDigest',
        "offlineRoot": 'GetManifestResourceStream("pgextwin.trusted_root.json")',
        "noRootDenied": '"offline_trust_root_not_configured"',
        "consumerRepoIds": 'ReadLong(root, "catalogRepositoryId") != ids.Catalog',
        "claimOnly": '"CATALOG_FEED_SIGNED_CLAIM_ONLY"',
    }
    return {name:(needle in text) for name,needle in markers.items()}

def fixture_zip(asset_name):
    # Deterministic harmless synthetic asset. Not a pgextwin package.
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w",zipfile.ZIP_STORED) as z:
        z.writestr(zipfile.ZipInfo("FIXTURE-ONLY.txt",(2026,12,21,0,0,0)),
                   ("FIXTURE ONLY — never install: "+asset_name+"\n").encode("utf-8"))
    return stream.getvalue()

def registry_with_assets(contract):
    registry=contract.fixture()
    assets={}
    providers={p["id"]:p for p in registry["providers"]}
    for package in registry["packages"]:
        for route in package["routes"]:
            for a in route["release"]["assets"]:
                raw=fixture_zip(a["assetName"])
                a["sha256"],a["bytes"]=sha(raw),len(raw)
                assets[a["assetName"]]=raw
            contract.seal(route,providers[route["providerId"]],package["name"])
    return registry,assets

def make_root():
    key=ec.generate_private_key(ec.SECP256R1())
    name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"pgextwin TEST ONLY root fixture")])
    cert=(x509.CertificateBuilder().subject_name(name).issuer_name(name)
          .public_key(key.public_key()).serial_number(x509.random_serial_number())
          .not_valid_before(FIXTURE_TIME-timedelta(days=5))
          .not_valid_after(FIXTURE_TIME+timedelta(days=5))
          .add_extension(x509.BasicConstraints(ca=True,path_length=0),critical=True)
          .sign(key,hashes.SHA256()))
    return key,cert

def make_leaf(root_key,root_cert,*,san=FIXTURE_SAN,start=None,end=None):
    key=ec.generate_private_key(ec.SECP256R1())
    cert=(x509.CertificateBuilder()
          .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"pgextwin TEST ONLY leaf fixture")]))
          .issuer_name(root_cert.subject).public_key(key.public_key())
          .serial_number(x509.random_serial_number())
          .not_valid_before(start or FIXTURE_TIME-timedelta(hours=1))
          .not_valid_after(end or FIXTURE_TIME+timedelta(hours=1))
          .add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True)
          .add_extension(x509.SubjectAlternativeName([x509.UniformResourceIdentifier(san)]),critical=False)
          .sign(root_key,hashes.SHA256()))
    return key,cert

def pae(payload):
    pt=DSSE_TYPE.encode("ascii")
    return b"DSSEv1 "+str(len(pt)).encode()+b" "+pt+b" "+str(len(payload)).encode()+b" "+payload

def fixture_statement(raw,registry_digest):
    return {
        "_type":"https://in-toto.io/Statement/v1",
        "predicateType":PREDICATE,
        "subject":[{"name":"catalog-latest.json","digest":{"sha256":sha(raw)}}],
        # Intentionally non-production predicate content. This models independent
        # witness-time/source/registry binding for fixtures only; no claim of SLSA.
        "predicate":{"fixtureOnly":True,"issuer":FIXTURE_ISSUER,
                     "witnessTime":FIXTURE_TIME.isoformat(),
                     "sourceCommit":FIXTURE_COMMIT,"registrySha256":registry_digest,
                     "catalogRepositoryId":CATALOG_FIXTURE_ID,"buildRepositoryId":BUILD_FIXTURE_ID}
    }

def make_bundle(compiler,raw,registry_digest,key,leaf,statement=None):
    body=compiler.canonical(statement if statement is not None else fixture_statement(raw,registry_digest))
    sig=key.sign(pae(body),ec.ECDSA(hashes.SHA256()))
    # Deliberately NOT a valid production Sigstore verificationMaterial (no
    # Fulcio/OIDC certificate, transparency log, timestamp authority, or TUF).
    # Media type/DSSE fields are required only to exercise the real packer.
    return {"mediaType":"application/vnd.dev.sigstore.bundle.v0.3+json",
            "verificationMaterial":{"fixtureOnly":True,"fixtureCertificateDerBase64":b64(leaf.public_bytes(serialization.Encoding.DER))},
            "dsseEnvelope":{"payloadType":DSSE_TYPE,"payload":b64(body),"signatures":[{"sig":b64(sig)}]}}

def fixture_cert_der_sha(cert):
    return sha(cert.public_bytes(serialization.Encoding.DER))

def certificate_valid_at(cert,when):
    return cert.not_valid_before_utc <= when <= cert.not_valid_after_utc

def verify_fixture_only(compiler,packer,wrapped,registry,assets,root_cert,independent_root_digest,when):
    """Restricted independent test oracle, impossible to trust as production.

    Only generated fixture SAN/issuer, IDs and fixture registry/asset bytes.
    No cert or trust root from envelope, no real verification counter.
    """
    require(when==FIXTURE_TIME,"independent fixture witness time is required")
    document=packer.parse_bytes(wrapped)
    require(set(document)=={"schemaVersion","feedBytesBase64","bundle"},"fixture envelope fields")
    raw=unb64(document["feedBytesBase64"])
    bundle=document["bundle"]
    # The actual existing packer enforces the envelope and exact byte subject.
    require(packer.encode(raw,compiler.canonical(bundle))==wrapped,"fixture envelope not canonical")
    material=bundle["verificationMaterial"]
    require(set(material)=={"fixtureOnly","fixtureCertificateDerBase64"} and material["fixtureOnly"] is True,
            "production or adversarial fixture material is outside this test oracle")
    require(fixture_cert_der_sha(root_cert)==independent_root_digest,
            "fixture trust root mismatch")
    leaf=x509.load_der_x509_certificate(unb64(material["fixtureCertificateDerBase64"]))
    require(root_cert.extensions.get_extension_for_class(x509.BasicConstraints).value.ca and
            not leaf.extensions.get_extension_for_class(x509.BasicConstraints).value.ca,
            "fixture certificate chain role")
    require(root_cert.issuer==root_cert.subject and leaf.issuer==root_cert.subject,"fixture issuer mismatch")
    root_cert.public_key().verify(root_cert.signature,root_cert.tbs_certificate_bytes,ec.ECDSA(root_cert.signature_hash_algorithm))
    root_cert.public_key().verify(leaf.signature,leaf.tbs_certificate_bytes,ec.ECDSA(leaf.signature_hash_algorithm))
    require(certificate_valid_at(root_cert,when) and certificate_valid_at(leaf,when),
            "fixture certificate outside validity at independent witness time")
    require(leaf.extensions.get_extension_for_class(x509.SubjectAlternativeName).value.get_values_for_type(x509.UniformResourceIdentifier)==[FIXTURE_SAN],
            "fixture certificate SAN mismatch")
    dsse=bundle["dsseEnvelope"]
    statement_raw=unb64(dsse["payload"])
    require(dsse["payloadType"]==DSSE_TYPE and len(dsse["signatures"])==1,"fixture DSSE shape")
    leaf.public_key().verify(unb64(dsse["signatures"][0]["sig"]),pae(statement_raw),ec.ECDSA(hashes.SHA256()))
    statement=packer.parse_bytes(statement_raw)
    require(statement==fixture_statement(raw,sha(compiler.canonical(registry))),
            "fixture trusted witness, registry, commit or subject mismatch")
    expected=compiler.canonical(compiler.compile_feed(registry,catalog_commit=FIXTURE_COMMIT,
                    catalog_repository_id=CATALOG_FIXTURE_ID,build_repository_id=BUILD_FIXTURE_ID))
    require(raw==expected,"fixture registry projection mismatch")
    feed=packer.parse_bytes(raw)
    require(feed["installAuthorized"] is False and feed["publicationAuthorized"] is False and
            feed["extensionSignatureVerified"] is False,"fixture permissions must not be elevated")
    require(all(a["assetName"] in assets and a["bytes"]==len(assets[a["assetName"]]) and
                a["sha256"]==sha(assets[a["assetName"]]) for a in feed["items"]),
            "fixture original asset mismatch")
    return {"fixtureOnly":True,"selectedItems":len(feed["items"]),"sha256BoundAssetCount":len(feed["items"])}

def inspect_schemas(root,registry,compiled,wrapped):
    pairs=[("registry-v1",registry),("feed-v1",compiled),("envelope-v1",json.loads(wrapped))]
    for name,doc in pairs:
        schema=json.loads((root/"tools/registry-v1/schema"/(name+".schema.json")).read_text(encoding="utf-8"))
        Draft202012Validator.check_schema(schema)
        Draft202012Validator(schema).validate(doc)
    return len(pairs)

def run(root):
    variant,source_pins=path_pins(root)
    # Only import exact read-backed existing modules, with bytecode disabled.
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(root/"tools/registry-v1"))
    import compile_feed as compiler
    import pack_envelope as packer
    import test_contract as contract
    if pathlib.Path(compiler.__file__).resolve()!=root/"tools/registry-v1/compile_feed.py" or pathlib.Path(packer.__file__).resolve()!=root/"tools/registry-v1/pack_envelope.py" or pathlib.Path(contract.__file__).resolve()!=root/"tools/registry-v1/test_contract.py":
        raise ValueError("unexpected fixture source import")
    checks={}
    def test(name,condition):
        require(condition,name)
        checks[name]=True
    def denied(name,action,reason=None):
        try:
            action()
        except (ValueError,InvalidSignature,KeyError,TypeError) as exc:
            if reason is not None:
                require(reason in str(exc),name+" wrong denial reason")
            checks[name]=True
            return
        raise AssertionError(name+" unexpectedly accepted")
    registry,assets=registry_with_assets(contract)
    raw=compiler.canonical(compiler.compile_feed(registry,catalog_commit=FIXTURE_COMMIT,
                    catalog_repository_id=CATALOG_FIXTURE_ID,build_repository_id=BUILD_FIXTURE_ID))
    compiled=packer.parse_bytes(raw)
    registry_digest=sha(compiler.canonical(registry))
    rk,root_cert=make_root()
    lk,leaf=make_leaf(rk,root_cert)
    expected_root=fixture_cert_der_sha(root_cert)
    bundle=make_bundle(compiler,raw,registry_digest,lk,leaf)
    def pack(r=raw,b=None):
        return packer.encode(r,compiler.canonical(bundle if b is None else b))
    wrapped=pack()
    def verify(w=wrapped,reg=registry,asset_map=assets,trusted=root_cert,pin=expected_root):
        return verify_fixture_only(compiler,packer,w,reg,asset_map,trusted,pin,FIXTURE_TIME)
    good=verify()
    test("actual compiler and packer + fixture cryptographic positive",good=={"fixtureOnly":True,"selectedItems":6,"sha256BoundAssetCount":6})
    test("existing registry/feed/envelope schemas valid",inspect_schemas(root,registry,compiled,wrapped)==3)
    test("actual compiler deterministic bytes",raw==compiler.canonical(compiler.compile_feed(registry,catalog_commit=FIXTURE_COMMIT,catalog_repository_id=CATALOG_FIXTURE_ID,build_repository_id=BUILD_FIXTURE_ID)))
    test("fixture repository IDs and release commit tag",compiled["catalogRepositoryId"]==101 and compiled["buildRepositoryId"]==102 and compiled["releaseTag"]=="catalog-feed-"+FIXTURE_COMMIT)
    test("selected fixture central/external/standalone only",{a["origin"] for a in compiled["items"]}=={"central","external","standalone"})
    test("no artifact signature, install, or publication authority",all(compiled[k] is False for k in ("extensionSignatureVerified","installAuthorized","publicationAuthorized")))
    test("fixture metadata preserves single atomic envelope",unb64(packer.parse_bytes(wrapped)["feedBytesBase64"])==raw)
    test("static actual CLI fixed source contract",all(exact_cli_contract(root).values()))
    # The actual compiler denies altered reviewed asset/provider pins.
    changed=copy.deepcopy(registry)
    changed["packages"][0]["routes"][0]["release"]["assets"][0]["sha256"]="d"*64
    denied("altered approved registry asset rejected",lambda:compiler.compile_feed(changed,catalog_commit=FIXTURE_COMMIT,catalog_repository_id=101,build_repository_id=102),"bound to different bytes")
    denied("repository identity mismatch rejected by compiler",lambda:compiler.compile_feed(registry,catalog_commit=FIXTURE_COMMIT,catalog_repository_id=101,build_repository_id=999),"fixed build repository")
    # Actual packer refuses a changed subject byte.
    denied("actual packer rejects tampered payload",lambda:pack(raw+b" "),"exact feed bytes")
    # It does NOT authenticate; the test oracle must really check the signature.
    badsig=copy.deepcopy(bundle)
    s=bytearray(unb64(badsig["dsseEnvelope"]["signatures"][0]["sig"]));s[-1]^=1
    badsig["dsseEnvelope"]["signatures"][0]["sig"]=b64(s)
    tampered=pack(b=badsig)
    test("actual packer is structural only",bool(tampered))
    denied("tampered cryptographic fixture signature rejected",lambda:verify(tampered))
    # Rewrap altered feed with a recomputed subject but retain the old signature.
    # This must fail for cryptographic reasons, not merely the packer SHA check.
    altered_feed=copy.deepcopy(compiled);altered_feed["items"][0]["bytes"]+=1
    altered=compiler.canonical(altered_feed)
    rebuilt=copy.deepcopy(bundle)
    rebuilt["dsseEnvelope"]["payload"]=b64(compiler.canonical(fixture_statement(altered,registry_digest)))
    cryptographic_tamper=pack(altered,rebuilt)
    denied("changed payload and rehashed unsigned statement cannot reuse signature",lambda:verify(cryptographic_tamper))
    # A matching fixture signature does not imply the registry projection is right.
    resigned=pack(altered,make_bundle(compiler,altered,registry_digest,lk,leaf))
    denied("signed but altered registry projection rejected in fixture",lambda:verify(resigned),"registry projection")
    wrong_asset=dict(assets);name=compiled["items"][0]["assetName"];wrong_asset[name]=assets[name]+b"tamper"
    denied("actual fixture asset bytes mismatch rejected",lambda:verify(asset_map=wrong_asset),"original asset")
    _,wrong_root=make_root()
    denied("independent fixture trust root digest mismatch rejected",lambda:verify(trusted=wrong_root),"trust root mismatch")
    rogue_key,rogue_root=make_root()
    rogue_leaf_key,rogue_leaf=make_leaf(rogue_key,rogue_root)
    untrusted=pack(b=make_bundle(compiler,raw,registry_digest,rogue_leaf_key,rogue_leaf))
    denied("bundle certificate signed by wrong fixture CA rejected",lambda:verify(untrusted))
    exp_key,expired=make_leaf(rk,root_cert,start=FIXTURE_TIME-timedelta(hours=2),end=FIXTURE_TIME-timedelta(seconds=1))
    expired_wrapped=pack(b=make_bundle(compiler,raw,registry_digest,exp_key,expired))
    denied("expired fixture cert at trusted witnessed time rejected",lambda:verify(expired_wrapped),"outside validity")
    future_key,future=make_leaf(rk,root_cert,start=FIXTURE_TIME+timedelta(seconds=1),end=FIXTURE_TIME+timedelta(hours=2))
    future_wrapped=pack(b=make_bundle(compiler,raw,registry_digest,future_key,future))
    denied("not yet valid fixture cert rejected",lambda:verify(future_wrapped),"outside validity")
    wrong_san_key,wrong_san=make_leaf(rk,root_cert,san="https://wrong.fixture.invalid/")
    wrong_id=pack(b=make_bundle(compiler,raw,registry_digest,wrong_san_key,wrong_san))
    denied("fixture certificate signer identity mismatch rejected",lambda:verify(wrong_id),"SAN mismatch")
    statement=fixture_statement(raw,registry_digest);statement["predicate"]["witnessTime"]="2026-12-21T11:00:00+00:00"
    stale_witness=pack(b=make_bundle(compiler,raw,registry_digest,lk,leaf,statement))
    denied("signed fixture witness time mismatch rejected",lambda:verify(stale_witness),"trusted witness")
    statement=fixture_statement(raw,registry_digest);statement["predicate"]["sourceCommit"]="e"*40
    signed_wrong_commit=pack(b=make_bundle(compiler,raw,registry_digest,lk,leaf,statement))
    denied("signed source commit mismatch rejected",lambda:verify(signed_wrong_commit),"trusted witness")
    statement=fixture_statement(raw,registry_digest);statement["predicate"]["catalogRepositoryId"]=777
    signed_wrong_id=pack(b=make_bundle(compiler,raw,registry_digest,lk,leaf,statement))
    denied("signed fixture repository identity mismatch rejected",lambda:verify(signed_wrong_id),"trusted witness")
    # No invented expiry field or new feed TTL: existing signed schema is exact.
    test("production schema not extended with fixture or feed TTL",all(k not in compiled for k in ("fixtureOnly","expires","expiresAt","fixtureTime","registrySha256")))
    # Original test suite is executed as-is; no additional network or package installs.
    suite=subprocess.run([sys.executable,"-B",str(root/"tools/registry-v1/test_contract.py")],cwd=root/"tools/registry-v1",stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
    text=suite.stdout+"\n"+suite.stderr
    test("existing 19 registry/envelope tests pass",suite.returncode==0 and "Ran 19 tests" in text and "OK" in text)
    test("all selected source bytes unchanged",path_pins(root)==(variant,source_pins))
    return {"schema":"pgextwin.signed-feed-test-fixture-observation/v1",
            "sourceVariant":variant,"sourcePinsMatched":len(source_pins),
            "existingTests":19,"fixtureChecks":checks,"fixtureChecksPassed":sum(checks.values()),
            "staticCliSourceMarkers":exact_cli_contract(root),
            "fixtureOnlyVerifiedSignaturePositive":1,"fixtureSelectedItems":6,"fixtureAssetBindings":6,
            "fixtureCertValidityTest":"independent witnessed time; no feed expiry field or new TTL",
            "actualSigstoreVerification":None,"actualSignedFeed":False,"actualFeedRelease":False,
            "productionTrustRootSupplied":False,"realKeyAccessed":False,"realSignatureGenerated":False,
            "rawKeysOrBundlesWritten":False,"network":False,"published":False,"actualCliExecution":False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog-root",type=pathlib.Path,required=True,help="authorized local seed or #1443 candidate source only")
    args=parser.parse_args()
    root=args.catalog_root.resolve()
    result=run(root)
    print(json.dumps(result,sort_keys=True,indent=2))
    return 0

if __name__=="__main__":sys.exit(main())
