# NOTICE Minimal Batch (`pgq` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pgq` v3.5.3 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`25/83` → `30/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq` に続く6件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/pgq/pgq.git` @ `77055f8267b86f0443e4257425d52bf1c3595a5c` (`ref = v3.5.3`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pgq/extension.json` (`cce46c97d8f5b4651357473a584d0d452bf4e422b4ffadd5d0c963427d157cd1`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pgq|15` | `build-final-pgq-pg15-20-private-compare-v1` | `05f6119697771c6fb5b5f7c465d9f842e9859fbae47db029d4e14c05d6cae7d4` | `15.20` |
| `pgq|16` | `build-final-pgq-pg16-16-private-compare-v1` | `a3242d5837a0e10de6df8907b852b7fa2deff6b69cfbfcfb12cc412243d3a1cc` | `16.16` |
| `pgq|17` | `build-final-pgq-pg17-12-private-compare-v1` | `98d60f7f1e61a3ed067a9bc68683c813b7c28c5aa542c094decdcc459519f289` | `17.12` |
| `pgq|18` | `build-final-pgq-pg18-7-private-compare-v1` | `b18a3213baacbb73206a9191e799fa7848b45d3086bc770297d28cbac9601043` | `18.7` |
| `pgq|19` | `build-final-pgq-pg19-0-private-compare-v1` | `61e4aa5e0a41244f2c8ee88b2bb8c28df69e98437ff33fe3bef5c342b815772e` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pgq` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 3 NOTICE destinations (`LICENSE`, `LICENSES/JSONTRIGA-ISC`, `LICENSES/MAKESQL-SLONY-I-ISC`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pgq-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pgq-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
