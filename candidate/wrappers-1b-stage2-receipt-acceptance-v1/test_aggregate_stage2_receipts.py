#!/usr/bin/env python3
"""Unit tests for wrappers 1B stage2 receipt aggregation and acceptance script."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aggregate_stage2_receipts import (
    DEFAULT_CONFIG_PATH,
    aggregate_stage2,
    load_inputs_from_dir,
    load_inputs_from_manifest,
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


def make_valid_receipt(pg_major: int) -> dict:
    fdws = list(CFG["expectedFdws"])
    return {
        "candidateOnly": True,
        "extension": "wrappers",
        "pgMajor": pg_major,
        "measurementStage": "stage2",
        "arch": "x64",
        "sourceCommit": CFG["upstreamSourceCommit"],
        "stage": "complete",
        "success": True,
        "formalInclusion": False,
        "signature": False,
        "features": [f"pg{pg_major}"] + fdws,
        "fdws": fdws,
        "fdwCount": 14,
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
            "licenseTexts": 14,
            "licenseJsonSha256": HEX64_B,
            "noticeSha256": HEX64_C,
            "candidatePolicyOnly": True,
        },
        "dependencyGraph": {"root": "wrappers", "nonDevClosureCount": 380},
        "representativeSqlPassed": True,
        "fdwObjectsCreated": 14,
        "zip": {"bytes": 12345678, "sha256": HEX64_D, "members": 18, "uploaded": False},
    }


class Stage2ReceiptAcceptanceTest(unittest.TestCase):
    def test_all_four_pg_slots_pass(self) -> None:
        self.assertEqual(EXPECTED_HEAD, "b2a3eab2d91f006e50be65272b6fded13bf47391")
        slots = {
            pg: {"runId": 53070000000 + pg, "headSha": EXPECTED_HEAD, "receipt": make_valid_receipt(pg)}
            for pg in (15, 16, 17, 18)
        }
        report = aggregate_stage2(slots, CFG)
        s = report["summary"]
        self.assertTrue(s["overallPass"])
        self.assertEqual(s["verdict"], "ACCEPTED_STAGE2_CANDIDATE")
        self.assertEqual(s["passedPgSlotsCount"], 4)
        self.assertEqual(s["failedPgSlotsCount"], 0)
        self.assertEqual(s["missingPgSlotsCount"], 0)
        self.assertEqual(s["passedFdwSlotPairs"], 56)
        self.assertEqual(s["missingOrFailedFdwSlotPairs"], 0)
        self.assertFalse(s["placeholderDetected"])
        self.assertEqual(s["placeholderCount"], 0)
        md = render_markdown(report)
        self.assertIn("ACCEPTED_STAGE2_CANDIDATE", md)
        self.assertIn("仮値有無: **なし**", md)

    def test_missing_pg_slots_counted_mechanically(self) -> None:
        slots = {
            18: {"runId": 53070000018, "headSha": EXPECTED_HEAD, "receipt": make_valid_receipt(18)}
        }
        report = aggregate_stage2(slots, CFG)
        s = report["summary"]
        self.assertFalse(s["overallPass"])
        self.assertEqual(s["passedPgSlots"], [18])
        self.assertEqual(s["missingPgSlots"], [15, 16, 17])
        self.assertEqual(s["missingPgSlotsCount"], 3)
        self.assertEqual(s["passedFdwSlotPairs"], 14)
        self.assertEqual(s["missingOrFailedFdwSlotPairs"], 42)

    def test_failed_license_stage_receipt_rejected(self) -> None:
        bad = make_valid_receipt(18)
        bad["stage"] = "licenses"
        bad["success"] = False
        bad["failure"] = "cargo exit 1"
        bad["representativeSqlPassed"] = False
        bad["fdwObjectsCreated"] = 0
        bad["zip"] = None
        slots = {
            pg: {"runId": 53070000000 + pg, "headSha": EXPECTED_HEAD, "receipt": make_valid_receipt(pg)}
            for pg in (15, 16, 17)
        }
        slots[18] = {"runId": 53070000018, "headSha": EXPECTED_HEAD, "receipt": bad}
        report = aggregate_stage2(slots, CFG)
        s = report["summary"]
        self.assertFalse(s["overallPass"])
        self.assertEqual(s["failedPgSlots"], [18])
        self.assertEqual(s["missingOrFailedFdwSlotPairs"], 14)
        self.assertIn("stage_not_complete:licenses", report["slots"]["18"]["errors"])
        self.assertIn("failure_present:cargo exit 1", report["slots"]["18"]["errors"])

    def test_old_head_75f352a4_and_old_run_id_rejected(self) -> None:
        slots = {
            18: {"runId": 53068098336, "headSha": OLD_HEAD, "receipt": make_valid_receipt(18)}
        }
        report = aggregate_stage2(slots, CFG)
        self.assertFalse(report["summary"]["overallPass"])
        errs = report["slots"]["18"]["errors"]
        self.assertIn("head_sha_is_superseded_old_head:75f352a4", errs)
        self.assertIn("run_id_is_superseded_old_head_run:53068098336", errs)

    def test_placeholder_and_dummy_hash_detected(self) -> None:
        rec = make_valid_receipt(17)
        rec["notices"]["noticeSha256"] = "0" * 64
        rec["rust"] = "TBD"
        slots = {17: {"runId": 53070000017, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage2(slots, CFG)
        s = report["summary"]
        self.assertFalse(s["overallPass"])
        self.assertTrue(s["placeholderDetected"])
        self.assertGreaterEqual(s["placeholderCount"], 2)
        paths = {p["path"] for p in report["placeholders"]}
        self.assertIn("pg17.receipt.notices.noticeSha256", paths)
        self.assertIn("pg17.receipt.rust", paths)

    def test_missing_fdw_and_boundary_violation_rejected(self) -> None:
        rec = make_valid_receipt(16)
        rec["fdws"].remove("redis_fdw")
        rec["fdwCount"] = 13
        rec["fdwObjectsCreated"] = 13
        rec["zip"]["uploaded"] = True
        rec["formalInclusion"] = True
        slots = {16: {"runId": 53070000016, "headSha": EXPECTED_HEAD, "receipt": rec}}
        report = aggregate_stage2(slots, CFG)
        slot16 = report["slots"]["16"]
        self.assertEqual(slot16["status"], "FAIL")
        self.assertEqual(slot16["missingFdws"], ["redis_fdw"])
        self.assertEqual(slot16["perFdwStatus"]["redis_fdw"], "MISSING_FDW")
        self.assertIn("zip_uploaded_not_false", slot16["errors"])
        self.assertIn("formalInclusion_not_false", slot16["errors"])

    def test_manifest_and_dir_cli_modes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            manifest_slots = {}
            for pg in (15, 16, 17, 18):
                rfile = tmp / f"wrappers-stage2-pg{pg}-receipt" / "candidate-probe-receipt.json"
                rfile.parent.mkdir(parents=True, exist_ok=True)
                rfile.write_text(json.dumps(make_valid_receipt(pg)), encoding="utf-8")
                manifest_slots[str(pg)] = {
                    "runId": 53070000000 + pg,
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
            self.assertIn("ACCEPTED_STAGE2_CANDIDATE", out_md.read_text(encoding="utf-8"))

            # Also verify --receipt-dir discovery mode
            discovered = load_inputs_from_dir(tmp, EXPECTED_HEAD)
            self.assertEqual(sorted(discovered.keys()), [15, 16, 17, 18])

            # Verify --strict exits 2 on incomplete manifest
            partial = copy.deepcopy(manifest_slots)
            del partial["15"]
            partial_path = tmp / "partial.json"
            partial_path.write_text(json.dumps({"slots": partial}), encoding="utf-8")
            rc_partial = cli_main(["--manifest", str(partial_path), "--out-json", str(out_json), "--strict"])
            self.assertEqual(rc_partial, 2)


if __name__ == "__main__":
    unittest.main()
