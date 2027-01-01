#!/usr/bin/env python3
"""Unit tests for wrappers 1B stage3 receipt aggregation and acceptance script."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate_stage3_receipts import (
    DEFAULT_CONFIG_PATH,
    aggregate_stage3,
    load_inputs_from_dir,
    main as cli_main,
    render_markdown,
)

CFG = json.loads(DEFAULT_CONFIG_PATH.read_text(encoding="utf-8"))
EXPECTED_HEAD = CFG["candidatePr"]["expectedHeadSha"]
OLD_HEAD = CFG["candidatePr"]["supersededHeadSha"]
HEX64_A = "a" * 64
HEX64_B = "b" * 64
HEX64_C = "c" * 64
HEX64_D = "d" * 64


def make_valid_stage3_receipt(pg_major: int) -> dict:
    fdws = list(CFG["expectedFdws"])
    duck_cfg = CFG["expectedDuckdbNativeLicenses"]
    originals = [
        {
            "path": "LICENSE" if i == 0 else f"third_party/lib{i}/LICENSE",
            "bytes": 1000 + i,
            "sha256": f"{i:064x}" if i > 0 else "7" * 64,
        }
        for i in range(duck_cfg["originalsCount"])
    ]
    return {
        "candidateOnly": True,
        "extension": "wrappers",
        "pgMajor": pg_major,
        "measurementStage": "stage3",
        "arch": "x64",
        "sourceCommit": CFG["upstreamSourceCommit"],
        "stage": "complete",
        "success": True,
        "formalInclusion": False,
        "signature": False,
        "features": [f"pg{pg_major}"] + fdws,
        "fdws": fdws,
        "fdwCount": 18,
        "featureScope": "candidate experiment only",
        "formalFeatureScopeSelected": False,
        "pgVersion": f"PostgreSQL {pg_major}.7",
        "rust": "rustc 1.97.1 (deadbeef 2026-12-01)",
        "lock": {"sha256": HEX64_A, "packages": 1010, "mode": "upstream-lock"},
        "localLicenseBinding": {
            "rootGitBlob": CFG["expectedRootLicenseBlob"],
            "sha256": HEX64_B,
            "metadataOnly": True,
        },
        "notices": {
            "licenseTexts": 16,
            "licenseJsonSha256": HEX64_B,
            "noticeSha256": HEX64_C,
            "candidatePolicyOnly": True,
        },
        "duckdbNativeLicenses": {
            "repository": duck_cfg["repository"],
            "commit": duck_cfg["commit"],
            "engineVersion": duck_cfg["engineVersion"],
            "crateVersion": duck_cfg["crateVersion"],
            "bundledArchiveSha256": duck_cfg["bundledArchiveSha256"],
            "originalsCount": duck_cfg["originalsCount"],
            "originals": originals,
        },
        "dependencyGraph": {"root": "wrappers", "nonDevClosureCount": 620},
        "representativeSqlPassed": True,
        "fdwObjectsCreated": 18,
        "zip": {"bytes": 45678901, "sha256": HEX64_D, "members": 42, "uploaded": False},
    }


class Stage3ReceiptAcceptanceTest(unittest.TestCase):
    def test_all_four_pg_slots_pass(self) -> None:
        slots = {
            pg: {"runId": 53080000000 + pg, "headSha": EXPECTED_HEAD, "receipt": make_valid_stage3_receipt(pg)}
            for pg in (15, 16, 17, 18)
        }
        report = aggregate_stage3(slots, CFG)
        s = report["summary"]
        self.assertTrue(s["overallPass"])
        self.assertEqual(s["verdict"], "ACCEPTED_STAGE3_CANDIDATE")
        self.assertEqual(s["passedPgSlotsCount"], 4)
        self.assertEqual(s["failedPgSlotsCount"], 0)
        self.assertEqual(s["missingPgSlotsCount"], 0)
        self.assertEqual(s["passedFdwSlotPairs"], 72)
        self.assertEqual(s["missingOrFailedFdwSlotPairs"], 0)
        self.assertEqual(s["stage3AddedPassedPairs"], 16)
        self.assertEqual(s["stage3AddedTotalPairs"], 16)
        self.assertFalse(s["placeholderDetected"])
        md = render_markdown(report)
        self.assertIn("ACCEPTED_STAGE3_CANDIDATE", md)
        self.assertIn("`duckdb_fdw` | stage3追加", md)
        self.assertIn("`wasm_fdw` | stage3追加", md)

    def test_missing_pg_slots_counted(self) -> None:
        slots = {
            18: {"runId": 53080000018, "headSha": EXPECTED_HEAD, "receipt": make_valid_stage3_receipt(18)}
        }
        report = aggregate_stage3(slots, CFG)
        s = report["summary"]
        self.assertFalse(s["overallPass"])
        self.assertEqual(s["missingPgSlots"], [15, 16, 17])
        self.assertEqual(s["missingPgSlotsCount"], 3)
        self.assertEqual(s["passedFdwSlotPairs"], 18)
        self.assertEqual(s["missingOrFailedFdwSlotPairs"], 54)

    def test_duckdb_native_licenses_validation(self) -> None:
        rec = make_valid_stage3_receipt(18)
        rec["duckdbNativeLicenses"]["originalsCount"] = 27
        rec["duckdbNativeLicenses"]["originals"].pop()
        slots = {18: {"runId": 53080000018, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage3(slots, CFG)
        self.assertFalse(report["summary"]["overallPass"])
        errs = report["slots"]["18"]["errors"]
        self.assertIn("duckdbNativeLicenses_originalsCount_mismatch:expected=28,actual=27", errs)
        self.assertIn("duckdbNativeLicenses_originals_length_mismatch", errs)

    def test_missing_duckdb_native_licenses_rejected(self) -> None:
        rec = make_valid_stage3_receipt(17)
        del rec["duckdbNativeLicenses"]
        slots = {17: {"runId": 53080000017, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage3(slots, CFG)
        self.assertIn("duckdbNativeLicenses_missing", report["slots"]["17"]["errors"])

    def test_old_head_75f352a4_rejected(self) -> None:
        slots = {
            18: {"runId": 53080000018, "headSha": OLD_HEAD, "receipt": make_valid_stage3_receipt(18)}
        }
        report = aggregate_stage3(slots, CFG)
        self.assertFalse(report["summary"]["overallPass"])
        self.assertIn("head_sha_is_superseded_old_head:75f352a4", report["slots"]["18"]["errors"])

    def test_placeholder_and_dummy_hash_detected(self) -> None:
        rec = make_valid_stage3_receipt(16)
        rec["zip"]["sha256"] = "0" * 64
        rec["rust"] = "PENDING"
        slots = {16: {"runId": 53080000016, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage3(slots, CFG)
        self.assertTrue(report["summary"]["placeholderDetected"])
        self.assertGreaterEqual(report["summary"]["placeholderCount"], 2)

    def test_missing_stage3_fdw_and_boundary_violation(self) -> None:
        rec = make_valid_stage3_receipt(15)
        rec["fdws"].remove("wasm_fdw")
        rec["fdwCount"] = 17
        rec["fdwObjectsCreated"] = 17
        rec["zip"]["uploaded"] = True
        rec["signature"] = True
        slots = {15: {"runId": 53080000015, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage3(slots, CFG)
        slot15 = report["slots"]["15"]
        self.assertEqual(slot15["missingFdws"], ["wasm_fdw"])
        self.assertEqual(slot15["perFdwStatus"]["wasm_fdw"], "MISSING_FDW")
        self.assertIn("zip_uploaded_not_false", slot15["errors"])
        self.assertIn("signature_not_false", slot15["errors"])

    def test_manifest_dir_and_strict_cli(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            manifest_slots = {}
            for pg in (15, 16, 17, 18):
                rfile = tmp / f"wrappers-stage3-pg{pg}-receipt" / "candidate-probe-receipt.json"
                rfile.parent.mkdir(parents=True, exist_ok=True)
                rfile.write_text(json.dumps(make_valid_stage3_receipt(pg)), encoding="utf-8")
                manifest_slots[str(pg)] = {
                    "runId": 53080000000 + pg,
                    "headSha": EXPECTED_HEAD,
                    "receiptPath": str(rfile.relative_to(tmp)),
                }
            manifest_path = tmp / "runs.json"
            manifest_path.write_text(json.dumps({"slots": manifest_slots}), encoding="utf-8")
            out_json = tmp / "report.json"
            out_md = tmp / "report.md"

            rc = cli_main(
                [
                    "--manifest",
                    str(manifest_path),
                    "--out-json",
                    str(out_json),
                    "--out-md",
                    str(out_md),
                    "--strict",
                ]
            )
            self.assertEqual(rc, 0)
            loaded = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertTrue(loaded["summary"]["overallPass"])
            self.assertEqual(loaded["summary"]["passedFdwSlotPairs"], 72)

            discovered = load_inputs_from_dir(tmp, EXPECTED_HEAD)
            self.assertEqual(sorted(discovered.keys()), [15, 16, 17, 18])

            partial = copy.deepcopy(manifest_slots)
            del partial["18"]
            partial_path = tmp / "partial.json"
            partial_path.write_text(json.dumps({"slots": partial}), encoding="utf-8")
            self.assertEqual(
                cli_main(["--manifest", str(partial_path), "--out-json", str(out_json), "--strict"]),
                2,
            )


if __name__ == "__main__":
    unittest.main()
