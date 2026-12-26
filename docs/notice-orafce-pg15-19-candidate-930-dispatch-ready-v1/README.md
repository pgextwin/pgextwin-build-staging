# NOTICE Minimal Batch (`orafce` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `orafce` v4.17.3 (`VERSION_4_17_3`, `PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave2-meson-ninja-gated`, `adapterExternalFetchKind = meson-ninja-pypi-wheels`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`40/83` → `45/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq`・`#951` `pgq`・`#952` `pldebugger`・`#953` `set_user` に続く9件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/orafce/orafce.git` @ `c03eefe5fcfe59c4a5b564676be3ffb33e191e5d` (`ref = VERSION_4_17_3`, `needsWinflex = false`)
- **Manifest**: `build/extensions/orafce/extension.json` (`f28c1f25f5286417b0af4da39d9bdea92a3ac5283c83a26c2c0e922f218f698c`)
- **Adapter**: `build/extensions/orafce/adapter.ps1` (`24e7c13cdac13f3a7eddaf470bfe9a1833bc42884e9076fc935240815ba73ef3`)
- **Pinned Meson/Ninja Wheels (`allow_pinned_meson_ninja_get = true`)**:
  - `meson-1.8.3-py3-none-any.whl` (`1014616` bytes, `ef02b806ce0c5b6becd5bb5dc9fa67662320b29b337e7ace73e4354500590233`)
  - `ninja-1.11.1.4-py3-none-win_amd64.whl` (`296461` bytes, `4617b3c12ff64b611a7d93fd9e378275512bb36eff8babff7c83f5116b4f8d66`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `orafce|15` | `build-final-orafce-pg15-20-private-compare-v1` | `5002430060250b746b6753142667a24ed912816a9a902b5a33493b54400a7256` | `15.20` |
| `orafce|16` | `build-final-orafce-pg16-16-private-compare-v1` | `cf19c1db5bf0579021bff30bdc4c80efe984912b571c5f7949d9d38ea940ba50` | `16.16` |
| `orafce|17` | `build-final-orafce-pg17-12-private-compare-v1` | `6b3f0d41abe3b5c4a4a1c78475e5c8b5266fde77b5bddc19fade5f4906c8dc2c` | `17.12` |
| `orafce|18` | `build-final-orafce-pg18-7-private-compare-v1` | `3103a31792a49fc05083ba9ca10145da7c57d2a39e5d9e7ab4e782f2b692bdbe` | `18.7` |
| `orafce|19` | `build-final-orafce-pg19-0-private-compare-v1` | `ca26c002ee4d017768b31dd947ea022b8cae736a6ce393864bbaf8745132169e` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `orafce` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 3 NOTICE destinations (`LICENSE`, `LICENSES/BISON-3.8.2-GENERATED-SKELETON-EXCEPTION`, `LICENSES/GNU-BISON-3.8.2-COPYING`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-orafce-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-orafce-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_MESON_NINJA_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
