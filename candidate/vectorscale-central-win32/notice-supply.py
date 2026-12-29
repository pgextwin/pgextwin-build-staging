#!/usr/bin/env python3
"""Bind existing generated vectorscale NOTICE bytes; no publication or signing."""
import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BODY = "THIRD_PARTY_NOTICES.txt"
BINDING = "notice-binding.json"
PERSISTENT = "notice-supply-evidence.json"
RECEIPT = "candidate-probe-receipt.json"
PIN = {
    "sourceCommit": "9d9851ce9966f01cdbbdc80e510d4938e3cd26bf",
    "pgMajor": 18,
    "lockSha256": "d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e",
    "lockBytes": 72935,
    "lockPackages": 306,
    "licenseTexts": 110,
    "noticeSha256": "ff93875812b81f02b69424c604508cff1fa88e2e39a9aaf65d51873c04c08b63",
    "historicalNoticeSha256": "25755fd24b1004795636a884464f916b68d4e27e153c0743735efb19977ea6de",
    "previousRunId": 52445004534,
    "previousHead": "a5f9ea95a30754f72501476599060977ca651368",
    "cargoAbout": "0.9.3",
    "cargoDeny": "0.22.3",
    "rust": "1.96.0",
    "target": "x86_64-pc-windows-msvc",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(obj):
    return (json.dumps(obj, indent=2, sort_keys=True) + "\n").encode("utf-8")


def binding(receipt, body, head, run_id, pin=PIN):
    need(re.fullmatch("[a-f0-9]{40}", head) and int(run_id) > 0, "missing dispatch identity")
    need(receipt["candidateCommit"] == head and receipt["sourceCommit"] == pin["sourceCommit"] and
         receipt["extension"] == "vectorscale" and receipt["pgMajor"] == pin["pgMajor"] and
         receipt["stage"] == "complete" and receipt["success"] is True and receipt["candidateOnly"] is True and
         receipt["formalInclusion"] is False and receipt["signature"] is False, "result identity mismatch")
    lock, n, c = receipt["lock"], receipt["notices"], receipt["centralContract"]
    need(lock["sha256"] == pin["lockSha256"] and lock["bytes"] == pin["lockBytes"] and
         lock["packages"] == pin["lockPackages"] and lock["historicalMatch"] is True,
         "fixed generated lock mismatch")
    need(n["licenseTexts"] == pin["licenseTexts"] and n["noticeSha256"] ==
         c["aggregateSameRunnerSha256"] == sha(body) == pin["noticeSha256"] and bool(body) and
         sha(body) != pin["historicalNoticeSha256"] and c["historicalAggregateNoticeMatch"] is False,
         "generated aggregate differs from measured current bytes")
    need(c["existingK4"] and c["centralResolverUsed"] and c["zipCrcPassed"] and
         c["formalPackageReady"] is False and c["formalRedistribution"] is False and
         c["productionApplied"] is False and c["persistentAggregateSupplied"] is False and
         c["sourceTextExported"] is False and c["zipUploaded"] is False and receipt["zip"]["uploaded"] is False,
         "candidate scope or verified license stage mismatch")
    need(receipt["isolatedCentralAdapter"] and receipt["isolatedCentralSmoke"] and
         receipt["functional"]["serverStopped"] and receipt["functional"]["txRolledBack"],
         "existing successful candidate execution incomplete")
    return {
        "schemaVersion": 1, "candidateOnly": True, "formalRedistribution": False,
        "persistentAggregateSupplied": False, "kind": "generated-license-text-only",
        "head": head, "runId": int(run_id), "sourceCommit": pin["sourceCommit"],
        "pgMajor": pin["pgMajor"], "lockSha256": lock["sha256"], "lockBytes": lock["bytes"],
        "lockPackages": lock["packages"], "licenseTexts": n["licenseTexts"],
        "licenseJsonSha256": n["licenseJsonSha256"], "noticeSha256": sha(body), "noticeBytes": len(body),
        "historicalNoticeSha256": pin["historicalNoticeSha256"],
        "historicalNoticeMatches": False, "previousRunId": pin["previousRunId"],
        "previousHead": pin["previousHead"], "previousMeasuredNoticeSha256": pin["noticeSha256"],
        "sameRunVerifiedLicenseRefs": c["sameRunnerVerifiedLicenseReferences"],
        "sourcePath": "Release/licenses/" + BODY,
        "stagePath": "central-package-stage/licenses/" + BODY,
        "licenseReference": {"origin": "build", "repositoryPath": "licenses/" + BODY,
                             "generatedSource": "buildOutput", "generatedPath": "Release/licenses/" + BODY,
                             "sha256": sha(body)},
        "packagePlacement": {"source": "license", "path": "licenses/" + BODY,
                             "destination": "licenses/" + BODY, "targets": ["zip"]},
    }


def export(owned, out, receipt, head, run_id, pin=PIN):
    owned = owned.resolve()
    need(owned.name == "bounded-probe-vectorscale" and out.parent.resolve() == owned.parent and
         out.name == "vectorscale-notice-supply" and not out.exists(), "wrong or occupied export scope")
    a = owned / "central-build/Release/licenses" / BODY
    b = owned / "central-package-stage/licenses" / BODY
    need(a.is_file() and b.is_file() and not a.is_symlink() and not b.is_symlink(), "aggregate input missing")
    body = a.read_bytes()
    need(body == b.read_bytes(), "actual verified package NOTICE differs from adapter")
    meta = binding(receipt, body, head, run_id, pin)
    out.mkdir()
    (out / BODY).write_bytes(body)
    (out / BINDING).write_bytes(json_bytes(meta))
    return meta


def archive_members(raw, names, expected_sha):
    need(sha(raw) == expected_sha, "artifact digest mismatch")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        need(z.testzip() is None and sorted(z.namelist()) == sorted(names), "wrong artifact members or CRC")
        return {name: z.read(name) for name in names}


def materialize(artifact, receipt_archive, head, run_id, archive_sha, receipt_sha,
                candidate_dir, pin=PIN):
    parts = archive_members(artifact, [BODY, BINDING], archive_sha)
    received = json.loads(archive_members(receipt_archive, [RECEIPT], receipt_sha)[RECEIPT])
    need(received["cleanup"] is True and received["noticeSupply"]["generatedBodyExported"] is True,
         "completed cleanup and explicit NOTICE supply receipt required")
    # Export has already been recorded in the outer receipt. The original central
    # stage remains a scratch-only result; verify its exact pre-export evidence.
    observed = received["noticeSupply"]["binding"]
    meta = binding(received, parts[BODY], head, run_id, pin)
    need(json.loads(parts[BINDING]) == meta == observed, "binding/receipt mismatch")
    out = candidate_dir / "licenses" / BODY
    record = candidate_dir / PERSISTENT
    evidence = dict(meta, persistentAggregateSupplied=True, artifactSha256=archive_sha,
                    receiptArtifactSha256=receipt_sha, formalRedistribution=False)
    values = ((out, parts[BODY]), (record, json_bytes(evidence)))
    for path, payload in values:
        if path.exists():
            need(path.is_file() and not path.is_symlink() and path.read_bytes() == payload,
                 "refusing replacement of different existing candidate input")
    need(out.parent.is_dir() and candidate_dir.is_dir(), "candidate checkout path missing")
    for path, payload in values:
        if not path.exists():
            with path.open("xb") as f:
                f.write(payload)
    return evidence


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="command", required=True)
    e = sub.add_parser("export")
    e.add_argument("--owned-root", type=Path, required=True)
    e.add_argument("--export-dir", type=Path, required=True)
    e.add_argument("--result-json", type=Path, required=True)
    for parser in (e,):
        parser.add_argument("--head", required=True)
        parser.add_argument("--run-id", type=int, required=True)
    m = sub.add_parser("materialize")
    m.add_argument("--artifact-zip", type=Path, required=True)
    m.add_argument("--receipt-zip", type=Path, required=True)
    m.add_argument("--head", required=True)
    m.add_argument("--run-id", type=int, required=True)
    m.add_argument("--artifact-sha256", required=True)
    m.add_argument("--receipt-sha256", required=True)
    args = p.parse_args()
    if args.command == "export":
        # Keep the source/lock/tool version pins bound to the unchanged adapter.
        cfg = json.loads((HERE / "adapter-input.json").read_bytes())
        need(cfg["commit"] == PIN["sourceCommit"] and cfg["target"] == PIN["target"] and
             cfg["expectedGeneratedLockSha256"] == PIN["lockSha256"] and
             cfg["expectedGeneratedLockBytes"] == PIN["lockBytes"] and
             cfg["expectedLockPackages"] == PIN["lockPackages"] and
             all(cfg["tools"][k] == PIN[k] for k in ("cargoAbout", "cargoDeny", "rust")),
             "existing adapter input drift")
        result = export(args.owned_root, args.export_dir,
                        json.loads(args.result_json.read_bytes()), args.head, args.run_id)
    else:
        result = materialize(args.artifact_zip.read_bytes(), args.receipt_zip.read_bytes(),
                             args.head, args.run_id, args.artifact_sha256, args.receipt_sha256, HERE)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
