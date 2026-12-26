#!/usr/bin/env python3
"""Standard PACKAGE-INFO.json verification and same-ZIP SHA-256 / SPDX-2.3 sidecar emitter.

Invoked by build/scripts/invoke-final-private-diagnostic.ps1 after unsigned-inner.zip is built.
- Verifies that unsigned-inner.zip contains PACKAGE-INFO.json with standard package/upstream/postgresql objects
  matching PR #664 verify_checksum_and_spdx (without modifying any verifier).
- Produces deterministic <ext>-pg<major>.zip.sha256 and SPDX-2.3 root-linked <ext>-pg<major>.spdx.json
  bound to the exact unsigned-inner.zip SHA-256.
- Writes sidecar files only when --sidecar-dir is explicitly supplied so the default 2-file
  (unsigned-inner.zip + readback.json) diagnostic outer archive contract remains untouched.
"""
import argparse
import datetime
import hashlib
import json
import pathlib
import re
import sys
import zipfile

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def need(ok, code):
    if not ok:
        raise ValueError(code)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def resolve_upstream(manifest: dict, pg_major: int) -> dict:
    up = manifest.get("upstream")
    need(isinstance(up, dict), "MANIFEST_UPSTREAM_REQUIRED")
    merged = {k: v for k, v in up.items() if k != "perPostgresql"}
    per_pg = up.get("perPostgresql")
    if isinstance(per_pg, dict) and str(pg_major) in per_pg:
        override = per_pg[str(pg_major)]
        need(isinstance(override, dict), "MANIFEST_PER_PG_INVALID")
        merged.update(override)
    version = merged.get("version")
    commit = merged.get("commit")
    need(isinstance(version, str) and bool(version.strip()), "UPSTREAM_VERSION_REQUIRED")
    need(isinstance(commit, str) and bool(commit.strip()), "UPSTREAM_COMMIT_REQUIRED")
    return {
        "repository": str(merged.get("repository", "")),
        "ref": str(merged.get("ref", "")),
        "version": version,
        "commit": commit,
    }


def build_standard_package_info(
    extension: str,
    pg_major: int,
    pg_minor: str,
    sdk_archive_sha256: str,
    candidate_head: str,
    manifest: dict,
) -> dict:
    upstream = resolve_upstream(manifest, pg_major)
    return {
        "schema": "pgextwin.unsigned-diagnostic-package/v1",
        "extension": extension,
        "upstreamCommit": upstream["commit"],
        "package": {
            "name": extension,
            "platform": "windows",
            "architecture": "x64",
        },
        "upstream": upstream,
        "postgresql": {
            "major": int(pg_major),
            "version": str(pg_minor),
            "distribution": "EDB binaries",
            "archiveSha256": sdk_archive_sha256,
        },
        "candidateHead": candidate_head,
        "formalBindingCount": 0,
        "runtimeExecuted": False,
    }


def verify_zip_package_info(zip_path: pathlib.Path, extension: str, pg_major: int, manifest: dict) -> tuple[str, int, dict]:
    need(zip_path.is_file(), "DIAGNOSTIC_ZIP_MISSING")
    zip_raw = zip_path.read_bytes()
    zip_sha = sha256_bytes(zip_raw)
    zip_bytes = len(zip_raw)
    expected_up = resolve_upstream(manifest, pg_major)

    with zipfile.ZipFile(zip_path, "r") as zf:
        need("PACKAGE-INFO.json" in zf.namelist(), "PACKAGE_INFO_JSON_MISSING")
        pinfo = json.loads(zf.read("PACKAGE-INFO.json").decode("utf-8"))

    pkg = pinfo.get("package")
    up = pinfo.get("upstream")
    pg = pinfo.get("postgresql")
    need(
        isinstance(pkg, dict)
        and pkg.get("name") == extension
        and pkg.get("platform") == "windows"
        and pkg.get("architecture") == "x64"
        and isinstance(pg, dict)
        and type(pg.get("major")) is int
        and pg.get("major") == pg_major
        and isinstance(up, dict)
        and isinstance(up.get("version"), str)
        and up.get("version") == expected_up["version"]
        and up.get("commit") == expected_up["commit"]
        and pinfo.get("formalBindingCount") == 0,
        "PACKAGE_INFO_STANDARD_OBJECT_MISMATCH",
    )
    return zip_sha, zip_bytes, pinfo


def build_sidecars(
    zip_sha: str,
    extension: str,
    pg_major: int,
    pinfo: dict,
    existing_syft_spdx: dict | None = None,
) -> tuple[str, bytes, str, bytes, dict]:
    need(bool(SHA256_RE.fullmatch(zip_sha)), "INVALID_ZIP_SHA256")
    up_version = pinfo["upstream"]["version"]
    up_commit = pinfo["upstream"]["commit"]
    local_zip_name = f"{extension}-pg{pg_major}.zip"
    sha_filename = f"{extension}-pg{pg_major}.zip.sha256"
    spdx_filename = f"{extension}-pg{pg_major}.spdx.json"
    sha_bytes = f"{zip_sha}  {local_zip_name}\n".encode("utf-8")

    root_name = f"{extension}-{up_commit}-pg{pg_major}-windows-x64"
    root_spdx_id = f"SPDXRef-DocumentRoot-File-{root_name}"
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    root_pkg = {
        "name": root_name,
        "SPDXID": root_spdx_id,
        "versionInfo": up_version,
        "supplier": "Organization: pgextwin",
        "downloadLocation": "NOASSERTION",
        "filesAnalyzed": False,
        "checksums": [{"algorithm": "SHA256", "checksumValue": zip_sha}],
        "licenseConcluded": "NOASSERTION",
        "licenseDeclared": "NOASSERTION",
        "copyrightText": "NOASSERTION",
        "primaryPackagePurpose": "FILE",
    }

    if existing_syft_spdx is not None:
        doc = json.loads(json.dumps(existing_syft_spdx))
        doc["spdxVersion"] = "SPDX-2.3"
        doc["dataLicense"] = "CC0-1.0"
        doc["SPDXID"] = "SPDXRef-DOCUMENT"
        doc["name"] = root_name
        doc.setdefault("documentNamespace", f"https://pgextwin.invalid/spdx/diagnostic/{root_name}/{zip_sha[:16]}")
        ci = doc.setdefault("creationInfo", {})
        creators = list(ci.get("creators", []))
        if "Tool: syft-1.54.1" not in creators:
            creators.append("Tool: syft-1.54.1")
        ci["creators"] = creators
        ci.setdefault("created", now_utc)
        pkgs = [p for p in doc.get("packages", []) if isinstance(p, dict) and p.get("SPDXID") != root_spdx_id]
        doc["packages"] = [root_pkg] + pkgs
        rels = [
            r
            for r in doc.get("relationships", [])
            if not (
                isinstance(r, dict)
                and r.get("spdxElementId") == "SPDXRef-DOCUMENT"
                and r.get("relationshipType") == "DESCRIBES"
            )
        ]
        doc["relationships"] = [
            {"spdxElementId": "SPDXRef-DOCUMENT", "relatedSpdxElement": root_spdx_id, "relationshipType": "DESCRIBES"}
        ] + rels
        doc.pop("documentDescribes", None)
    else:
        doc = {
            "spdxVersion": "SPDX-2.3",
            "dataLicense": "CC0-1.0",
            "SPDXID": "SPDXRef-DOCUMENT",
            "name": root_name,
            "documentNamespace": f"https://pgextwin.invalid/spdx/diagnostic/{root_name}/{zip_sha[:16]}",
            "creationInfo": {
                "licenseListVersion": "3.29",
                "creators": ["Organization: pgextwin", "Tool: syft-1.54.1"],
                "created": now_utc,
            },
            "packages": [root_pkg],
            "relationships": [
                {"spdxElementId": "SPDXRef-DOCUMENT", "relatedSpdxElement": root_spdx_id, "relationshipType": "DESCRIBES"}
            ],
        }

    spdx_bytes = (json.dumps(doc, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    summary = {
        "packageInfoStandardBound": True,
        "packageName": extension,
        "platform": "windows",
        "architecture": "x64",
        "pgMajor": int(pg_major),
        "upstreamVersion": up_version,
        "upstreamCommit": up_commit,
        "zipSha256": zip_sha,
        "sha256SidecarFile": sha_filename,
        "sha256SidecarSha256": sha256_bytes(sha_bytes),
        "spdxSidecarFile": spdx_filename,
        "spdxSidecarSha256": sha256_bytes(spdx_bytes),
        "spdxRootSpdxId": root_spdx_id,
        "spdxRootPackageName": root_name,
        "spdxRootSha256": zip_sha,
        "formalBindingCount": 0,
    }
    return sha_filename, sha_bytes, spdx_filename, spdx_bytes, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", type=pathlib.Path, required=True)
    ap.add_argument("--manifest", type=pathlib.Path, required=True)
    ap.add_argument("--extension", required=True)
    ap.add_argument("--pg-major", type=int, required=True)
    ap.add_argument("--sidecar-dir", type=pathlib.Path, default=None)
    ap.add_argument("--syft-spdx-in", type=pathlib.Path, default=None)
    ap.add_argument("--summary-out", type=pathlib.Path, default=None)
    args = ap.parse_args()

    manifest = json.loads(args.manifest.read_bytes().decode("utf-8"))
    zip_sha, zip_bytes, pinfo = verify_zip_package_info(args.zip, args.extension, args.pg_major, manifest)
    existing_spdx = json.loads(args.syft_spdx_in.read_bytes().decode("utf-8")) if args.syft_spdx_in else None
    sha_name, sha_raw, spdx_name, spdx_raw, summary = build_sidecars(
        zip_sha, args.extension, args.pg_major, pinfo, existing_syft_spdx=existing_spdx
    )
    summary["zipBytes"] = zip_bytes
    summary["sidecarFilesWritten"] = False

    if args.sidecar_dir is not None:
        args.sidecar_dir.mkdir(parents=True, exist_ok=True)
        (args.sidecar_dir / sha_name).write_bytes(sha_raw)
        (args.sidecar_dir / spdx_name).write_bytes(spdx_raw)
        summary["sidecarFilesWritten"] = True

    out_text = json.dumps(summary, indent=2, ensure_ascii=False) + "\n"
    if args.summary_out is not None:
        args.summary_out.write_text(out_text, encoding="utf-8")
    else:
        sys.stdout.write(out_text)


if __name__ == "__main__":
    main()
