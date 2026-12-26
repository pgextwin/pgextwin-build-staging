# NOTICE Minimal Batch (`set_user` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `set_user` v4.3.0 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`35/83` → `40/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq`・`#951` `pgq`・`#952` `pldebugger` に続く8件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/pgaudit/set_user.git` @ `45fc481de6874c2afc5199d7efbd2e32c66d702e` (`ref = REL4_3_0`, `needsWinflex = false`)
- **Manifest**: `build/extensions/set_user/extension.json` (`82082ce3cb69459b4daa93bfc528746d73b6f7b6062f748620f3bb1717ae44c4`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `set_user|15` | `build-final-set-user-pg15-20-private-compare-v1` | `08f1baf4d0eef58d30be33b245772d9411eebfd58756fa1527b58ca5724a7073` | `15.20` |
| `set_user|16` | `build-final-set-user-pg16-16-private-compare-v1` | `fe1f635b0bb19e06d51f0ba7349ee6770aaa623919d3f1ececf06068197af22f` | `16.16` |
| `set_user|17` | `build-final-set-user-pg17-12-private-compare-v1` | `4cf541a961b188242775f1eb65eab2ab375e2727c5c905bbf48419724c324a16` | `17.12` |
| `set_user|18` | `build-final-set-user-pg18-7-private-compare-v1` | `7ddded4a5652b9b8580e516795c94e50d1f5a5bc7239d159029cdbf5ffb6d0ab` | `18.7` |
| `set_user|19` | `build-final-set-user-pg19-0-private-compare-v1` | `06d23352d72e7cc81e27899e39c21daa931df111219d134c52eb2e3a5b9f1e1c` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `set_user` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 4 NOTICE destinations (`LICENSE`, `LICENSES/POSTGRESQL-REL_15_0-COPYRIGHT`, `LICENSES/SET-USER-POSTGRESQL-COMPATIBILITY`, `LICENSES/SET-USER-OPENBSD-ISC-NOTICE`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-set-user-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-set-user-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
