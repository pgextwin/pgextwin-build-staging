#!/usr/bin/env python3
"""Extension-batched NOTICE-83 sidecar generator, validator, and local producer proof.

Covers all 83 NOTICE-priority slots (17 extensions: 22 existing private-pair
slots + 61 incoming slots), batched by extension across all PostgreSQL major
versions (PG 15-19).

Design invariants:
- Never weakens or modifies unchanged #664 (verify-notice-final-closure.py) or
  validate-sbom.py.
- Never mutates input ZIPs in `generate` or `validate`.
- `simulate-producer` writes ONLY to a separate scratch output directory, labels
  every output LOCAL_PRODUCER_WIRE_PROOF_ONLY, and keeps formalBindingCount=0.
- No network access, no workflow dispatch, no formal binding/signing/release.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import importlib.util
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
DEFAULT_MANIFEST = HERE / "notice-83-standard-package-info-inputs.json"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_json_bytes(raw: bytes) -> Any:
    return json.loads(raw.decode("utf-8-sig"))


def load_manifest(path: Path = DEFAULT_MANIFEST) -> dict[str, Any]:
    obj = load_json_bytes(path.read_bytes())
    if obj.get("schema") != "pgextwin.notice-83-standard-package-info-and-sidecar-inputs/v1":
        raise ValueError(f"Unexpected manifest schema in {path}")
    if len(obj.get("slots", [])) != 83 or len(obj.get("extensions", {})) != 17:
        raise ValueError(f"Expected 83 slots across 17 extensions in {path}")
    if obj.get("formalBindingCount") != 0:
        raise ValueError("Manifest formalBindingCount must be 0")
    return obj


def select_slots(
    manifest: dict[str, Any],
    *,
    cohort: str = "all-83",
    extensions: list[str] | None = None,
    wave_tier: str | None = None,
) -> list[dict[str, Any]]:
    slots = manifest["slots"]
    if cohort == "existing-22":
        slots = [s for s in slots if s["cohort"] == "existing-22"]
    elif cohort == "incoming-61":
        slots = [s for s in slots if s["cohort"] == "incoming-61"]
    elif cohort != "all-83":
        raise ValueError(f"Unsupported cohort: {cohort}")
    if wave_tier:
        slots = [s for s in slots if s["waveTier"] == wave_tier]
    if extensions:
        wanted = set(extensions)
        unknown = wanted - set(manifest["extensions"])
        if unknown:
            raise ValueError(f"Unknown NOTICE extension(s): {sorted(unknown)}")
        slots = [s for s in slots if s["extension"] in wanted]
    return slots


def group_by_extension(slots: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in slots:
        grouped[s["extension"]].append(s)
    return {ext: sorted(items, key=lambda x: x["pgMajor"]) for ext, items in sorted(grouped.items())}


def build_standard_diagnostic_package_info(
    slot_entry: dict[str, Any],
    *,
    existing_info: dict[str, Any] | None = None,
    candidate_head: str | None = None,
    sdk_archive_sha256: str | None = None,
) -> dict[str, Any]:
    """Build the exact PACKAGE-INFO.json object emitted by patched invoke-final-private-diagnostic.ps1."""
    std = slot_entry["standardPackageInfo"]
    existing = existing_info or {}
    pg_old = existing.get("postgresql", {}) if isinstance(existing.get("postgresql"), dict) else {}
    head = existing.get("candidateHead") or candidate_head
    sdk_sha = pg_old.get("archiveSha256") or sdk_archive_sha256
    if not isinstance(head, str) or len(head) != 40:
        raise ValueError(f"{slot_entry['slot']}: missing 40-char candidateHead")
    if not isinstance(sdk_sha, str) or len(sdk_sha) != 64:
        raise ValueError(f"{slot_entry['slot']}: missing 64-char sdkArchiveSha256")

    return {
        "schema": "pgextwin.unsigned-diagnostic-package/v1",
        "extension": slot_entry["extension"],
        "upstreamCommit": std["upstream"]["commit"],
        "package": {
            "name": std["package"]["name"],
            "platform": "windows",
            "architecture": "x64",
        },
        "upstream": {
            "repository": std["upstream"]["repository"],
            "ref": std["upstream"]["ref"],
            "version": str(std["upstream"]["version"]),
            "commit": std["upstream"]["commit"],
        },
        "postgresql": {
            "major": slot_entry["pgMajor"],
            "version": pg_old.get("version") or slot_entry["pgVersion"],
            "distribution": "EDB binaries",
            "archiveSha256": sdk_sha,
        },
        "candidateHead": head,
        "formalBindingCount": 0,
        "runtimeExecuted": False,
    }


def extract_private_artifacts(
    artifact_dir: Path,
    slots: list[dict[str, Any]],
    out_zip_dir: Path,
) -> dict[str, dict[str, Any]]:
    """Extract verified {readback.json, unsigned-inner.zip} pairs from Actions artifact ZIPs."""
    slot_index = {s["slot"]: s for s in slots}
    found: dict[str, dict[str, Any]] = {}
    out_zip_dir.mkdir(parents=True, exist_ok=True)
    for art_path in sorted(artifact_dir.glob("*.zip")):
        raw_art = art_path.read_bytes()
        with zipfile.ZipFile(io.BytesIO(raw_art), "r") as zf:
            names = set(zf.namelist())
            if names != {"readback.json", "unsigned-inner.zip"}:
                continue
            rb_raw = zf.read("readback.json")
            rb = load_json_bytes(rb_raw)
            slot = rb.get("slot")
            if slot not in slot_index:
                continue
            if rb.get("mode") != "BUILD_COMPARE" or rb.get("formalBindingCount") != 0:
                raise ValueError(f"{art_path.name}: unexpected mode/formalBindingCount for {slot}")
            inner_raw = zf.read("unsigned-inner.zip")
            inner_sha = sha256_bytes(inner_raw)
            stage = rb.get("stage", {})
            if stage.get("packageSha256") != inner_sha or stage.get("packageBytes") != len(inner_raw):
                raise ValueError(f"{art_path.name}: unsigned-inner.zip digest/size disagrees with readback.json")
            if slot in found:
                raise ValueError(f"Duplicate artifact for slot {slot}: {art_path.name}")
            entry = slot_index[slot]
            dest = out_zip_dir / entry["localZipName"]
            dest.write_bytes(inner_raw)
            found[slot] = {
                "artifactFile": art_path.name,
                "artifactSha256": sha256_bytes(raw_art),
                "runId": int(rb["run"]) if str(rb.get("run", "")).isdigit() else rb.get("run"),
                "candidateHead": rb.get("commit"),
                "readbackSha256": sha256_bytes(rb_raw),
                "packageSha256": inner_sha,
                "packageBytes": len(inner_raw),
            }
    return found


def run_syft_spdx(
    syft_bin: Path,
    zip_path: Path,
    spdx_out: Path,
    slot_entry: dict[str, Any],
) -> None:
    syft_cfg = slot_entry["syft"]
    if spdx_out.exists():
        spdx_out.unlink()
    env = {**os.environ, "SYFT_CHECK_FOR_APP_UPDATE": "false"}
    cmd = [
        str(syft_bin),
        "scan",
        f"file:{zip_path.resolve()}",
        "--output",
        f"{syft_cfg['outputFormat']}={spdx_out.resolve()}",
        "--source-name",
        syft_cfg["sourceName"],
        "--source-version",
        str(syft_cfg["sourceVersion"]),
        "--source-supplier",
        syft_cfg["sourceSupplier"],
    ]
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if proc.returncode != 0 or not spdx_out.is_file() or spdx_out.stat().st_size == 0:
        raise RuntimeError(
            f"Syft failed for {slot_entry['slot']} (rc={proc.returncode}): {proc.stderr.strip()}"
        )


def spdx_root_matches(doc: dict[str, Any], ext: str, pg: int) -> list[dict[str, Any]]:
    pat = re.compile(r"(?:^|-)pg" + str(pg) + r"(?:[.-]|$)")
    roots = []
    for p in doc.get("packages", []):
        if not isinstance(p, dict):
            continue
        name = p.get("name")
        if isinstance(name, str) and name.startswith(ext + "-") and pat.search(name):
            roots.append(p)
    return roots


def check_spdx_root_sha(spdx_raw: bytes, expected_zip_sha: str, slot_entry: dict[str, Any]) -> bool:
    doc = load_json_bytes(spdx_raw)
    ext = slot_entry["extension"]
    pg = slot_entry["pgMajor"]
    ver = str(slot_entry["syft"]["sourceVersion"])
    creators = doc.get("creationInfo", {}).get("creators", [])
    if "Tool: syft-1.54.1" not in creators:
        return False
    roots = spdx_root_matches(doc, ext, pg)
    if len(roots) != 1:
        return False
    p = roots[0]
    checks = [
        c.get("checksumValue", "").lower()
        for c in p.get("checksums", [])
        if isinstance(c, dict) and c.get("algorithm") == "SHA256"
    ]
    return (
        str(p.get("versionInfo")) == ver
        and p.get("supplier") == "Organization: pgextwin"
        and checks == [expected_zip_sha]
    )


def generate_one_sidecar(
    slot_entry: dict[str, Any],
    zip_dir: Path,
    out_dir: Path,
    syft_bin: Path,
) -> dict[str, Any]:
    zip_path = zip_dir / slot_entry["localZipName"]
    if not zip_path.is_file():
        return {"slot": slot_entry["slot"], "extension": slot_entry["extension"], "pgMajor": slot_entry["pgMajor"], "present": False}
    raw = zip_path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zf:
        if zf.testzip() is not None:
            raise ValueError(f"Corrupt ZIP CRC: {zip_path}")
        has_pkginfo = "PACKAGE-INFO.json" in zf.namelist()
        pkg_info = load_json_bytes(zf.read("PACKAGE-INFO.json")) if has_pkginfo else {}
    zip_sha = sha256_bytes(raw)
    out_dir.mkdir(parents=True, exist_ok=True)
    sha_path = out_dir / slot_entry["sha256SidecarName"]
    spdx_path = out_dir / slot_entry["spdxSidecarName"]
    sha_text = f"{zip_sha}  {slot_entry['localZipName']}\n"
    sha_path.write_text(sha_text, encoding="utf-8")
    run_syft_spdx(syft_bin, zip_path, spdx_path, slot_entry)
    spdx_raw = spdx_path.read_bytes()
    has_std = (
        isinstance(pkg_info.get("package"), dict)
        and isinstance(pkg_info.get("upstream"), dict)
        and pkg_info["package"].get("name") == slot_entry["extension"]
        and pkg_info["package"].get("platform") == "windows"
        and pkg_info["package"].get("architecture") == "x64"
        and type(pkg_info["upstream"].get("version")) is str
        and pkg_info["upstream"].get("version") == slot_entry["standardPackageInfo"]["upstream"]["version"]
        and pkg_info["upstream"].get("commit") == slot_entry["standardPackageInfo"]["upstream"]["commit"]
    )
    return {
        "slot": slot_entry["slot"],
        "extension": slot_entry["extension"],
        "pgMajor": slot_entry["pgMajor"],
        "cohort": slot_entry["cohort"],
        "present": True,
        "zipBytes": len(raw),
        "zipSha256": zip_sha,
        "sha256SidecarFile": sha_path.name,
        "sha256SidecarSha256": sha256_bytes(sha_path.read_bytes()),
        "spdxSidecarFile": spdx_path.name,
        "spdxSidecarSha256": sha256_bytes(spdx_raw),
        "spdxRootShaMatchesZip": check_spdx_root_sha(spdx_raw, zip_sha, slot_entry),
        "embeddedPackageInfoStandard": has_std,
    }


def repack_with_standard_package_info(
    src_zip: Path,
    dst_zip: Path,
    slot_entry: dict[str, Any],
) -> dict[str, Any]:
    """LOCAL_PRODUCER_WIRE_PROOF_ONLY: copy all ZIP members verbatim except PACKAGE-INFO.json."""
    if src_zip.resolve() == dst_zip.resolve():
        raise ValueError("simulate-producer must never overwrite original ZIP")
    raw = src_zip.read_bytes()
    with zipfile.ZipFile(io.BytesIO(raw), "r") as zin:
        if zin.testzip() is not None:
            raise ValueError(f"Corrupt input ZIP: {src_zip}")
        old_info = load_json_bytes(zin.read("PACKAGE-INFO.json"))
        new_info = build_standard_diagnostic_package_info(slot_entry, existing_info=old_info)
        new_info_bytes = (json.dumps(new_info, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        dst_zip.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                if item.filename == "PACKAGE-INFO.json":
                    zi = zipfile.ZipInfo("PACKAGE-INFO.json", date_time=(1980, 1, 1, 0, 0, 0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zi.external_attr = 0o644 << 16
                    zout.writestr(zi, new_info_bytes)
                else:
                    # Preserve exact original member bytes verbatim
                    data = zin.read(item.filename)
                    zi = zipfile.ZipInfo(item.filename, date_time=item.date_time)
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zi.external_attr = item.external_attr
                    zout.writestr(zi, data)
    new_raw = dst_zip.read_bytes()
    with zipfile.ZipFile(io.BytesIO(new_raw), "r") as zchk:
        if zchk.testzip() is not None:
            raise ValueError(f"Repacked ZIP failed CRC: {dst_zip}")
    return {
        "slot": slot_entry["slot"],
        "mode": "LOCAL_PRODUCER_WIRE_PROOF_ONLY",
        "formalBindingCount": 0,
        "originalZipSha256": sha256_bytes(raw),
        "originalZipBytes": len(raw),
        "simulatedZipSha256": sha256_bytes(new_raw),
        "simulatedZipBytes": len(new_raw),
        "newPackageInfoSha256": sha256_bytes(new_info_bytes),
    }


def load_python_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def validate_slots(
    manifest: dict[str, Any],
    slots: list[dict[str, Any]],
    *,
    zip_dir: Path,
    sidecar_dir: Path,
    selected_dir: Path,
    verifier_path: Path,
    validate_sbom_path: Path,
    spec_path: Path | None = None,
    baseline_dir: Path | None = None,
    source_dir: Path | None = None,
    retained_ref_path: Path | None = None,
    retained_zip_dir: Path | None = None,
) -> dict[str, Any]:
    vmod = load_python_module("notice_664_verifier", verifier_path)
    per_slot: list[dict[str, Any]] = []
    per_ext_counts: dict[str, dict[str, int]] = {}

    for s in slots:
        ext = s["extension"]
        pg = s["pgMajor"]
        zip_path = zip_dir / s["localZipName"]
        sha_path = sidecar_dir / s["sha256SidecarName"]
        spdx_path = sidecar_dir / s["spdxSidecarName"]
        sel_man = load_json_bytes((selected_dir / f"{ext}.json").read_bytes())

        ext_agg = per_ext_counts.setdefault(
            ext,
            {
                "slots": 0,
                "present": 0,
                "sha256SidecarOk": 0,
                "spdxRootShaMatchesZip": 0,
                "validateSbomPass": 0,
                "sidecar664Accepted": 0,
            },
        )
        ext_agg["slots"] += 1

        if not (zip_path.is_file() and sha_path.is_file() and spdx_path.is_file()):
            per_slot.append(
                {
                    "slot": s["slot"],
                    "extension": ext,
                    "pgMajor": pg,
                    "cohort": s["cohort"],
                    "present": False,
                    "sha256SidecarOk": False,
                    "spdxRootShaMatchesZip": False,
                    "validateSbomPass": False,
                    "sidecar664Accepted": False,
                }
            )
            continue

        ext_agg["present"] += 1
        zip_raw = zip_path.read_bytes()
        zip_sha = sha256_bytes(zip_raw)
        sha_raw = sha_path.read_bytes()
        spdx_raw = spdx_path.read_bytes()
        members = vmod.read_zip_entries(zip_raw)

        sidecar_664 = vmod.verify_checksum_and_spdx(
            sha_raw, spdx_raw, zip_sha, zip_path.name, ext, pg, sel_man, members
        )
        root_sha_ok = check_spdx_root_sha(spdx_raw, zip_sha, s)

        # Run unchanged validate-sbom.py subprocess (using transport alias stem when
        # SPDX root names a full staging asset basename such as <ext>-<ref>-pg<pg>-windows-x64).
        doc = load_json_bytes(spdx_raw)
        roots = spdx_root_matches(doc, ext, pg)
        root_name = roots[0]["name"] if len(roots) == 1 else zip_path.stem
        if root_name == zip_path.stem:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(validate_sbom_path),
                    "--sbom",
                    str(spdx_path),
                    "--zip",
                    str(zip_path),
                    "--expected-extension",
                    ext,
                    "--expected-version",
                    str(s["standardPackageInfo"]["upstream"]["version"]),
                ],
                capture_output=True,
                text=True,
            )
        else:
            with tempfile.TemporaryDirectory() as td:
                tdir = Path(td)
                alias_zip = tdir / f"{root_name}.zip"
                alias_spdx = tdir / f"{root_name}.spdx.json"
                alias_zip.write_bytes(zip_raw)
                alias_spdx.write_bytes(spdx_raw)
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(validate_sbom_path),
                        "--sbom",
                        str(alias_spdx),
                        "--zip",
                        str(alias_zip),
                        "--expected-extension",
                        ext,
                        "--expected-version",
                        str(s["standardPackageInfo"]["upstream"]["version"]),
                    ],
                    capture_output=True,
                    text=True,
                )
        sbom_ok = proc.returncode == 0
        accepted_664 = bool(sidecar_664["sha256SidecarOk"] and sidecar_664["sbomSidecarLinked"])

        if sidecar_664["sha256SidecarOk"]:
            ext_agg["sha256SidecarOk"] += 1
        if root_sha_ok:
            ext_agg["spdxRootShaMatchesZip"] += 1
        if sbom_ok:
            ext_agg["validateSbomPass"] += 1
        if accepted_664:
            ext_agg["sidecar664Accepted"] += 1

        per_slot.append(
            {
                "slot": s["slot"],
                "extension": ext,
                "pgMajor": pg,
                "cohort": s["cohort"],
                "present": True,
                "zipSha256": zip_sha,
                "zipBytes": len(zip_raw),
                "sha256SidecarOk": bool(sidecar_664["sha256SidecarOk"]),
                "sbomSidecarLinked": bool(sidecar_664["sbomSidecarLinked"]),
                "spdxRootShaMatchesZip": root_sha_ok,
                "validateSbomPass": sbom_ok,
                "validateSbomError": None if sbom_ok else proc.stderr.strip(),
                "sidecar664Accepted": accepted_664,
            }
        )

    # Optional full unchanged #664 verify_all_slots run when all 83 inputs are provided
    full_664 = None
    if spec_path and baseline_dir and source_dir and retained_ref_path:
        # Ensure zip_dir has the sidecars if sidecar_dir == zip_dir
        spec_raw = spec_path.read_bytes()
        spec_obj = vmod.parse_json_bytes(spec_raw)
        ref_raw = retained_ref_path.read_bytes()
        summary_664, slot_rows_664 = vmod.verify_all_slots(
            spec_obj,
            baseline_dir,
            selected_dir,
            source_dir,
            zip_dir,
            mode="final-closure",
            spec_raw=spec_raw,
            reference_raw=ref_raw,
            retained_zip_dir=retained_zip_dir,
        )
        selected_keys = {s["slot"] for s in slots}
        selected_rows = [r for r in slot_rows_664 if r["slot"] in selected_keys]
        full_664 = {
            "status": summary_664["governance"]["status"],
            "formalBindingSlots": summary_664["governance"]["formalBindingSlots"],
            "finalProductionNoticeClosure": summary_664["governance"]["finalProductionNoticeClosure"],
            "counts83": summary_664["counts"],
            "selectedScopeCounts": {
                "slots": len(selected_rows),
                "deltaAllMatchedSlots": sum(
                    1
                    for r in selected_rows
                    if r["actualZipAudit"]["deltaAbsentCount"] == 0
                    and r["actualZipAudit"]["deltaDifferentCount"] == 0
                    and r["actualZipAudit"]["deltaMatchCount"] == r["declarations"]["deltaCount"]
                ),
                "sidecar664AcceptedSlots": sum(
                    1
                    for r in selected_rows
                    if r["closureProof"]["sidecarStatus"]
                    and r["closureProof"]["sidecarStatus"]["sha256SidecarOk"]
                    and r["closureProof"]["sidecarStatus"]["sbomSidecarLinked"]
                ),
                "unchangedByteMatchedSlots": sum(
                    1
                    for r in selected_rows
                    if r["closureProof"]["unchangedByteProof"]
                    and r["closureProof"]["unchangedByteProof"]["state"].startswith("MATCH_")
                ),
                "finalNoticeComponentMatchedSlots": sum(
                    1 for r in selected_rows if r["closureProof"]["finalNoticeComponentMatched"]
                ),
                "unchangedMismatchBreakdown": {
                    r["slot"]: r["closureProof"]["unchangedByteProof"]["mismatches"]
                    for r in selected_rows
                    if r["closureProof"]["unchangedByteProof"]
                    and r["closureProof"]["unchangedByteProof"].get("mismatches")
                },
            },
        }

    return {
        "schema": "pgextwin.notice-83-sidecar-validation-result/v1",
        "formalBindingCount": 0,
        "counts": {
            "slotsSelected": len(slots),
            "slotsPresent": sum(1 for r in per_slot if r["present"]),
            "sha256SidecarOk": sum(1 for r in per_slot if r["sha256SidecarOk"]),
            "spdxRootShaMatchesZip": sum(1 for r in per_slot if r["spdxRootShaMatchesZip"]),
            "validateSbomPass": sum(1 for r in per_slot if r["validateSbomPass"]),
            "sidecar664Accepted": sum(1 for r in per_slot if r["sidecar664Accepted"]),
        },
        "perExtension": per_ext_counts,
        "full664FinalClosure": full_664,
        "slots": per_slot,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add_scope_args(p: argparse.ArgumentParser) -> None:
        p.add_argument("--cohort", choices=("all-83", "existing-22", "incoming-61"), default="all-83")
        p.add_argument("--extension", action="append", help="Filter to one or more extensions (all PG versions batched)")
        p.add_argument("--wave-tier", choices=("existing-22", "wave1-clean-46", "wave2-meson-ninja-10", "wave3-h3-fetchcontent-5"))

    p_plan = sub.add_parser("plan", help="Show extension-batched slot plan and standard PACKAGE-INFO inputs")
    add_scope_args(p_plan)

    p_gen = sub.add_parser("generate", help="Generate .zip.sha256 and Syft 1.54.1 .spdx.json sidecars (batched by extension)")
    add_scope_args(p_gen)
    p_gen.add_argument("--zip-dir", type=Path, required=True, help="Directory with <ext>-pg<pg>.zip (or target for --artifact-dir extraction)")
    p_gen.add_argument("--artifact-dir", type=Path, help="Optional directory of private Actions artifact ZIPs ({readback.json, unsigned-inner.zip})")
    p_gen.add_argument("--out-dir", type=Path, help="Output directory for sidecars (defaults to --zip-dir)")
    p_gen.add_argument("--syft", type=Path, required=True, help="Path to pinned Syft 1.54.1 binary")
    p_gen.add_argument("--workers", type=int, default=4)
    p_gen.add_argument("--out-json", type=Path)

    p_sim = sub.add_parser("simulate-producer", help="LOCAL_PRODUCER_WIRE_PROOF_ONLY: repack ZIPs with patched PACKAGE-INFO.json + fresh sidecars in scratch dir")
    add_scope_args(p_sim)
    p_sim.add_argument("--src-zip-dir", type=Path, required=True, help="Read-only source directory containing original <ext>-pg<pg>.zip files")
    p_sim.add_argument("--out-dir", type=Path, required=True, help="Separate scratch output directory for simulated ZIPs + sidecars")
    p_sim.add_argument("--syft", type=Path, required=True, help="Path to pinned Syft 1.54.1 binary")
    p_sim.add_argument("--workers", type=int, default=4)
    p_sim.add_argument("--out-json", type=Path)

    p_val = sub.add_parser("validate", help="Validate sidecars against unchanged #664 and validate-sbom.py")
    add_scope_args(p_val)
    p_val.add_argument("--zip-dir", type=Path, required=True)
    p_val.add_argument("--sidecar-dir", type=Path, help="Defaults to --zip-dir")
    p_val.add_argument("--selected-dir", type=Path, required=True)
    p_val.add_argument("--verifier", type=Path, required=True, help="Path to unchanged #664 verify-notice-final-closure.py")
    p_val.add_argument("--validate-sbom", type=Path, required=True, help="Path to unchanged validate-sbom.py")
    p_val.add_argument("--spec", type=Path)
    p_val.add_argument("--baseline-dir", type=Path)
    p_val.add_argument("--source-dir", type=Path)
    p_val.add_argument("--retained-ref", type=Path)
    p_val.add_argument("--retained-zip-dir", type=Path)
    p_val.add_argument("--out-json", type=Path)

    args = ap.parse_args(argv)
    manifest = load_manifest(args.manifest)
    slots = select_slots(
        manifest,
        cohort=args.cohort,
        extensions=args.extension,
        wave_tier=args.wave_tier,
    )

    if args.cmd == "plan":
        grouped = group_by_extension(slots)
        out = {
            "schema": "pgextwin.notice-83-sidecar-batch-plan/v1",
            "formalBindingCount": 0,
            "extensions": len(grouped),
            "slots": len(slots),
            "batches": [
                {
                    "extension": ext,
                    "majors": [x["pgMajor"] for x in items],
                    "slots": [x["slot"] for x in items],
                    "cohorts": sorted({x["cohort"] for x in items}),
                    "waveTiers": sorted({x["waveTier"] for x in items}),
                    "versions": sorted({x["standardPackageInfo"]["upstream"]["version"] for x in items}),
                }
                for ext, items in grouped.items()
            ],
        }
        print(json.dumps(out, indent=2))
        return 0

    if args.cmd == "generate":
        extracted = {}
        if args.artifact_dir:
            extracted = extract_private_artifacts(args.artifact_dir, slots, args.zip_dir)
        out_dir = args.out_dir or args.zip_dir
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            rows = list(pool.map(lambda s: generate_one_sidecar(s, args.zip_dir, out_dir, args.syft), slots))
        res = {
            "schema": "pgextwin.notice-83-sidecar-generate-result/v1",
            "formalBindingCount": 0,
            "extractedPrivateArtifacts": len(extracted),
            "counts": {
                "slotsSelected": len(slots),
                "generated": sum(1 for r in rows if r["present"]),
                "spdxRootShaMatchesZip": sum(1 for r in rows if r.get("spdxRootShaMatchesZip")),
                "embeddedPackageInfoStandard": sum(1 for r in rows if r.get("embeddedPackageInfoStandard")),
            },
            "slots": rows,
        }
        text = json.dumps(res, indent=2) + "\n"
        if args.out_json:
            args.out_json.write_text(text, encoding="utf-8")
        print(text)
        return 0

    if args.cmd == "simulate-producer":
        if args.src_zip_dir.resolve() == args.out_dir.resolve():
            raise SystemExit("simulate-producer requires --out-dir distinct from --src-zip-dir")
        args.out_dir.mkdir(parents=True, exist_ok=True)
        repacked = []
        for s in slots:
            src = args.src_zip_dir / s["localZipName"]
            if not src.is_file():
                continue
            dst = args.out_dir / s["localZipName"]
            repacked.append(repack_with_standard_package_info(src, dst, s))
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
            gen_rows = list(pool.map(lambda s: generate_one_sidecar(s, args.out_dir, args.out_dir, args.syft), slots))
        res = {
            "schema": "pgextwin.notice-83-producer-simulation-result/v1",
            "mode": "LOCAL_PRODUCER_WIRE_PROOF_ONLY",
            "formalBindingCount": 0,
            "counts": {
                "slotsSelected": len(slots),
                "repacked": len(repacked),
                "generated": sum(1 for r in gen_rows if r["present"]),
                "spdxRootShaMatchesZip": sum(1 for r in gen_rows if r.get("spdxRootShaMatchesZip")),
                "embeddedPackageInfoStandard": sum(1 for r in gen_rows if r.get("embeddedPackageInfoStandard")),
            },
            "repacked": repacked,
            "sidecars": gen_rows,
        }
        text = json.dumps(res, indent=2) + "\n"
        if args.out_json:
            args.out_json.write_text(text, encoding="utf-8")
        print(text)
        return 0

    if args.cmd == "validate":
        res = validate_slots(
            manifest,
            slots,
            zip_dir=args.zip_dir,
            sidecar_dir=args.sidecar_dir or args.zip_dir,
            selected_dir=args.selected_dir,
            verifier_path=args.verifier,
            validate_sbom_path=args.validate_sbom,
            spec_path=args.spec,
            baseline_dir=args.baseline_dir,
            source_dir=args.source_dir,
            retained_ref_path=args.retained_ref,
            retained_zip_dir=args.retained_zip_dir,
        )
        text = json.dumps(res, indent=2) + "\n"
        if args.out_json:
            args.out_json.write_text(text, encoding="utf-8")
        print(text)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
