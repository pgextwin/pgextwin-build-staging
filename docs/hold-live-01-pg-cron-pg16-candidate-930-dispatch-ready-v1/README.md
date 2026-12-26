# `HOLD-LIVE-01` First-Slot (`pg_cron|16`) Direct Dispatch-Ready Input on `#930` (`candidate/final-296-v1`) — Draft Only

**NO DISPATCH · OPEN DRAFT ONLY · NEVER MERGE · formalBindingCount = 0**

## Scope (True Blocker Resolvable `4/6` → `HOLD-LIVE-01`)

Finalizes the direct dispatch-ready input pack for **`HOLD-LIVE-01`**'s first central-provider slot **`pg_cron|16`** (`sequence = 11`, `mode = build_compare`, `planned_scope = build-final-pg-cron-pg16-16-private-compare-v1`), anchored to **PR `#930`** (`rehearsal/candidate-final-296-hold-live-01-apply-v1`, HEAD `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`, base `candidate/final-296-v1`), which applies `#842 + #847 + #850 + #926 + #929`.

## Dispatch Target & Inputs (`pg_cron|16`)

- **Repository**: `pgextwin/private-prep`
- **Workflow**: `Private single-slot final diagnostic only` (`.github/workflows/single-slot-final.yml`, git blob `b21d1e412b2610c6b955525b10fd0386bb34e233`, raw SHA-256 `15bf611aa9685675744a9d917e01ae15600467715fb15a748c0889ef2a48000a`) → routes via `diagnostic` job to `.github/workflows/central-extension-attested.yml` (`c5dbf3c18e7f3bb66862b216b878dd3be5a3d5b627c27de29217f18c983a07dc`, `#926` sole `readback.json` + separate `unsigned-inner.zip`)
- **Ref**: `refs/heads/candidate/final-296-v1`
- **`workflow_dispatch` inputs**:
  - `expected_commit`: 40-char SHA of `pgextwin/private-prep` `candidate/final-296-v1` after `#930` sync (staging ref `98b2e6a9a3823ce136765a99dd03ec967a0fff8e`)
  - `slot`: `pg_cron|16`
  - `mode`: `build_compare`
  - `allow_pinned_get`: `true`
  - `sdk_preflight`: fresh `<900s` capsule from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
  - `private_input_envelope`: packed frame + genuine approval from `prepare-seq1-dispatch.py pack` (operator-supplied, never fabricated)
- **Pinned Recipe / Source / SDK**:
  - `common_candidate_files_sha256`: `253c15f676daa1eb54d884e13d806983a1a231422ee8543219b34d58a29d49ac`
  - `effective_recipe_sha256` (`#930` recomputed): `e1dfcb6c4727d92beb8da7f282718b66d7a86f64e3b6674867f4772c7aca8003` (base static: `c7042022...`)
  - Upstream: `citusdata/pg_cron` `v1.6.8` (`5cedfa472ccc83567aa23ec645925ed8489a7797`), `needsWinflex = false`
  - SDK: `sdk:16` (`16.16`, `378074150` bytes, `21980` entries, SHA-256 `0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96`)

## Expected Receipt & Failure Triage

- **Artifacts (`#926`)**: sole `readback.json` + separate `unsigned-inner.zip` (satisfies unchanged `#622` `scripts/review-final-private-build-output.py`).
- **Stage & Preflight (`#850` + `#929`)**: `stage.effectiveRecipeSha256 = e1dfcb6c...`, `stage.installedMemberCount = 10`, `stage.preflight.guardObservedEpoch` + `stage.preflight.sdkPreflight`, and all 11 unconditional `project_build_compare_stage` fields (`curlSourceReceiptSha256` omitted for non-`http`).
- **Failure triage**: 6 failure classes documented in [`hold-live-01-pg-cron-pg16-dispatch-input.json`](./hold-live-01-pg-cron-pg16-dispatch-input.json).

## Offline Verification

```bash
python3 scripts/final-private-prep/test-hold-live-01-pg-cron-pg16-candidate-930-ready.py --reviewer-622 <path-to-unchanged-622-reviewer>
```
