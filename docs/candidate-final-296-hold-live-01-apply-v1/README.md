# Candidate `candidate/final-296-v1` Apply for `#842 + #847 + #850 + #926 + #929` (Draft Only — DO NOT MERGE)

**NO DISPATCH · OPEN DRAFT ONLY · NEVER MERGE · formalBindingCount = 0**

## Scope

Applies the reviewed semantic stack **`#842 + #847 + #850 + #926 + #929`** onto **`candidate/final-296-v1`** (`3662a4af803b123688d6f912ff0ecb05a8547584`) as a single conflict-free draft PR, and proves offline that:

1. **Effective-recipe recalculation (`scripts/final-private-prep/recompute-candidate-effective-recipes.py`)**:
   - Deterministically hashes the 10 shared candidate workflow/driver/metadata/script files into `common_candidate_files_sha256` and recomputes all **296** `effective_recipe_sha256` entries from `metadata/final-private-prep/effective-recipes-delivery-index.json` while verifying every staged `build/<recipe_path>` byte-for-byte (`0` mismatches) and `metadata/final-private-prep/q3c-control-roster-candidate.json` (`build/scripts/invoke-final-private-diagnostic.ps1` exact SHA-256 `d1522df813dbce6686108e2b351a3dbe6bc58f704c52b1e6fffa7cd1cfe2e243`).
   - `scripts/final-private-prep/single-slot-final.py::recipe_row` accepts the recomputed `effective-recipes.json` for `pg_cron|16` and rejects stale base digests.
2. **`pg_cron|16` `BUILD_COMPARE` projection & wiring on candidate**:
   - `project_build_compare_stage(result, m, row)` projects all **12** unchanged `#622`-required `stage.*` fields (`candidateSourceHead`, `extensionUpstreamCommit`, `sourceReceiptSha256`, `toolchainReceiptSha256`, `noticeInputRosterSha256`, `sdkIntakeReceiptSha256`, `reviewedWorkflowRawSha256`, `transportReceiptSha256`, `isolationPreflightSha256`, `winflexHostIntakeReceiptSha256`, `providerInputs`, `curlSourceReceiptSha256` (for `http`)) bound to the recomputed `effectiveRecipeSha256`.
   - `installedMemberCount` is wired across all 6 comparison branches of `single-slot-final.py`.
   - Sole `readback.json` artifact and separate `unsigned-inner.zip` artifact upload (`#926`) remain intact on both attested workflows without breaking `#850` AST preflight extraction.
3. **Zero formal action**: `actualRuntimeRecipeBindings = 0`, `formalBindingCount = 0`; no formal inclusion, publication, signing, merging, or `workflow_dispatch`.

## Added Candidate-Apply Files

- `scripts/final-private-prep/recompute-candidate-effective-recipes.py` — offline 296-slot effective-recipe recalculation and Q3C control-roster verifier.
- `scripts/final-private-prep/test-candidate-final-296-hold-live-01-apply.py` — offline candidate integration proof (12 core assertions + 2 unchanged `#622` reviewer assertions).
- `docs/candidate-final-296-hold-live-01-apply-v1/README.md` — this summary.

## Offline Verification Commands

```bash
python3 scripts/final-private-prep/recompute-candidate-effective-recipes.py
python3 scripts/final-private-prep/test-candidate-final-296-hold-live-01-apply.py --reviewer-622 <path-to-unchanged-622-reviewer>
python3 scripts/final-private-prep/test-hold-live-01-first-slot-622-stage-wire.py --reviewer-622 <path-to-unchanged-622-reviewer>
python3 scripts/final-private-prep/test-sole-bounded-readback-artifact-wire.py
python3 scripts/final-private-prep/test-producer-preflight-wire.py
python3 scripts/final-private-prep/test-same-run-own-package-artifact.py --reviewer-662 <path-to-unchanged-662-reviewer>
python3 scripts/final-private-prep/test-first-five-same-run.py
```

## Remaining External Conditions (Outside This Draft PR)

- Owner/Muse sync of this candidate delta onto private `pgextwin/private-prep` (`candidate/final-296-v1`) and materialization of `metadata/final-private-prep/effective-recipes.json` against the resulting private HEAD.
- Fresh live preflight (`< 900s`, `active_or_queued_runs == 0`, `same_head_workflow_slot_prior_runs == 0`) and genuine per-slot approval for `pg_cron|16` before manual `workflow_dispatch`.
