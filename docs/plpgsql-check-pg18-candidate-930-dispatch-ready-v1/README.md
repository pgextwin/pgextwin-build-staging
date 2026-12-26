# `plpgsql_check|18` Direct Dispatch-Ready Input on `#930` (`candidate/final-296-v1`) — Draft Only

**NO DISPATCH · OPEN DRAFT ONLY · NEVER MERGE · formalBindingCount = 0**

## Scope & `#880` Cross-Check

Finalizes the next minimal single slot **`plpgsql_check|18`** (4 of 5 `plpgsql_check` slots, following `#931` `plpgsql_check|15`, `#932` `plpgsql_check|16`, and `#933` `plpgsql_check|17`) as a direct dispatch-ready input anchored to **PR `#930`** (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, base `candidate/final-296-v1`).

- **Why not duplicate with `#880`**: `#880` (`ea34571c3f4ecb3c82eb1cb692f78d28a1a61da7`, base `main`) pinned pre-`#926`/`#929`/`#930` HEAD `3525b403` (`effective_recipe_sha256 = 6de8af48...`, `common_candidate_files_sha256 = fdb57111...`).
- **Bound to `#930`**: Recomputes `plpgsql_check|18` `effective_recipe_sha256 = 7d1e3df4d5ebe8e02a96871ed572cad34d516ac61882bf69d74c17da67018993` (`common_candidate_files_sha256 = 253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`), binds `#926`'s sole `readback.json` + separate `unsigned-inner.zip` upload (`central-extension-attested.yml` `c5dbf3c1...`), and binds `#929`'s `project_build_compare_stage` 12 `stage.*` fields (11 unconditional fields present; 12th `curlSourceReceiptSha256` omitted for non-`http` slot).

## Dispatch Target & Inputs (`plpgsql_check|18`)

- **Repository**: `pgextwin/private-prep`
- **Workflow**: `Private single-slot final diagnostic only` (`.github/workflows/single-slot-final.yml`, git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, raw SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`) → routes via `diagnostic` job to `.github/workflows/central-extension-attested.yml` (`c5dbf3c18e7f3bb66862b216b878dd3be5a3d5b627c27de29217f18c983a07dc`)
- **Ref**: `refs/heads/candidate/final-296-v1`
- **`workflow_dispatch` inputs**:
  - `expected_commit`: 40-char SHA of `pgextwin/private-prep` `candidate/final-296-v1` after `#930` sync (staging ref `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`)
  - `slot`: `plpgsql_check|18`
  - `mode`: `build_compare`
  - `allow_pinned_get`: `true`
  - `sdk_preflight`: fresh `<900s` capsule from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
  - `private_input_envelope`: packed frame + genuine approval from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
- **Pinned Source / SDK / Wheels**:
  - Upstream: `okbob/plpgsql_check` `v2.12.1` (`12c9e748218eac6c04a5dd57b4a6974826fbbf6d`)
  - SDK: `sdk:18` (`18.7`, `389514203` bytes, `22285` entries, SHA-256 `c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347`)
  - Tool wheels (explicit approval required): `meson-1.8.3-py3-none-any.whl` (`ef02b806...`), `ninja-1.11.1.4-py3-none-win_amd64.whl` (`4617b3c1...`)

## Expected Receipt & Failure Triage

- **Artifacts (`#926`)**: sole `readback.json` artifact + separate `unsigned-inner.zip` artifact (7 members).
- **Readback identity**: `schema = pgextwin.final-private-build-readback/v1`, `slot = plpgsql_check|18`, `mode = BUILD_COMPARE`, `scope = build-final-plpgsql-check-pg18-7-private-compare-v1`, `attempt = 1`, `formalBindingCount = 0`, `result.status = BUILD_COMPLETE_UNSIGNED_DIAGNOSTIC_ONLY`, `actualPlpgsqlCheckDiagnosticMetadataComparison.status = MATCH_PLPGSQL_DISPLAY_AND_FIXED_NOTICE_DIAGNOSTIC_ONLY`.
- **`stage.*` projection (`#929`)**: `effectiveRecipeSha256 = 7d1e3df4d5ebe8e02a96871ed572cad34d516ac61882bf69d74c17da67018993` + all 11 unconditional `project_build_compare_stage` fields; `curlSourceReceiptSha256` omitted (`http`-only).
- **Failure triage**: 6 failure classes documented in [`plpgsql-check-pg18-dispatch-input.json`](./plpgsql-check-pg18-dispatch-input.json).

## Offline Verification

```bash
python3 scripts/final-private-prep/test-plpgsql-check-pg18-candidate-930-ready.py
```
