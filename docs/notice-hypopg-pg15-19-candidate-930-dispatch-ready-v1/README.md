# NOTICE Minimal Batch (`hypopg` PG15–19) — `#930` Candidate-Bound Dispatch-Ready Input

## Scope & Numerator Change
- **Target**: `hypopg` v1.4.6 (`PG15` / `PG16` / `PG17` / `PG18` / `PG19`, 5 slots, `wave1-clean-self-contained`, `adapterExternalFetchKind = null`)
- **Base Anchor**: `#930` (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, `candidate/final-296-v1` + `#842+#847+#850+#926+#929` applied)
- **Numerator Change**: `NOTICE dispatch-ready（#930 candidate束縛）`: **`0/83` → `5/83`（+5枠）**
- **Formal State**: 正式NOTICE閉包 `0/83`・正式結合 `0/296`・`formalBindingCount = 0` 維持

## Dispatch Target & Pinned Digests
- **Repository**: `pgextwin/private-prep`
- **Workflow**: `.github/workflows/single-slot-final.yml` (`mode = build_compare`)
  - Raw SHA-256: `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`
  - Git blob SHA-1: `b21d1e412b2610c6b955525b10fd0386bb34e233`
- **Shared Candidate Files SHA-256 (`#930`)**: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
- **Upstream Source**: `https://github.com/HypoPG/hypopg.git` @ `32e0f751ef2bda3fa94ad1385604bf50b968d6f0` (`ref = 1.4.6`, `needsWinflex = false`)
- **Manifest**: `build/extensions/hypopg/extension.json` (`8e56333ae93a0a4b706e9e25238321e1d5faa445be5ba684e45845d4afb1d5db`)

| Slot | Planned Scope | `#930` Recomputed `effective_recipe_sha256` | SDK (`pg_version`) |
| --- | --- | --- | --- |
| `hypopg|15` | `build-final-hypopg-pg15-20-private-compare-v1` | `2b0afff517b3f59cd631586cf8507e6edc5e11b1a6057af9e72606db89d531e8` | `15.20` |
| `hypopg|16` | `build-final-hypopg-pg16-16-private-compare-v1` | `6420b5473e7fa72efdb5bbae4734a3739de43e8b439d909758efdda2ad0c7b92` | `16.16` |
| `hypopg|17` | `build-final-hypopg-pg17-12-private-compare-v1` | `b0a34e3a7a3426a8ab21fc63eba3c19ccef8d436893ee7a414b085d562044792` | `17.12` |
| `hypopg|18` | `build-final-hypopg-pg18-7-private-compare-v1` | `df9e2706e2fd080d83778c547b072fff53a295c27c68f2c238c89d892021bcc5` | `18.7` |
| `hypopg|19` | `build-final-hypopg-pg19-0-private-compare-v1` | `731bb520fc8ef39a14c1ad98fe0c74c8a0086468c9bb97511d3d5deee8bd0155` | `19.0` |

## Expected Receipt & Artifacts
- Sole bounded readback artifact: `readback.json` (separated from `unsigned-inner.zip` per `#926`).
- Projected `stage.*` fields: 11 unconditional keys (`curlSourceReceiptSha256` omitted because `hypopg` is non-`http`).
- `actualNotice61DiagnosticObservation` confirms all 5 NOTICE destinations (`LICENSE` + 4 `LICENSES/hypopg-*.txt`) and `formalBindingCount = 0`.

## Offline Verification
```bash
python3 scripts/final-private-prep/test-notice-hypopg-pg15-19-candidate-930-ready.py --reviewer-622 /path/to/review-final-private-build-output.py
```

## Failure Triage
See `failureTriage` in `notice-hypopg-pg15-19-dispatch-input.json` (6 classes: `RECIPE_DIGEST_MISMATCH`, `NOTICE61_APPROVAL_REJECTED`, `NOTICE_ROSTER_OR_ZIP_DEST_MISMATCH`, `SDK_OR_UPSTREAM_PIN_MISMATCH`, `WORKFLOW_RAW_SHA_DRIFT`, `REVIEWER_622_STAGE_OR_READBACK_FAIL`).
