#!/usr/bin/env python3
"""Deterministic generator and verifier for unsigned signed-feed candidate v1.

Generates:
  - candidate-unsigned-feed.json  (unsigned feed candidate bound to candidate CLI SHA-256)
  - candidate-feed-assets.json    (unsigned asset manifest with SHA-256 & null official slots)

No signing keys, no real signing, no release/publication, no network access.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

PACK_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = PACK_DIR / "candidate-generation-input.json"
DEFAULT_OUTPUT_DIR = PACK_DIR / "generated"
DEFAULT_SCHEMA = PACK_DIR / "schema" / "signed-feed-candidate-v1.schema.json"

FEED_FILENAME = "candidate-unsigned-feed.json"
ASSETS_FILENAME = "candidate-feed-assets.json"

EXPECTED_CANDIDATE_CLI_SHA256 = (
    "ff25d23ee9c50babd55fe0d0e7708d4ae5368eaf77bb98711e65914764dd0863"
)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
SHA1_RE = re.compile(r"^[0-9a-f]{40}$")
SLUG_RE = re.compile(r"^[a-z][a-z0-9_-]{0,63}$")


def canonical_bytes(obj: Any) -> bytes:
    """Serialize deterministically as UTF-8 LF JSON with sorted keys."""
    return (json.dumps(obj, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def build_candidate_feed(input_doc: dict[str, Any]) -> dict[str, Any]:
    """Build deterministic unsigned signed-feed candidate payload from pinned input."""
    ev = input_doc["candidateBuildEvidence"]
    target = input_doc["catalogTarget"]
    official = input_doc["officialReleaseFields"]
    matrix = input_doc["matrix"]

    # Enforce strict non-fabrication of official Release fields
    for key in (
        "releaseTag",
        "cliDownloadUrl",
        "officialCliExeSha256",
        "sigstoreBundle",
        "signedEnvelopeSha256",
    ):
        if official.get(key) is not None:
            raise ValueError(f"officialReleaseFields.{key} must be null in unsigned candidate")

    entries = []
    total_slots = 0
    for name in sorted(matrix.keys()):
        majors = sorted(int(m) for m in matrix[name])
        entries.append(
            {
                "name": name,
                "pgMajors": majors,
                "slotCount": len(majors),
                "officialReleaseTag": None,
                "officialAssetUrl": None,
                "officialAssetSha256": None,
            }
        )
        total_slots += len(majors)

    payload_without_integrity = {
        "schemaVersion": "pgextwin.signed-feed-candidate/v1",
        "isCandidateOnly": True,
        "isOfficialRelease": False,
        "signed": False,
        "verificationLevel": "UNSIGNED_CANDIDATE_PRE_SIGN_ONLY",
        "extensionSignatureVerified": False,
        "publicationAuthorized": False,
        "installAuthorized": False,
        "catalogRepository": target["repository"],
        "catalogRepositoryId": int(target["catalogRepositoryId"]),
        "buildRepositoryId": int(target["buildRepositoryId"]),
        "supportedPgMajors": sorted(int(m) for m in target["supportedPgMajors"]),
        "candidateBuildEvidence": {
            "sourceRepository": ev["sourceRepository"],
            "sourceHead": ev["sourceHead"],
            "sourceHeadShort": ev["sourceHeadShort"],
            "cliV1CandidateBuildRunId": str(ev["cliV1CandidateBuildRunId"]),
            "cliV1CandidateBuildConclusion": ev["cliV1CandidateBuildConclusion"],
            "cliContractFixturesRunId": str(ev["cliContractFixturesRunId"]),
            "cliContractFixturesConclusion": ev["cliContractFixturesConclusion"],
            "signedFeedDryRunId": str(ev["signedFeedDryRunId"]),
            "signedFeedDryRunConclusion": ev["signedFeedDryRunConclusion"],
            "candidateCliExeSha256": ev["candidateCliExeSha256"],
            "candidateOnlyNotice": ev["candidateOnlyNotice"],
        },
        "officialReleaseFields": {
            "releaseTag": None,
            "cliDownloadUrl": None,
            "officialCliExeSha256": None,
            "sigstoreBundle": None,
            "signedEnvelopeSha256": None,
        },
        "extensionCount": len(entries),
        "slotCount": total_slots,
        "entries": entries,
    }

    payload_hash = sha256_bytes(canonical_bytes(payload_without_integrity))
    feed = dict(payload_without_integrity)
    feed["integrity"] = {
        "algorithm": "sha256",
        "canonicalPayloadSha256": payload_hash,
        "candidateCliExeSha256": ev["candidateCliExeSha256"],
        "matrixSourceSha256": target["matrixSourceSha256"],
    }
    return feed


def build_asset_manifest(
    feed: dict[str, Any],
    feed_bytes: bytes,
    input_bytes: bytes,
) -> dict[str, Any]:
    """Build deterministic unsigned asset manifest referencing generated feed artifact."""
    ev = feed["candidateBuildEvidence"]
    return {
        "schemaVersion": "pgextwin.signed-feed-candidate-assets/v1",
        "isCandidateOnly": True,
        "isOfficialRelease": False,
        "signed": False,
        "candidateCliExePin": {
            "filename": "pgextwin.exe",
            "sha256": ev["candidateCliExeSha256"],
            "sourceHead": ev["sourceHead"],
            "buildRunId": ev["cliV1CandidateBuildRunId"],
            "dryRunId": ev["signedFeedDryRunId"],
            "isCandidateValueOnly": True,
        },
        "inputSnapshot": {
            "filename": DEFAULT_INPUT.name,
            "sha256": sha256_bytes(input_bytes),
            "bytes": len(input_bytes),
        },
        "generatedAssets": [
            {
                "kind": "unsigned-candidate-feed",
                "filename": FEED_FILENAME,
                "sha256": sha256_bytes(feed_bytes),
                "bytes": len(feed_bytes),
                "canonicalPayloadSha256": feed["integrity"]["canonicalPayloadSha256"],
                "extensionCount": feed["extensionCount"],
                "slotCount": feed["slotCount"],
            }
        ],
        "officialReleaseUnresolved": {
            "releaseTag": None,
            "cliDownloadUrl": None,
            "officialCliExeSha256": None,
            "sigstoreBundle": None,
            "signedEnvelopeSha256": None,
        },
    }


def validate_feed_schema(feed: dict[str, Any], schema: dict[str, Any]) -> list[str]:
    """Strict offline validator matching schema/signed-feed-candidate-v1.schema.json."""
    errors: list[str] = []
    req_top = set(schema["required"])
    actual_top = set(feed.keys())
    if actual_top != req_top:
        missing = sorted(req_top - actual_top)
        extra = sorted(actual_top - req_top)
        if missing:
            errors.append(f"Missing top-level keys: {missing}")
        if extra:
            errors.append(f"Unexpected top-level keys: {extra}")
        return errors

    const_checks = {
        "schemaVersion": "pgextwin.signed-feed-candidate/v1",
        "isCandidateOnly": True,
        "isOfficialRelease": False,
        "signed": False,
        "verificationLevel": "UNSIGNED_CANDIDATE_PRE_SIGN_ONLY",
        "extensionSignatureVerified": False,
        "publicationAuthorized": False,
        "installAuthorized": False,
        "catalogRepository": "pgextwin/catalog",
        "catalogRepositoryId": 1512723737,
        "buildRepositoryId": 1512723678,
    }
    for k, expected in const_checks.items():
        if feed.get(k) != expected or type(feed.get(k)) is not type(expected):
            errors.append(f"Field {k!r} must equal {expected!r}, got {feed.get(k)!r}")

    ev = feed["candidateBuildEvidence"]
    req_ev = set(schema["properties"]["candidateBuildEvidence"]["required"])
    if set(ev.keys()) != req_ev:
        errors.append("candidateBuildEvidence keys mismatch schema")
    else:
        if not SHA1_RE.fullmatch(str(ev["sourceHead"])):
            errors.append("candidateBuildEvidence.sourceHead must be 40-char hex")
        if not SHA256_RE.fullmatch(str(ev["candidateCliExeSha256"])):
            errors.append("candidateBuildEvidence.candidateCliExeSha256 must be 64-char hex")
        for run_k in ("cliV1CandidateBuildRunId", "cliContractFixturesRunId", "signedFeedDryRunId"):
            if not str(ev[run_k]).isdigit():
                errors.append(f"candidateBuildEvidence.{run_k} must be numeric string")

    off = feed["officialReleaseFields"]
    req_off = set(schema["properties"]["officialReleaseFields"]["required"])
    if set(off.keys()) != req_off:
        errors.append("officialReleaseFields keys mismatch schema")
    else:
        for k in req_off:
            if off[k] is not None:
                errors.append(f"officialReleaseFields.{k} must be null, got {off[k]!r}")

    entries = feed["entries"]
    if not isinstance(entries, list) or len(entries) != feed["extensionCount"]:
        errors.append("entries length does not match extensionCount")
    else:
        seen_names = set()
        slot_sum = 0
        req_entry = set(schema["properties"]["entries"]["items"]["required"])
        for entry in entries:
            if set(entry.keys()) != req_entry:
                errors.append(f"Entry keys mismatch schema for {entry.get('name')!r}")
                continue
            name = entry["name"]
            if not SLUG_RE.fullmatch(str(name)):
                errors.append(f"Invalid extension slug: {name!r}")
            if name in seen_names:
                errors.append(f"Duplicate extension entry: {name!r}")
            seen_names.add(name)
            majors = entry["pgMajors"]
            if not isinstance(majors, list) or len(majors) != entry["slotCount"]:
                errors.append(f"slotCount mismatch for {name}")
            slot_sum += len(majors)
            for null_k in ("officialReleaseTag", "officialAssetUrl", "officialAssetSha256"):
                if entry[null_k] is not None:
                    errors.append(f"Entry {name}.{null_k} must be null")
        if slot_sum != feed["slotCount"]:
            errors.append(f"Sum of entry slots ({slot_sum}) != feed.slotCount ({feed['slotCount']})")

    integ = feed["integrity"]
    req_integ = set(schema["properties"]["integrity"]["required"])
    if set(integ.keys()) != req_integ:
        errors.append("integrity keys mismatch schema")
    else:
        if integ["algorithm"] != "sha256":
            errors.append("integrity.algorithm must be 'sha256'")
        for hkey in ("canonicalPayloadSha256", "candidateCliExeSha256", "matrixSourceSha256"):
            if not SHA256_RE.fullmatch(str(integ[hkey])):
                errors.append(f"integrity.{hkey} must be 64-char hex")

    return errors


def verify_generated_outputs(
    input_path: Path = DEFAULT_INPUT,
    output_dir: Path = DEFAULT_OUTPUT_DIR,
    schema_path: Path = DEFAULT_SCHEMA,
    expected_cli_sha256: str = EXPECTED_CANDIDATE_CLI_SHA256,
) -> dict[str, Any]:
    """Verify schema, hash integrity, determinism, and candidate CLI SHA-256 pin."""
    errors: list[str] = []
    feed_path = output_dir / FEED_FILENAME
    assets_path = output_dir / ASSETS_FILENAME

    for p in (input_path, schema_path, feed_path, assets_path):
        if not p.is_file():
            errors.append(f"Missing required file: {p}")
    if errors:
        return {"ok": False, "errors": errors}

    input_bytes = input_path.read_bytes()
    input_doc = json.loads(input_bytes.decode("utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    feed_bytes = feed_path.read_bytes()
    feed = json.loads(feed_bytes.decode("utf-8"))
    assets_bytes = assets_path.read_bytes()
    assets = json.loads(assets_bytes.decode("utf-8"))

    # 1. Schema validation
    errors.extend(validate_feed_schema(feed, schema))

    # 2. Candidate CLI SHA-256 tamper check
    feed_cli_sha = feed.get("candidateBuildEvidence", {}).get("candidateCliExeSha256")
    integ_cli_sha = feed.get("integrity", {}).get("candidateCliExeSha256")
    asset_cli_sha = assets.get("candidateCliExePin", {}).get("sha256")
    if feed_cli_sha != expected_cli_sha256:
        errors.append(f"candidateCliExeSha256 mismatch in feed: {feed_cli_sha!r} != {expected_cli_sha256!r}")
    if integ_cli_sha != expected_cli_sha256:
        errors.append(f"candidateCliExeSha256 mismatch in feed.integrity: {integ_cli_sha!r}")
    if asset_cli_sha != expected_cli_sha256:
        errors.append(f"candidateCliExeSha256 mismatch in assets manifest: {asset_cli_sha!r}")

    # 3. Canonical payload hash integrity check
    payload_no_integ = {k: v for k, v in feed.items() if k != "integrity"}
    recomputed_payload_sha = sha256_bytes(canonical_bytes(payload_no_integ))
    if feed.get("integrity", {}).get("canonicalPayloadSha256") != recomputed_payload_sha:
        errors.append("canonicalPayloadSha256 tamper/mismatch detected")

    # 4. Asset manifest hash integrity check
    gen_assets = assets.get("generatedAssets", [])
    if len(gen_assets) != 1:
        errors.append("generatedAssets must contain exactly 1 feed entry")
    else:
        entry = gen_assets[0]
        actual_feed_sha = sha256_bytes(feed_bytes)
        if entry.get("sha256") != actual_feed_sha:
            errors.append("candidate-unsigned-feed.json SHA-256 mismatch in asset manifest")
        if entry.get("bytes") != len(feed_bytes):
            errors.append("candidate-unsigned-feed.json byte length mismatch in asset manifest")
        if entry.get("canonicalPayloadSha256") != recomputed_payload_sha:
            errors.append("canonicalPayloadSha256 mismatch in asset manifest")

    # 5. Byte-for-byte determinism check against fresh regeneration
    expected_feed = build_candidate_feed(input_doc)
    expected_feed_bytes = canonical_bytes(expected_feed)
    expected_assets = build_asset_manifest(expected_feed, expected_feed_bytes, input_bytes)
    expected_assets_bytes = canonical_bytes(expected_assets)
    if feed_bytes != expected_feed_bytes:
        errors.append("Determinism check failed: candidate-unsigned-feed.json differs from regenerated bytes")
    if assets_bytes != expected_assets_bytes:
        errors.append("Determinism check failed: candidate-feed-assets.json differs from regenerated bytes")

    return {
        "ok": len(errors) == 0,
        "schemaVersion": feed.get("schemaVersion"),
        "extensionCount": feed.get("extensionCount"),
        "slotCount": feed.get("slotCount"),
        "candidateCliExeSha256": feed_cli_sha,
        "feedFileSha256": sha256_bytes(feed_bytes),
        "canonicalPayloadSha256": recomputed_payload_sha,
        "assetsFileSha256": sha256_bytes(assets_bytes),
        "signed": feed.get("signed"),
        "isOfficialRelease": feed.get("isOfficialRelease"),
        "errors": errors,
    }


def generate(input_path: Path, output_dir: Path) -> dict[str, Any]:
    input_bytes = input_path.read_bytes()
    input_doc = json.loads(input_bytes.decode("utf-8"))
    feed = build_candidate_feed(input_doc)
    feed_bytes = canonical_bytes(feed)
    assets = build_asset_manifest(feed, feed_bytes, input_bytes)
    assets_bytes = canonical_bytes(assets)

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / FEED_FILENAME).write_bytes(feed_bytes)
    (output_dir / ASSETS_FILENAME).write_bytes(assets_bytes)
    return {
        "feedPath": str(output_dir / FEED_FILENAME),
        "feedSha256": sha256_bytes(feed_bytes),
        "feedBytes": len(feed_bytes),
        "assetsPath": str(output_dir / ASSETS_FILENAME),
        "assetsSha256": sha256_bytes(assets_bytes),
        "assetsBytes": len(assets_bytes),
        "extensionCount": feed["extensionCount"],
        "slotCount": feed["slotCount"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate or verify unsigned signed-feed candidate v1.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--verify", action="store_true", help="Verify generated artifacts instead of writing.")
    args = parser.parse_args(argv)

    if args.verify:
        result = verify_generated_outputs(args.input, args.output_dir, args.schema)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["ok"] else 1

    result = generate(args.input, args.output_dir)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
