# NOTICE Minimal Batch (`pg_squeeze` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pg_squeeze` v1.9.6 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`10/83` → `15/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw` に続く3件目。`pg_show_plans` は dot `#944` と重複回避のためスキップ）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/Cybertec-PostgreSQL/pg_squeeze.git` @ `778d170749988bdb00c1170d2dc5954540368e8b` (`ref = REL1_9_6`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pg_squeeze/extension.json` (`89ff18ca6e15ad74abe6e0d4caad9b0c79b5d221857509b843486914f7dab5c7`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pg_squeeze|15` | `build-final-pg-squeeze-pg15-20-private-compare-v1` | `9513610cb5537a44dbbfe952a826efdf61025052fb23271287afeb10f89921e8` | `15.20` |
| `pg_squeeze|16` | `build-final-pg-squeeze-pg16-16-private-compare-v1` | `3343548079a5abcd46333e70b39281878d673883ccd9dc1ac878a93f676ac0d3` | `16.16` |
| `pg_squeeze|17` | `build-final-pg-squeeze-pg17-12-private-compare-v1` | `fe681091c1544774a3fd2d83f1114021dc3236faa62847539541219f51eeeb27` | `17.12` |
| `pg_squeeze|18` | `build-final-pg-squeeze-pg18-7-private-compare-v1` | `d9af70608ca8a88369e3fcd5e800d272fdcde2ed9cbe5c797608c2da38b64c23` | `18.7` |
| `pg_squeeze|19` | `build-final-pg-squeeze-pg19-0-private-compare-v1` | `eecc3b72f8b928444724bf0cd98be8f3b26238a25abc3f273478cb37be4e7e75` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pg_squeeze` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms both NOTICE destinations (`LICENSE`, `LICENSES/UPSTREAM-SOURCE-ATTRIBUTIONS.txt`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pg-squeeze-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pg-squeeze-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
