#!/usr/bin/env python3
"""Offline fixture tests of the four historical HTTP receipt locator.

All archive/approval/receipt contents are explicitly synthetic and remain in
memory. No vault, network, artifact API, old Run or actual receipt is accessed.
"""
import argparse
import contextlib
import copy
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import types
from unittest.mock import patch
import zipfile

ROOT=Path(__file__).resolve().parents[2]
SCRIPT=ROOT/"scripts/recover-http-private-originals.py"
LOCK=ROOT/"docs/final-witness-recovery-v1/http-original-and-replacement-lock.json"
ZIP=zipfile.ZipFile
VAULT="/fixture-vault"
LOCKPATH="/fixture-lock.json"


def require(ok, reason):
    if not ok: raise AssertionError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def raw(value):
    return json.dumps(value,separators=(",",":"),sort_keys=True).encode()


def archive(member, repacked=False):
    b=io.BytesIO()
    with ZIP(b,"w",compression=zipfile.ZIP_STORED) as z:
        z.writestr("readback.json",member)
        if repacked:
            z.writestr("fixture-extra.txt",b"fixture non-receipt member")
    return b.getvalue()


def fixtures(rows):
    """Alternate self-repinned rows; none of these bytes are historical."""
    alternative=copy.deepcopy(rows)
    files={}
    for row in alternative:
        pg=row["pg"]
        b=raw({"fixtureOnly":True,"scope":"NOT_A_HISTORICAL_RECEIPT","testPg":pg})
        a=raw({"fixtureOnly":True,"scope":"NOT_AN_APPROVAL","testPg":pg})
        z=archive(b)
        row.update(zipBytes=len(z),zipSha=sha(z),readbackBytes=len(b),
                   readbackSha=sha(b),approval=sha(a))
        files[f"{VAULT}/fixture-{row['id']}-original.zip"]=z
        files[f"{VAULT}/fixture-{row['id']}-member.json"]=b
        files[f"{VAULT}/fixture-{row['id']}-repacked.zip"]=archive(b,True)
        files[f"{VAULT}/approval-pr{row['pr']}.json"]=a
    return alternative,files


class MemoryVault:
    def __init__(self,files=None,lock=None):
        self.files=dict(files or {})
        if lock is not None:self.files[LOCKPATH]=lock
        self.walks=0
        self.root_resolves=0
        self.vault_reads=[]

    def path(self,value):
        vault=self
        class VirtualPath:
            def __init__(self,v):self.p=PurePosixPath(str(v))
            def __str__(self):return str(self.p)
            def __truediv__(self,v):return VirtualPath(self.p/v)
            @property
            def suffix(self):return self.p.suffix
            @property
            def name(self):return self.p.name
            def relative_to(self,o):return self.p.relative_to(PurePosixPath(str(o)))
            def resolve(self,strict=True):
                if str(self)==VAULT:vault.root_resolves+=1
                return self
            def is_dir(self):return str(self)==VAULT
            def is_symlink(self):return False
            def lstat(self):
                return types.SimpleNamespace(st_mode=stat.S_IFREG|0o444,st_size=len(vault.files[str(self)]))
            def read_bytes(self):
                if str(self).startswith(VAULT+"/"):vault.vault_reads.append(str(self))
                return vault.files[str(self)]
            def read_text(self,encoding="utf-8"):return self.read_bytes().decode(encoding)
        return VirtualPath(value)

    def walk(self,root,followlinks=False):
        require(str(root)==VAULT and followlinks is False,"fixture walk outside vault")
        self.walks+=1
        names=sorted(PurePosixPath(k).name for k in self.files if k.startswith(VAULT+"/"))
        return iter([(VAULT,[],names)])

    def open_zip(self,source,*args,**kwargs):
        if not isinstance(source,io.BytesIO):
            source=io.BytesIO(source.read_bytes())
        return ZIP(source,*args,**kwargs)

    @contextlib.contextmanager
    def context(self,m):
        with patch.object(m.pathlib,"Path",side_effect=self.path), \
             patch.object(m.os,"walk",side_effect=self.walk), \
             patch.object(m.zipfile,"ZipFile",side_effect=self.open_zip):
            yield

    def assert_untouched(self):
        require(self.walks==0 and self.root_resolves==0 and not self.vault_reads,
                "unreviewed rows reached selected vault")


def module(name,data):
    m=types.ModuleType(name);exec(compile(data,name,"exec"),m.__dict__);return m


def scan(m,vault,rows,paths=False,internal=False):
    with vault.context(m):
        fn=m._scan_candidates if internal else m.scan
        return fn(vault.path(VAULT),rows,paths,True)


def cli(m,vault):
    output=io.StringIO()
    with vault.context(m),patch.object(sys,"argv",[
            "fixture","--private-root",VAULT,"--lock",LOCKPATH,"--scan-renamed"]),contextlib.redirect_stdout(output):
        m.main()
    return json.loads(output.getvalue())


def all_reports(result):
    return [entry for groups in result["slots"].values() for values in groups.values() for entry in values]


def report_shape(result,paths=False):
    require(len(result["slots"])==4 and result["formalBindingCount"]==0,
            "wrong fixture roster")
    for groups in result["slots"].values():
        require(len(groups["originalZip"])==1 and len(groups["exactReadbackOnly"])==2
                and len(groups["trueApprovalFile"])==1,"incorrect fixture classifications")
        require(groups["originalZip"][0]["crcPassed"] is True,"original fixture CRC")
        require({x["source"] for x in groups["exactReadbackOnly"]}=={
                "standalone-member","member-in-unverified-container"},"readback classification")
        require(all(x["originalOuterZipProved"] is False for x in groups["exactReadbackOnly"]),
                "detached receipt falsely promoted")
    require(len(all_reports(result))==16 and all(("privateRelativePath" in x)==paths for x in all_reports(result)),
            "matching path/privacy policy")


def deny(m,rows,files=None):
    vault=MemoryVault(files)
    try:scan(m,vault,rows)
    except ValueError as e:require(str(e)=="UNREVIEWED_HTTP_HISTORICAL_IDENTITY","wrong denial")
    else:raise AssertionError("unreviewed historical identity accepted")
    vault.assert_untouched()


def deny_cli(m,lock,files):
    vault=MemoryVault(files,lock)
    try:cli(m,vault)
    except SystemExit as e:require(e.code=="HOLD_UNREVIEWED_HTTP_HISTORICAL_IDENTITY","wrong CLI denial")
    else:raise AssertionError("unreviewed historical identity accepted at CLI")
    vault.assert_untouched()


def run_tests(m,lock,prior=None):
    rows=lock["historicalReceipts"]
    alt,files=fixtures(rows)
    lock_alt={**lock,"historicalReceipts":alt}

    # The old public CLI and old scan component accept the replacement
    # historical identity and falsely classify the explicitly synthetic bytes.
    if prior:
        old=scan(prior,MemoryVault(files),alt)
        report_shape(old)
        old_cli=cli(prior,MemoryVault(files,raw(lock_alt)))
        require(old_cli==old,"prior CLI fixture result")
    deny(m,alt,files)
    deny_cli(m,raw(lock_alt),files)

    # Byte matching logic itself does not acquire original authority. Run
    # only the internal component over synthetic candidates for regression.
    good_internal=scan(m,MemoryVault(files),alt,internal=True)
    report_shape(good_internal)
    report_shape(scan(m,MemoryVault(files),alt,paths=True,internal=True),paths=True)
    # Unchanged fixed public history, not a fabricated positive old receipt.
    normal=cli(m,MemoryVault({},raw(lock)))
    require(not all_reports(normal),"empty fixture vault recovered something")
    reorder=copy.deepcopy(lock)
    reorder["historicalReceipts"].reverse()
    reorder["fixtureUnrelatedNote"]="planning fields are not historical identity"
    require(cli(m,MemoryVault({},raw(reorder)))==normal,"unrelated note/ordering changed history")
    require(scan(m,MemoryVault(),rows)==normal,"direct original-lock path")
    changed=copy.deepcopy(lock)
    changed["historicalReceipts"][0]["proposedReplacement"]["runId"]="fixture-future-run"
    require(cli(m,MemoryVault({},raw(changed)))==normal,"unrelated future plan changed history")

    # Given the *real* pinned row, an unrelated same-size fixture candidate
    # cannot become an original or detached receipt. Do not fetch actual bytes.
    r=rows[0]
    b=raw({"fixtureOnly":True})+b" "*(r["readbackBytes"]-len(raw({"fixtureOnly":True})))
    wrong={f"{VAULT}/fixture-{r['id']}-member.json":b,
           f"{VAULT}/fixture-{r['id']}-archive.zip":b"x"*r["zipBytes"]}
    require(not all_reports(scan(m,MemoryVault(wrong),rows)),"wrong historical digest accepted")

    variants=[]
    for k,v in (
        ("slot_key","http|16"),("pg",float(rows[0]["pg"])),("id",rows[0]["id"]+1),
        ("run","other-fixture-run"),("pr",True),("head","0"*40),("receipt_repo","fixture/other"),
        ("zipBytes",float(rows[0]["zipBytes"])),("zipSha","0"*64),
        ("readbackBytes",rows[0]["readbackBytes"]+1),("readbackSha","0"*64),
        ("approval","0"*64),("required_receipt_member","another.json"),
    ):
        changed=copy.deepcopy(rows);changed[0][k]=v;variants.append(changed)
    missing=copy.deepcopy(rows);del missing[0]["approval"];variants.append(missing)
    duplicate=copy.deepcopy(rows);duplicate[-1]=copy.deepcopy(duplicate[0]);variants.append(duplicate)
    variants.append(rows[:-1])
    variants.append(rows+[copy.deepcopy(rows[0])])
    for changed in variants:deny(m,changed,files)
    # No duplicate-key normalization when reading the lock. Raw candidate
    # receipt JSON is still only examined using the existing exact digest.
    duplicate_json=b'{"historicalReceipts":[],'+raw(lock)[1:]
    deny_cli(m,duplicate_json,files)
    nonfinite=copy.deepcopy(lock);nonfinite["fixtureInvalidJson"]=float("inf")
    deny_cli(m,raw(nonfinite),files)
    deny_cli(m,b"[]",files)
    return {"oldFalseHistoryReports":16 if prior else None,
            "oldFalseHistoryFixtureSlots":4 if prior else None,
            "oldFalseHistoryEntryPaths":2 if prior else None,
            "replacementLockDenialsBeforeVaultAccess":2,
            "alternateIdentityDenialsBeforeVaultAccess":len(variants),
            "malformedLockDenialsBeforeVaultAccess":3,
            "knownFixedIdentityNormalCases":4,"wrongDigestNoRecovery":1,
            "internalClassificationAndPathCases":2,
            "fixedChecksPassed":2+len(variants)+3+4+1+2,
            "actualRecoveredHistoricalSlots":0,"actualOldReceiptBytesFetched":0,
            "formalBindingCount":0}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--script",type=Path,default=SCRIPT)
    p.add_argument("--lock",type=Path,default=LOCK)
    p.add_argument("--prior-script",type=Path)
    a=p.parse_args()
    m=module("current",a.script.read_bytes())
    prior=module("prior",a.prior_script.read_bytes()) if a.prior_script else None
    print(json.dumps(run_tests(m,json.loads(a.lock.read_bytes()),prior),sort_keys=True))


if __name__=="__main__":main()
