# NOTICE Minimal Batch (`odbc_fdw` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `odbc_fdw` v0.5.2.3 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`5/83` → `10/83`（+5枠）**（`#941` `hypopg` 5枠に続く2件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/CartoDB/odbc_fdw.git` @ `dfb157dbf75c41381687608caf8fd35e2f973493` (`needsWinflex = false`)
- **Manifest**: `build/extensions/odbc_fdw/extension.json` (`5632a6c7b1ee70706fda6a2c4536d282079653aae0bdd097144e1ac00e22d7a9`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `odbc_fdw|15` | `build-final-odbc-fdw-pg15-20-private-compare-v1` | `eedca6e8d86a433760b3a64d15e9540ecf5f7c3542090dc913e04a1cc98981ee` | `15.20` |
| `odbc_fdw|16` | `build-final-odbc-fdw-pg16-16-private-compare-v1` | `bfab0153f1c091f8dcb68633fb8affd79ce806228e1b12df9eb4c68382d038f1` | `16.16` |
| `odbc_fdw|17` | `build-final-odbc-fdw-pg17-12-private-compare-v1` | `47b65500cf013f64944169b6a5033e6d0560b001f2a0fe49bba1281072022cbc` | `17.12` |
| `odbc_fdw|18` | `build-final-odbc-fdw-pg18-7-private-compare-v1` | `4e1188cd0e9a22cf92c092945a9b1d1dcba42382447cd2f319419573d5aa2e2b` | `18.7` |
| `odbc_fdw|19` | `build-final-odbc-fdw-pg19-0-private-compare-v1` | `0f316e6a7f88fb7eebf73aa9bb5950960b07b8ee32a0e057b09c47560befd598` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `odbc_fdw` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 3 NOTICE destinations (`LICENSE`, `LICENSES/ODBC-FDW-SOURCE-ATTRIBUTION`, `LICENSES/TDS-FDW-LICENSE`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-odbc-fdw-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-odbc-fdw-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
