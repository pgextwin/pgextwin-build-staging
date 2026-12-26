#!/usr/bin/env python3
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

PACK_DIR = Path(__file__).resolve().parent
MANIFEST_PATH = PACK_DIR / "notice83-spdx-actual-generation-manifest.json"
SPDX_DIR = PACK_DIR / "spdx"

FORBIDDEN_STRINGS = [
    "OWNER_PRIVATE_EVIDENCE_STORE",
    "bbcb6e440e",
    "9cad39bc0e",
    "98b2e6a9a3823ce136765a99dd03ec967a0fff8e",
    "1717da22",
    "/tmp/",
    "/working_dir/",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def test_partition_and_counts(manifest):
    counts = manifest["counts"]
    gen = manifest["generatedSlots"]
    missing = manifest["missingSlots"]

    assert counts["totalNoticeSlots"] == 83
    assert counts["numeratorBefore"] == 0
    assert counts["numeratorAfter"] == 6
    assert counts["increment"] == 6
    assert counts["generatedSlots"] == len(gen) == 6
    assert counts["missingSlots"] == len(missing) == 77
    assert len(gen) + len(missing) == 83

    gen_keys = {g["slot"] for g in gen}
    miss_keys = {m["slot"] for m in missing}
    assert len(gen_keys) == 6
    assert len(miss_keys) == 77
    assert gen_keys.isdisjoint(miss_keys)
    assert gen_keys == {
        "pg_cron|16",
        "orafce|15",
        "orafce|16",
        "orafce|17",
        "orafce|18",
        "orafce|19",
    }
    for m in missing:
        assert m["spdxGenerated"] is False
        assert m["reason"] == "NO_REAL_095EBFC6_PACKAGE_ZIP_OR_RECEIPT"


def test_spdx_files_strictly_match_manifest_and_schema(manifest):
    actual_spdx_files = sorted(p.name for p in SPDX_DIR.glob("*.spdx.json"))
    expected_spdx_files = sorted(Path(g["spdxRelativePath"]).name for g in manifest["generatedSlots"])
    assert actual_spdx_files == expected_spdx_files, (
        f"SPDX file roster mismatch: {actual_spdx_files} != {expected_spdx_files}"
    )
    assert len(actual_spdx_files) == 6

    for g in manifest["generatedSlots"]:
        spdx_path = PACK_DIR / g["spdxRelativePath"]
        assert spdx_path.is_file(), f"Missing SPDX file: {spdx_path}"
        raw = spdx_path.read_bytes()
        assert len(raw) == g["spdxBytes"]
        assert hashlib.sha256(raw).hexdigest() == g["spdxSha256"]

        doc = json.loads(raw.decode("utf-8"))
        assert doc.get("spdxVersion") == "SPDX-2.3"
        assert doc.get("dataLicense") == "CC0-1.0"
        assert doc.get("SPDXID") == "SPDXRef-DOCUMENT"
        assert urlparse(doc.get("documentNamespace", "")).scheme in ("http", "https")
        creators = doc.get("creationInfo", {}).get("creators", [])
        assert "Tool: syft-1.54.1" in creators

        expected_stem = Path(g["transportZipName"]).stem
        packages = doc.get("packages", [])
        root_pkg = next((p for p in packages if p.get("name") == expected_stem), None)
        assert root_pkg is not None, f"Root package {expected_stem} missing in {spdx_path.name}"
        assert str(root_pkg.get("versionInfo")) == g["upstreamVersion"]
        assert root_pkg.get("supplier") == "Organization: pgextwin"

        root_sha = next(
            (c.get("checksumValue", "").lower() for c in root_pkg.get("checksums", []) if c.get("algorithm") == "SHA256"),
            None,
        )
        assert root_sha == g["unsignedInnerZipSha256"]

        root_id = root_pkg["SPDXID"]
        rels = doc.get("relationships", [])
        describes_rel = any(
            r.get("spdxElementId") == "SPDXRef-DOCUMENT"
            and r.get("relationshipType") == "DESCRIBES"
            and r.get("relatedSpdxElement") == root_id
            for r in rels
        )
        describes_prop = root_id in (doc.get("documentDescribes") or [])
        assert describes_rel or describes_prop
        assert g["validateSbomPyPassed"] is True
        assert all(d["matchedPr1068"] for d in g["noticeDeltasVerified"])


def test_governance_and_hygiene(manifest):
    gov = manifest["governance"]
    assert gov["draftOnly"] is True
    assert gov["formalCatalogInclusion"] is False
    assert gov["published"] is False
    assert gov["signed"] is False
    assert gov["merged"] is False
    assert gov["upstreamSent"] is False
    assert gov["formalBindingCount"] == 0
    assert gov["noticeBoundReadyBatchRestarted"] is False

    for path in sorted(PACK_DIR.rglob("*")):
        if not path.is_file() or path.name == Path(__file__).name:
            continue
        text = path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_STRINGS:
            assert forbidden not in text, f"Forbidden string {forbidden!r} found in {path}"
        emails = EMAIL_RE.findall(text)
        assert not emails, f"Unexpected email address(es) {emails} found in {path}"


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    tests = [
        ("partition_and_counts", test_partition_and_counts),
        ("spdx_files_strictly_match_manifest_and_schema", test_spdx_files_strictly_match_manifest_and_schema),
        ("governance_and_hygiene", test_governance_and_hygiene),
    ]
    for name, fn in tests:
        fn(manifest)
        print(f"PASS: {name}")
    print(f"ALL {len(tests)}/{len(tests)} TESTS PASSED.")


if __name__ == "__main__":
    main()
