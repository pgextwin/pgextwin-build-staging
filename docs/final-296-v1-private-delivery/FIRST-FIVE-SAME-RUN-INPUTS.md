# Fixed first-five same-Run input route — private diagnostic only

This draft extends the already implemented seq1 route, without changing #592 order, output acceptance, formal gates, or later slots. Existing diagnostic source recipes, exact patch locks, SDK pins, and license mapping remain unchanged. No GET, CI, actual approval creation, formal collection, or publication was performed. This semantic integration is a nine-file delta stacked on #697, preserving its separate exact Q3C build routes. Apply only after Muse has completed and reviewed the seq1 and five Q3C Runs on the preceding private HEAD. The independent raw-checkout correction remains separate. Recompute the existing static recipe table and bind each new approval to the actual candidate HEAD; never reuse seq1 approval or prior scope. Do not dispatch this public staging branch.

## Fixed rows and per-slot approval scopes
| seq | slot | scope | SDK exact pin | source | WinFlex |
|---|---|---|---|---|---|
| 1 | pg_tle\|17 | build-final-pg-tle-pg17-12-private-compare-v1 | 17.12-4 / a8cc32b7…0a08 | aws/pg_tle / 6340fd2e | pinned 2.5.24 |
| 2 | rum\|16 | build-final-rum-pg16-16-private-compare-v1 | 16.16-4 / 0e826c1a…dd96 | postgrespro/rum / d6664011 | none |
| 3 | pg_tle\|19 | build-final-pg-tle-pg19-0-private-compare-v1 | 19.0-4 / f46b3a4e…7e80 | aws/pg_tle / 6340fd2e | pinned 2.5.24 |
| 4 | rum\|19 | build-final-rum-pg19-0-private-compare-v1 | 19.0-4 / f46b3a4e…7e80 | postgrespro/rum / d6664011 | none |
| 5 | pg_tle\|15 | build-final-pg-tle-pg15-20-private-compare-v1 | 15.20-4 / 7a46d344…c911 | aws/pg_tle / 6340fd2e | pinned 2.5.24 |

All five are BUILD_COMPARE; no provider dependencies. Exact actual slot plan, SDK hash/size/member count and current private recipe/head still checked. Genuine separate approval per slot explicitly grants SDK and exact source Git fetch; WinFlex only for the three pg_tle slots and false for RUM. The existing seq1 approval authorizes seq1 only, not any subsequent Run. No raw WinFlex transfer or GET for RUM. Host-intake 9/9 remains prior observation; RUM envelope excludes its unused WinFlex receipt. Earlier positive PGPORT actual readback can be cited as prior observation, never same-Run runtime evidence. The five Q3C build slots retain #697's independent same-Run source/SDK authorization and Q3C control-lock route, not the first-five permission. Remaining slots retain the previous local-input path; this draft does not prepare their acquisition authority.

Source pins: `https://github.com/aws/pg_tle.git` commit `6340fd2ef19a806dc0f2588d6aec10a0a12f7e8b`; `https://github.com/postgrespro/rum.git` commit `d66640112d88572d21dc93ff873cafe3b11c9521`. Git fetch confined to the single pinned commit, no tag fallback, no credentials, raw Git blob/worktree bytes compare to the existing exact source lock. pg_tle source prior reference 17,592B SHA256 52a19726031f818f6743a230379e05dd5cd3bc7383aee2b7f2cfd7a395272fd7 (104 source members, six notice inputs); RUM prior reference 16,389B SHA256 c2f8dd514a4097568a9b313bc69a57a8ace1892a347e871b8e4ab9de2b1299b2 (143 source members and one license input). Private retained references supplied separately, never committed here. They are actual retained source facts, *not* actual Git checkouts.

## Muse actual input generation
Use existing `prepare-seq1-dispatch.py` with additional `--slot` option (default pg_tle|17 remains compatible). Each time, order is seq2 then seq3 then seq4 then seq5, wait for prior outcome and independent receipt review, one slot only. Use new actual HEAD, current real preflight counts including actual branch-total run count, exact same-head/workflow/slot count zero, no old approval.

Example RUM seq2:
```shell
python scripts/final-private-prep/prepare-seq1-dispatch.py frame --slot 'rum|16' --expected-commit <actual-head> --live-preflight <actual-live.json> --source-reference <rum-retained-source-reference.json> --sdk-receipt <sdk-16.json> --isolation-receipt <positive-PGPORT-readback.json> --out <fresh-private-input-dir>
```
No `--winflex-receipt` for RUM. For pg_tle seq3/5 add `--winflex-receipt <winflex.json>` and use pg_tle retained reference and matching sdk-19.json or sdk-15.json. RUM seq4 same RUM source ref + sdk-19.json. Host-intake artifact 17857825772 real per-SDK receipt bytes; existing actual prior positive PGPORT artifact 17858506165. The helper hashes exact raw files, computes per-slot notice input bytes, and generates a real pre-run frame only. Actual toolchain/transport remain unobserved until the Run. No new approval or dispatch.

Muse independently issues genuine approval as described in #691, replacing scope, slot, actual HEAD/frame SHA, actual fresh epoch and exact per-slot pins. For RUM:
- source_intake_mode: SAME_RUN_PINNED_RUM16_SOURCE or SAME_RUN_PINNED_RUM19_SOURCE
- allow_pinned_source_get=true, source_git_url=https://github.com/postgrespro/rum.git, source_commit=d66640112d88572d21dc93ff873cafe3b11c9521
- allow_pinned_winflex_get=false; omit WinFlex URL/SHA (or null).
For pg_tle19/15: source_intake_mode SAME_RUN_PINNED_PG_TLE19_SOURCE_AND_WINFLEX / SAME_RUN_PINNED_PG_TLE15_SOURCE_AND_WINFLEX; exact pg_tle source, true WinFlex grant and exact #691 URL+SHA. SDK approvals use the exact matching pin below:
```
15 https://get.enterprisedb.com/postgresql/postgresql-15.20-4-windows-x64-binaries.zip
   7a46d3448bc08273fad5006a66d3ec1d93ceaf3690ab6a2cf5a3b1de937ec911
16 https://get.enterprisedb.com/postgresql/postgresql-16.16-4-windows-x64-binaries.zip
   0e826c1a89861d42ebd2cbbb39a98a6ee500e5a4777851b28649351813a9dd96
19 https://get.enterprisedb.com/postgresql/postgresql-19.0-4-windows-x64-binaries.zip
   f46b3a4e94a932a3627e0ebc88935a13ed61cee9f6c476b6860635a76eb37e80
```
All existing genuine approval bindings, explicit positive scope, private-only output, no-other-GET/no-formal and 900s expiry unchanged. No authorization emitted by this draft.

```shell
python scripts/final-private-prep/prepare-seq1-dispatch.py pack --slot 'rum|16' --expected-commit <same actual-head> --inputs <fresh-private-input-dir> --approval <actual-genuine-approval.json> --output <fresh-private-dispatch-input.json>
```

Output inputs: exact expected_commit, slot, mode build_compare, allow_pinned_get=true for exact slot approvals, sdk_preflight `v1:<fixedScope>:<actualHEAD>:<genuineEpoch>:<genuineRawApprovalSHA>:<matchingSdkSHA>`, private_input_envelope of actual non-secret raw receipt/frame/approval bytes, six-input GitHub private event. RUM has six receipt/approval/frame files in envelope (source, notice, isolation, SDK, frame, approval); pg_tle seven including WinFlex receipt. Same payload bounds as #691. No source original/SDK/WinFlex archive, secret or unrelated credential embedded in workflow payload or artifact. The event file is read in the private Run, not printed or passed to shell. Candidate HEAD never contains its own approval bytes.

Muse only: `gh workflow run single-slot-final.yml --repo pgextwin/private-prep --ref candidate/final-296-v1 --json < <fresh-private-dispatch-input.json>`. No dot dispatch. Actual readiness remains conditional on current new HEAD/effective recipe, real raw receipts, real genuine current frame/approval, fresh live preflight and prior sequence review. No formal output.

## Existing actual acceptance evidence
In-memory execution of the existing actual candidate `apply-final-ten-exact.py:plan_final` against retained exact tar bytes, without writing source or executing Windows, passed four rows: RUM PG16 source143/21 hunks/4 postimages/53 expected untouched; RUM PG19 143/56/10/53 untouched; pg_tle PG19+15 each source104/56 hunks/5 postimages/12 expected untouched. SDK pin identities 4/4 checked only, not actual new GET. RUM PG19 retains exact primary +35 compatibility hunks. Existing RUM 15 TU/306 exports and pg_tle 7 TU/37 exports, WinFlex generated scanner only where declared, output/license checks unchanged. Driver now preserves the bounded adapter report for the five fixed build slots. Actual source checkout/SDK/WinFlex/compile/unsigned inner package and cleanup are not yet observed for seq2-5. Actual formal binding stays 0.

## Reconcile the Q3C control roster after this delta
The candidate-only Q3C roster keeps the same 35 paths; only the raw diagnostic driver hash is updated to the #700 driver bytes (`b0914e920ff0a9f5f0e8528dfc5b5b3c57f337eab479279feba787af093d1fee`). This historical candidate roster is not the reviewed live lock. After applying on the actual private candidate, recompute the static effective recipe table and use the existing `prepare-q3c-dispatch.py lock` against the final private HEAD if another Q3C Run is needed. Never rewrite an earlier Run's readback or approval. There is no change to Q3C source membership, GPL packaging, runtime acceptance, or formal authorization.
