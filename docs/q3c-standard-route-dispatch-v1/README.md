# Q3C 2.0.6 Standard-Route Control Closure (6/6) & PG15–19 Direct Dispatch Inputs

**Private delivery overlay only — NO DISPATCH / NO MERGE / NO FORMAL COLLECTION / NO PUBLISH / NO SIGN.**
Stacked on PR `#691` (`rehearsal/final-296-seq1-same-run-input-v1`, `91cc54419c0140fe4a3697f381a859a65dbd9997`), zero edits to `build/`, `.github/workflows/`, or dot/Gemini lanes.

## 1. Exact Root Cause: Why Standard Route Control Remained 5/6 (HOLD)

1. **Historical HOLD in PR `#582` / `#600` / `#602` / `#640` / `#667`**:
   - Both standard workflows (`.github/workflows/build-extension.yml` and `.github/workflows/central-extension-attested.yml`) were physically absent on `pgextwin-build-staging` `main`, while `build/scripts/q3c-corresponding-source-v3.py` enforces `ROUTES <= correspondingBuildFiles` and forbids `fleet-rehearsal.yml`.
2. **Remaining 3 Concrete Execution Gaps on `pgextwin/private-prep` `candidate/final-296-v1` (`09ccfe92e7f6f8f4ff773a91182fb5d1b0da4294`)**:
   - Even after PR `#680` created both standard workflow files (`aa657d2b...` / `82432d6c...`) and wired `build/scripts/invoke-final-private-diagnostic.ps1` with all 5 `PGEXTWIN_Q3C_*` env vars + `q3c-source-byte-join.py post-finalize`:
     1. `scripts/final-private-prep/single-slot-final.py` only looked up `args.slot` in `slot-plan.json` `actions[]` (45 priority rows), immediately rejecting all 5 `q3c|15..19` slots (which live in `otherSlots[]`) with `EXACT_ONE_REVIEWED_PRIORITY_SLOT`.
     2. `single-slot-final.py` only implemented `private_input_envelope` + same-Run pinned Git checkout for `seq1` (`pg_tle|17`); for `q3c|15..19` it fell back to a non-existent local runner directory (`%RUNNER_TEMP%/pgextwin-private-inputs`).
     3. `metadata/final-private-prep/q3c-control-roster-candidate.json` had 1/35 drifted SHA-256 (`scripts/invoke-final-private-diagnostic.ps1` changed from `7f5bbd44...` to `84f9f602fed32c8171f534b4618e801eb203d6416e215ef2dc705eb2bb7fc537` when PR `#691` was applied) and no local helper existed to bind live 35 `buildFilesSHA256` + `candidateSourceHead` into `q3c-control-lock.json` (`pgextwin.q3c-reviewed-control-lock/v1`) and pack `private_input_envelope`.

## 2. What This Delta Closes (Control 5/6 -> 6/6)

- `scripts/final-private-prep/q3c-same-run-intake.py`: Same-Run pinned Git checkout (`segasai/q3c` `36a237667878cb8e8ece5fe98cc0d703cb056a28`, 69/69 raw + git-blob verified), `q3c-control-lock.json` 35/35 live verification, 2-file `NOTICE`/`COPYING` roster check, and 7-file bounded `private_input_envelope` transport (no WinFlex/curl/pg-core GET).
- `scripts/final-private-prep/single-slot-final.py`: Resolves `q3c|15..19` from `slot-plan.json` `otherSlots[]` + `host-original-lock.json` without mutating `slot-plan.json`, runs the existing `build/scripts/invoke-final-private-diagnostic.ps1` driver, preserves GPL §3(a) `SOURCES/q3c-2.0.6-corresponding-source.zip` + same-build 3-way DLL byte join (`q3c-source-byte-join.py post-finalize`), and leaves `seq1` (`15/15`) and all 45 priority rows unchanged.
- `scripts/final-private-prep/prepare-q3c-dispatch.py`: Muse local `lock` / `frame` (`--slot` or `--all-slots`) / `pack` (`--slot` or `--all-slots`) helper.
- `metadata/final-private-prep/q3c-control-roster-candidate.json`: Resynced 35/35 against `private-prep` `candidate/final-296-v1` (`09ccfe92e7`).
- `scripts/final-private-prep/test-q3c-same-run.py`: Local-only synthetic regression suite across all 5 PG versions + negative fail-closed tests.

## 3. Direct Dispatch Inputs for All 5 Q3C Slots (PG15–19)

Workflow: `pgextwin/private-prep` `.github/workflows/single-slot-final.yml` (`ref: candidate/final-296-v1`)
- **`expected_commit` policy**: Exact 40-char SHA of `pgextwin/private-prep` `candidate/final-296-v1` **after** Muse applies this PR delta (`scripts/final-private-prep/{q3c-same-run-intake.py,single-slot-final.py,prepare-q3c-dispatch.py,test-q3c-same-run.py}` and `metadata/final-private-prep/q3c-control-roster-candidate.json`) and recomputes `metadata/final-private-prep/effective-recipes.json`.
- **`allow_pinned_get`**: `true` (bounded strictly to same-Run pinned EDB SDK `sdk:{15..19}` + pinned `segasai/q3c` commit `36a237667878cb8e8ece5fe98cc0d703cb056a28`; no WinFlex/pg-core/curl).
- **`sdk_preflight`**: **Required** (fresh ≤ 900s capsule per slot): `v1:<scope>:<ACTUAL_HEAD>:<EPOCH>:<APPROVAL_SHA256>:<SDK_SHA256>`.
- **`private_input_envelope`**: **Required** (7 base64 JSON files: `approval.json`, `private-frame.json`, `q3c-control-lock.json`, `receipts/{isolation,notice,sdk,source}.json`; ~23 KiB, well under 48,000-char limit).

| Slot | PG | `mode` | `allow_pinned_get` | `sdk_preflight` Capsule Template | Prior `host-intake-9` Receipt (`51808551945`) |
|---|---|---|---|---|---|
| `q3c\|15` | 15.20 | `build_compare` | `true` | `v1:build-final-q3c-pg15-20-private-compare-v1:<HEAD>:<EPOCH>:<APPR_SHA>:7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911` | `sdk-15.json` |
| `q3c\|16` | 16.16 | `build_compare` | `true` | `v1:build-final-q3c-pg16-16-private-compare-v1:<HEAD>:<EPOCH>:<APPR_SHA>:0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96` | `sdk-16.json` |
| `q3c\|17` | 17.12 | `build_compare` | `true` | `v1:build-final-q3c-pg17-12-private-compare-v1:<HEAD>:<EPOCH>:<APPR_SHA>:a8cc32b7b87f849fe02f53a07a08f5f3fea1941bd607d347f1454e0502806a08` | `sdk-17.json` |
| `q3c\|18` | 18.7 | `build_compare` | `true` | `v1:build-final-q3c-pg18-7-private-compare-v1:<HEAD>:<EPOCH>:<APPR_SHA>:c9bf7cec5fc3943bd89a3212db22d23394b1b14fa021432395bd1cbd05e77347` | `sdk-18.json` |
| `q3c\|19` | 19.0 | `build_compare` | `true` | `v1:build-final-q3c-pg19-0-private-compare-v1:<HEAD>:<EPOCH>:<APPR_SHA>:f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80` | `sdk-19.json` |

## 4. Muse Execution Steps (After Applying Delta to `private-prep`)

```bash
# 1. Build one control lock for the new private-prep HEAD (shared across PG15-19)
python3 scripts/final-private-prep/prepare-q3c-dispatch.py lock \
  --expected-commit <NEW_PRIVATE_HEAD> \
  --modification-date 2026-12-25 \
  --out /tmp/q3c-work/q3c-control-lock.json

# 2. Build all 5 frames (using Run 51808551945 sdk-15..19.json & Run 51810712634 PGPORT receipt)
python3 scripts/final-private-prep/prepare-q3c-dispatch.py frame \
  --all-slots \
  --expected-commit <NEW_PRIVATE_HEAD> \
  --control-lock /tmp/q3c-work/q3c-control-lock.json \
  --live-preflight-dir /tmp/q3c-work/preflights \
  --sdk-receipts-dir /tmp/host-intake-9-receipts-51808551945-a1 \
  --isolation-receipt /tmp/pgport-live-receipt-51810712634-a1/pgport-live-receipt.json \
  --out /tmp/q3c-work/inputs

# 3. Muse issues genuine per-slot approval JSONs (source_intake_mode=SAME_RUN_PINNED_Q3C_SOURCE_AND_SDK)
#    and packs all 5 dispatch payloads within 900s:
python3 scripts/final-private-prep/prepare-q3c-dispatch.py pack \
  --all-slots \
  --expected-commit <NEW_PRIVATE_HEAD> \
  --inputs-dir /tmp/q3c-work/inputs \
  --approvals-dir /tmp/q3c-work/approvals \
  --output-dir /tmp/q3c-work/dispatches

# 4. Muse dispatches sequentially (concurrency group final-296-private-diagnostic, attempt=1):
for m in 15 16 17 18 19; do
  gh workflow run single-slot-final.yml \
    --repo pgextwin/private-prep --ref candidate/final-296-v1 \
    --json < "/tmp/q3c-work/dispatches/q3c-${m}.dispatch.json"
done
```

## 5. Remaining Separate Scope (Not Blocking `build_compare` 5/5)

- Muse transfer/apply of this delta onto `pgextwin/private-prep` `candidate/final-296-v1`, `effective-recipes.json` recomputation, genuine per-slot approvals, and 5 sequential dispatches.
- `mode=runtime_witness` remains separate/HOLD (`HOLD_ACTUAL_ISOLATED_RUNTIME_WITNESS_DRIVER_UNAVAILABLE`) until the isolated runtime witness driver is supplied (diagnostic sky-regression PG15–19 already 5/5 passed).
- Formal `release-attested` path (`build/scripts/invoke-central-build.ps1`, private-only file not invoked by `single-slot-final.yml`) still needs the matching Q3C adapter-env + post-finalize hook before any future formal release.
