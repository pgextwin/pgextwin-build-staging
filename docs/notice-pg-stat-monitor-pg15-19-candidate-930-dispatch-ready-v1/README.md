# NOTICE Minimal Batch (`pg_stat_monitor` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pg_stat_monitor` v2.4.1 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave2-meson-ninja-gated`, `adapterExternalFetchKind = meson-ninja-pypi-wheels`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`50/83` → `55/83`（+5枠）**（既存の `#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq`・`#951` `pgq`・`#952` `pldebugger`・`#953` `set_user`・`#954` `orafce` および先行オープン済みの `#955` `h3` PG15–19 に続く11件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/percona/pg_stat_monitor.git` @ `33eeadf2a4b7bfe9797fbd867d506a4c0cb176db` (`ref = 2.4.1`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pg_stat_monitor/extension.json` (`9f6c64b27918ff14220f34732ecb9e3154e3c7093a44ff9e4f856296ba4e277f`)
- **Adapter**: `build/extensions/pg_stat_monitor/adapter.ps1` (`e7a98396cef4a2942df08455547c4d8079f696f074d0104f50d964eb22e2509d`)
- **Pinned Meson/Ninja Wheels (`allow_pinned_meson_ninja_get = true`)**:
  - `meson-1.8.3-py3-none-any.whl` (`1014616` bytes, `ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233`)
  - `ninja-1.11.1.4-py3-none-win_amd64.whl` (`296461` bytes, `4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pg_stat_monitor|15` | `build-final-pg-stat-monitor-pg15-20-private-compare-v1` | `08149c131dd290a66cb10224e689e5310f1d798e8db91abc8b2c224c8d0e8481` | `15.20` |
| `pg_stat_monitor|16` | `build-final-pg-stat-monitor-pg16-16-private-compare-v1` | `f3774cc55edeb61894674e682b52c67b040fcaa2fca7a483aada57e10c406652` | `16.16` |
| `pg_stat_monitor|17` | `build-final-pg-stat-monitor-pg17-12-private-compare-v1` | `7d52b7a211b6ef3963246dc29ac92c51ab73b00fa63de4096ffaff5060609302` | `17.12` |
| `pg_stat_monitor|18` | `build-final-pg-stat-monitor-pg18-7-private-compare-v1` | `f3a707c0a69d29dccc72d818b8d8a647cb977b23ccd5675eb6c0825f5297419f` | `18.7` |
| `pg_stat_monitor|19` | `build-final-pg-stat-monitor-pg19-0-private-compare-v1` | `2b4d144b6a051b0eb9291fb7cdc95e294fa71a58911efa7f5abd7bfc63a02c32` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pg_stat_monitor` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms both NOTICE destinations (`LICENSE`, `LICENSES/UPSTREAM-SOURCE-ATTRIBUTIONS.txt`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pg-stat-monitor-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pg-stat-monitor-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_MESON_NINJA_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
