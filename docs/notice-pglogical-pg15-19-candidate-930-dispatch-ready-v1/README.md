# NOTICE Minimal Batch (`pglogical` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pglogical` v2.4.8 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`15/83` → `20/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze` に続く4件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/2ndQuadrant/pglogical.git` @ `9a0e182745885ad0152ea387988c95a483396a81` (`ref = REL2_4_8`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pglogical/extension.json` (`c9b0eab8c9f3c50f11d01f185e6979607ea7c87e2c56651b647258b42e705d02`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pglogical|15` | `build-final-pglogical-pg15-20-private-compare-v1` | `7efdb2571438406467acef070484de53f680cc060e5c9c74e17896a574846ab3` | `15.20` |
| `pglogical|16` | `build-final-pglogical-pg16-16-private-compare-v1` | `2cb21b23f04afa3a54dc99835b5652321942ad592b7348131cc482f2a96540e5` | `16.16` |
| `pglogical|17` | `build-final-pglogical-pg17-12-private-compare-v1` | `04e5957e147d0ef7faecdbf3f57633fec497fd3ad2901c5cf32db9dafccb294e` | `17.12` |
| `pglogical|18` | `build-final-pglogical-pg18-7-private-compare-v1` | `7585e3241a864eeb532dfd385af0e3274ffe5ac227a4aee3265f810c8c07647a` | `18.7` |
| `pglogical|19` | `build-final-pglogical-pg19-0-private-compare-v1` | `3e62fe82f4fc0863efdaf439894a8738057248f991a87235dbf3ab261c17bcb5` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pglogical` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 3 NOTICE destinations (`COPYRIGHT`, `POSTGRESQL-COPYRIGHT`, `POSTGRESQL-GETOPT-LONG-NOTICE`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pglogical-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pglogical-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
