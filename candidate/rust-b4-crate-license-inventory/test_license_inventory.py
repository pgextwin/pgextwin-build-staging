#!/usr/bin/env python3
import hashlib
import io
import tarfile
import unittest
from license_inventory import read_crate, notice_indication, sha, identify_pinned_root_license

def archive(entries):
    out=io.BytesIO()
    with tarfile.open(fileobj=out,mode="w:gz") as tf:
        for path,data in entries.items():
            b=data.encode()
            member=tarfile.TarInfo("sample-1.2.3/"+path)
            member.size=len(b)
            tf.addfile(member,io.BytesIO(b))
    return out.getvalue()

class TestInventory(unittest.TestCase):
    def test_checksum_and_license_evidence(self):
        payload=archive({"Cargo.toml":'[package]\nname="sample"\nversion="1.2.3"\nlicense="MIT OR Apache-2.0"\n',
            "LICENSE-MIT":"not an official license, fixture only","NOTICE":"fixture only"})
        p={"name":"sample","version":"1.2.3","checksum":sha(payload)}
        result=read_crate(p,lambda _url:payload)
        self.assertEqual(result["status"],"license-expression-read")
        self.assertEqual(result["license"],"MIT OR Apache-2.0")
        self.assertEqual(result["notice_indication"],"retain-if-distributed")
        self.assertEqual(len(result["license_files"]),2)
        self.assertEqual(result["archive_sha256"],p["checksum"])
    def test_sha_mismatch_never_claims_license(self):
        payload=archive({"Cargo.toml":'[package]\nname="sample"\nversion="1.2.3"\nlicense="MIT"\n'})
        p={"name":"sample","version":"1.2.3","checksum":"0"*64}
        result=read_crate(p,lambda _url:payload)
        self.assertEqual(result["status"],"checksum_mismatch")
        self.assertIsNone(result["license"])
        self.assertEqual(result["notice_indication"],"unknown")
    def test_manifest_version_mismatch(self):
        payload=archive({"Cargo.toml":'[package]\nname="sample"\nversion="2.0.0"\nlicense="MIT"\n'})
        p={"name":"sample","version":"1.2.3","checksum":sha(payload)}
        result=read_crate(p,lambda _url:payload)
        self.assertEqual(result["status"],"manifest_identity_mismatch")
        self.assertIsNone(result["license"])
    def test_license_file_only_unknown(self):
        payload=archive({"Cargo.toml":'[package]\nname="sample"\nversion="1.2.3"\nlicense-file="custom.txt"\n',
            "custom.txt":"fixture unidentified license"})
        p={"name":"sample","version":"1.2.3","checksum":sha(payload)}
        result=read_crate(p,lambda _url:payload)
        self.assertEqual(result["status"],"license-file-only-unclassified")
        self.assertEqual(result["notice_indication"],"unknown")
        self.assertEqual(result["license_files"][0]["path"],"custom.txt")
    def test_unknown_and_alternative(self):
        self.assertEqual(notice_indication("MIT OR 0BSD"),"review-choice-if-distributed")
        self.assertEqual(notice_indication("MIT AND GPL-3.0-only"),"review-expression-if-distributed")
        self.assertEqual(notice_indication("Apache-2.0 WITH LLVM-exception"),"review-expression-if-distributed")
        self.assertEqual(notice_indication("CC0-1.0"),"no-general-retention-indicated-review-if-distributed")
        self.assertEqual(notice_indication(None),"unknown")
        self.assertEqual(notice_indication("Zlib"),"review-license-specific-scope-if-distributed")
        self.assertEqual(notice_indication("BSL-1.0"),"review-license-specific-scope-if-distributed")
    def test_pinned_root_heading(self):
        self.assertEqual(identify_pinned_root_license({},b"Apache License\nVersion 2.0, January 2004\n"),("Apache-2.0","fixed upstream LICENSE version heading","license-text-heading-read"))
        self.assertEqual(identify_pinned_root_license({},b"Unknown fixture title\n")[0],None)
    def test_archive_unavailable(self):
        p={"name":"sample","version":"1.2.3","checksum":"0"*64}
        def fail(_): raise TimeoutError()
        result=read_crate(p,fail)
        self.assertEqual(result["status"],"archive_or_manifest_unavailable_TimeoutError")
        self.assertEqual(result["notice_indication"],"unknown")

if __name__=="__main__":
    unittest.main()
