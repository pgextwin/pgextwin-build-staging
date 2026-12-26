# NOTICE Minimal Batch (`pg_show_plans` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pg_show_plans` v2.1.8 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`60/83` → `65/83`（+5枠）**（先行オープン済みの `#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq`・`#951` `pgq`・`#952` `pldebugger`・`#953` `set_user`・`#954` `orafce`・`#955` `h3`・`#957` `pg_stat_monitor`・`#958` `roaringbitmap` に続く13件目。なお `#944` は `not-included-23-to-26-public-safe-supplement-v1` の非中央ディレクトリ枠であり、本 `#930` NOTICE中央枠とは別トラック・ファイル重複なし）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/cybertec-postgresql/pg_show_plans.git` @ `92ecb21f8f2307a4bc7db8f01623599e75930fc2` (`ref = v2.1.8`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pg_show_plans/extension.json` (`bedaaeb359f661001c745c63a64575980a9d999865cee481a6b49fefeeae160d`)
- **Adapter**: `extensions/pg_show_plans/adapter.ps1` (`863807a23c63b31409f31bde99ee5d9d3cbab863f1a917f17606618c5fd101a7`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pg_show_plans|15` | `build-final-pg-show-plans-pg15-20-private-compare-v1` | `50e54f2c43d50e02c1efd66777665a842f0386cc26a6fe59d4b91f0e20ef315f` | `15.20` |
| `pg_show_plans|16` | `build-final-pg-show-plans-pg16-16-private-compare-v1` | `957739b46d079844c44ec444a3539cabed47ca283b4c22a123b39503409d1545` | `16.16` |
| `pg_show_plans|17` | `build-final-pg-show-plans-pg17-12-private-compare-v1` | `43f742947de02026d4822009d20128f5c538b6fda2663435745ec95ef6b52d80` | `17.12` |
| `pg_show_plans|18` | `build-final-pg-show-plans-pg18-7-private-compare-v1` | `232cc4a897ab865367227272619e3a9e95648597eb0c1a145c06e760d56b3f72` | `18.7` |
| `pg_show_plans|19` | `build-final-pg-show-plans-pg19-0-private-compare-v1` | `3b4b19aef9ea4e00f8cd940abf997685801d23eca97be86d0f454cabb4b0d97f` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pg_show_plans` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 3 NOTICE destinations (`LICENSE`, `LICENSES/PG-SHOW-PLANS-SOURCE-ATTRIBUTION`, `LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pg-show-plans-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pg-show-plans-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
