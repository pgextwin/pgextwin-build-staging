# NOTICE Minimal Batch (`pldebugger` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `pldebugger` v1.11 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`30/83` → `35/83`（+5枠）**（`#941` `hypopg`・`#943` `odbc_fdw`・`#946` `pg_squeeze`・`#949` `pglogical`・`#950` `pgmq`・`#951` `pgq` に続く7件目）
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/EnterpriseDB/pldebugger.git` @ `03e01d79e2e96972f543a3209f75ee5aca66957e` (`ref = v1.11`, `needsWinflex = false`)
- **Manifest**: `build/extensions/pldebugger/extension.json` (`f16e1dcff8eba84a03e557e178112eabb072623b6cb242ab842013134398d5e0`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `pldebugger|15` | `build-final-pldebugger-pg15-20-private-compare-v1` | `64119e2c5712b68781fe8fe1ab6183bb325c313f3f93e9c7e76a5965ddb672ec` | `15.20` |
| `pldebugger|16` | `build-final-pldebugger-pg16-16-private-compare-v1` | `99cb4646e8b3318516e2e7d8b2c9763ed89f37b432deb8e714676168bb166b69` | `16.16` |
| `pldebugger|17` | `build-final-pldebugger-pg17-12-private-compare-v1` | `04b6e52175174914653fb95af8effa042385a6c496e7c097d5b14df4c5a96580` | `17.12` |
| `pldebugger|18` | `build-final-pldebugger-pg18-7-private-compare-v1` | `cf44108cab89f0600917b47062eedf213c080d85ac7518eaec082fa33798f360` | `18.7` |
| `pldebugger|19` | `build-final-pldebugger-pg19-0-private-compare-v1` | `7ee52d2fc7307493840e887102cd36b4c954f505b54d5202db77a2e7b96c5c94` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `pldebugger` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms both NOTICE destinations (`LICENSE`, `UPSTREAM-LICENSE-NOTICE`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-pldebugger-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-pldebugger-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
