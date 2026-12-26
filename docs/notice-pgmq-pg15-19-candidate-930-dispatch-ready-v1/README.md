# NOTICE Minimal Batch (`pgmq` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pgmq` v1.13.2 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `sql-only`, `pgmq|15 = wave0-canary`, `pgmq|16..19 = wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`20/83` → `25/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical` に続く5件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/pgmq/pgmq.git` @ `51468f6ba2afeb4a4a9a67e9a532f37b590a0929` (`ref = v1.13.2`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pgmq/extension.json` (`192d08e724c8261fd4d35a1891dbc59c0bd5ecbbfbc6c7aa25b2b2554b7a24ce`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pgmq|15` | `build-final-pgmq-pg15-20-private-compare-v1` | `dde2acb56566ff21b4ce788a803d24f91ca1065fd2280fe6ab1407439ee129a3` | `15.20` |
| `pgmq|16` | `build-final-pgmq-pg16-16-private-compare-v1` | `5763fe25a456096ef36eddbdc7590e41d6cc362033fcd07954991f46caf649cc` | `16.16` |
| `pgmq|17` | `build-final-pgmq-pg17-12-private-compare-v1` | `de44cd86406f3b8d796599de6be7ef1b9703bf01dfe902e445dcc08286b198ea` | `17.12` |
| `pgmq|18` | `build-final-pgmq-pg18-7-private-compare-v1` | `92e84fe37a494a88843870dcf9022c04c2b9af6866c7a8756c47621b9bc62103` | `18.7` |
| `pgmq|19` | `build-final-pgmq-pg19-0-private-compare-v1` | `3ea4f8b5409227c3075df660a55ed937b9cbdc9b97622c2fbea20d436f7bce81` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pgmq` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms the NOTICE destination (`LICENSE`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pgmq-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pgmq-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
