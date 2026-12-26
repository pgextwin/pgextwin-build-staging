# PG15–18 bridge inputs and original artifact handoff

Muse · staging draft only · no execution authority

**True blockers stay 3/6 under #873 and #844.** HOLD-DATA-01, HOLD-LIVE-02 and HOLD-DATA-02 keep their prior technical closures. HOLD-OWN-01 remains with the owner, including timeseries Policy A. No formal binding, publication or dispatch.

| Open hold | Owner | One remaining deliverable |
|---|---|---|
| HOLD-IMPL-03 | dot, private candidate maintainer, with Muse verifying | A live candidate compatibility demonstration using one genuine bridge producer handoff. Preserve the #853 original combined archive and pass the corresponding original sole readback, package, approval, frame and receipts through unchanged #622 and connected #662. |
| HOLD-LIVE-01 | Muse, authorized bridge lane | One complete private #662 evidence set for 12 corrected producers and 12 matching witnesses. It includes fresh per-operation approvals, all bound originals, eight independently evidenced analyze/timeseries own ZIPs and four timeseries libpq and backend observations. |

The two deliverables can share the same qualifying producer. #844 still requires the owner's separate decision on the limited timeseries scope. The 14 prior bounded witnesses remain byte-specific. If the nine different NOTICE DLLs from #873 are selected, each needs a matching witness.

## Read the grouped pack

[The pins](pins.json) cover 24 operations in one serial plan. The first build references #938. The other **11 direct diagnostic producer inputs** raise coverage from 1/12 to 12/12 by that measure. There are zero new approvals, executable connected producer slots or connected edges. Formal bridge stays 0/28, formal combination 0/296. No NOTICE or ordinary slot is claimed here.

| Operation | PG order | Required prior material on the same major | Runtime edges |
|---|---|---|---:|
| pg_cron build | 16, 15, 17, 18 | Fixed source descriptor | — |
| pg_partman build | 16, 15, 17, 18 | Fixed source descriptor | — |
| pgfr_record build | 16, 15, 17, 18 | Cron producer and selected SDK | — |
| pgfr_record runtime | 16, 15, 17, 18 | Cron and record producers, selected SDK | 8 |
| pgfr_analyze runtime | 16, 15, 17, 18 | Cron and record, selected SDK, record witness, own package | 12 |
| timeseries runtime | 16, 15, 17, 18 | Cron and partman, own package, Policy A | 8 |

A record build and its follow-up use different scopes. Key each operation by slot **and mode**. Sequence 19 is pg_partman PG19 outside this graph. #856 and #877 already covered 21 and seven diagnostic edges. #881 consolidated them. #893’s checklist and #876’s historical approvals also remain credited there. This pack binds all four majors to the #930 and #956 pins, adds unsigned worksheets and checks the original split artifacts. The #956 WinFlex receipt is required on every path.

## Reproduce the inputs without dispatch

Use Python 3.10+ and new private scratch paths. Keep the reviewed inputs at the exact pinned revisions in #662 and #622, including #592 and #598. The candidate copies of the comparators are not all identical to those pins.

```sh
python3 -B "$ROOT930/scripts/final-private-prep/recompute-candidate-effective-recipes.py" --out "$TMP/public930.json"
python3 -B "$ROOT956/scripts/refresh-bridge-private-recipes.py" --private-base "$PRIVATE_BASE" --private-out "$TMP/private956.json"
python3 -B scripts/refresh-bridge-private-recipes.py --private-base "$PRIVATE_BASE" --private-out "$TMP/overlay.json"
python3 -B scripts/bridge-scoped-inputs.py verify --index-876 "$INDEX876" \
  --public-930 "$TMP/public930.json" --private-956 "$TMP/private956.json" --private-overlay "$TMP/overlay.json"
python3 -B scripts/bridge-scoped-inputs.py templates --out "$TMP/unsigned"
```

* Use #930 and #956 at the staging heads recorded in the index. Use #876's `docs/bridge-original-evidence-28/evidence.json`. The private base is `1717da22717ab975c63577262c63861d34a1b4c1`. The public ten-file recipe projection differs from both private 148-file projections. Each row records all three.
* For offline fixtures use a disposable copy of the private base. Overlay only `prepare-seq1-dispatch.py`, the three runtime entry points, `timeseries-runtime/probe.py` and `test-bridge-first-inputs.py` under `scripts/final-private-prep`. Pair these with `overlay.json` as `metadata/final-private-prep/effective-recipes.json`. All 35 private Q3C pins, 148 shared files and 296 recipes verified. The private driver remains unchanged. Any later pair rollover, candidate change or private integration requires recalculation before approval.
* The unsigned files contain two separate routes. Nulls are missing observations. Neither request is a ticket. Use the correct private program's existing `frame` and `pack` interfaces only under separate authorization. Every actual frame hash, branch count, head, fresh preflight, approval and capsule must come from that operation. Preserve the original files independently. A planned descriptor never becomes a checkout receipt by renaming it.

### Diagnostic route

Use the row's `program`, slot, actual private head and `diagnostic.framePathArguments` with the existing frame interface. For each build the original planned source reference comes from `bridge-first-inputs.py source-reference`. All 24 operations need the original host WinFlex receipt, even when no WinFlex GET is permitted. The SDK and isolation digests identify historical files to recheck. Verify queue zero, attempt one, actual prior counts, no prior same-head slot run for builds, and no prior same-head slot/mode run for a record follow-up. Approval and preflight ages must be within the existing −60 to 900 second interval.

Keep the #853 producer directory intact. Reuse its exact cron descriptor on record, the matching record output on record and analyze, and ordered cron/partman grants on timeseries. Review literal pair changes before any use. Stop on stale identities, unexpected permissions, an unverified SDK or any changed byte. The eight own-package requests explicitly include #847's private retention flag. Record uses its preceding producer package. A private runtime retention grant cannot supply independent producer evidence.

### Local-only connected route

The diagnostic workflow has six inputs, a used candidate ref, pinned GETs and planned or null fields. #592 requires the separately reviewed 15-input fleet workflow on a fresh scoped rehearsal ref, branch prior runs zero, local SDK and no GETs. Use the separate `localOnly` worksheet from independent observations. The recipe is deliberately unset until the actual execution tree is verified. Preserve all six original receipt files, the local SDK and its receipt. Use [the #956 receipt binder](../bridge-frame-receipts/README.md) before independent approval. Never transform an old frame or reissue a historical ticket.

```sh
python3 -B scripts/bridge-original-handoff.py --reviewer-662 "$R662" --reviewed-inputs "$REVIEWED" skeleton
python3 -B scripts/bridge-original-handoff.py --reviewer-662 "$R662" --reviewed-inputs "$REVIEWED" \
  pointers --files "$PRIVATE_INPUTS" --slot 'pgfr_record|16' --mode BOUNDED_RUNTIME_WITNESS
```

The skeleton shows the exact #662 file keys. Use absolute private paths. Omit absent entries for partial review. The pointer tool runs connected producer review first. Its output carries the verified provider tuples into a new unsigned worksheet. Record reuses its exact reviewed producer. For analyze and timeseries also supply `--reviewed-own` with `slot_key` and the separately reviewed `actual_inner_sha256`, `actual_install_roster_sha256`, `actual_producer_readback_sha256` and `true_producer_approval_rehash`. Independent ordinary producer review remains essential. Confirm preservation separately. Never infer it from matching hashes.

## Three original uploads

```sh
python3 -B scripts/bridge-original-handoff.py --reviewer-662 "$R662" --reviewed-inputs "$REVIEWED" \
  triplet --artifacts "$RUN_ARTIFACT_METADATA" --combined "$ORIGINAL853/outer.zip" \
  --readback "$SOLE_ZIP" --package "$PACKAGE_UPLOAD_ZIP" \
  --original-853 "$ORIGINAL853" --rollover-853 "$ROLLOVER853"
```

Use the original Actions artifact metadata for the one Run. The #853 tool is `scripts/final-private-prep/prepare-bridge-producer-rollover.py` at `3474c68b0593f0edade56a4481bb5d2fd60068d4`. The two optional #853 flags together check the exact combined locator, original dispatch and independent approval hash. Without them the command checks layout only. The combined pair remains original. #622 and #662 take the **sole** readback upload and its own observation ID, plus the raw unsigned package member, never a re-created ZIP. Retain the package upload and compare both members against the combined pair. An absent package on record runtime is expected. Use the original record producer package there.

[Five actual plpgsql_check triplets](layout-only.json) matched on all 15 archive digests and both member bytes per Run. This confirms the live upload layout only. There is no qualifying bridge producer demonstration.

## Runtime changes and tests

* #598 compares `stage.installedMembers` to the consumer's own ZIP. The original 12 readbacks have combined counts 12, 14 and 125 instead of 2, 2 and 11. Project only the verified own members while retaining the full before and after maps for #662. The worker, before and after must still agree.
* The separate timeseries postmaster observation remains intact. Measure the actual backend, token, creation ticks, path and loaded cron DLL around the existing post-suite API query. This witness describes that session only. Preserve #842's actual libpq projection and the single basic_usage case. No claim about the regression process or a loaded partman worker.
* The last roster test edit at `0a21faa` ended at pg_bigm. `7877238` added five plpgsql_check slots. `f1d828e` added 61 NOTICE routes including pg_cron PG19. Keep all 37 original slots in order, check the two independent helper rosters and require 103 distinct entries. PG19 must still fail the bridge route, resolve to NOTICE in the dispatcher, and PG20 must fail. No validator changed.

```sh
python3 -B scripts/test-bridge-scoped-inputs.py --private-overlay "$OVERLAY" --dispatch-root "$HISTORY" \
  --index-876 "$INDEX876" --winflex-receipt "$HOST/winflex.json" --scratch "$TMP" \
  --reviewer-662 "$R662" --reviewed-inputs "$REVIEWED" --rollover-853 "$ROLLOVER853"
python3 -B scripts/test-bridge-original-handoff.py --reviewer-662 "$R662" --reviewed-inputs "$REVIEWED" \
  --receipts "$HOST" --retained-dir "$RETAINED" --scratch "$TMP"
```

Use the four `sdk-<major>.json` receipts and `winflex.json` from host Run 51808551945. The retained directory uses the 12 original baseline artifact IDs as ZIP filenames. The first suite uses #876 historical receipt directories, a fixture head and temporary synthetic tickets. All 24 frame and pack paths passed. All 24 unsigned requests failed. Twelve synthetic #853 joins passed and 36 tampering cases failed.

The second suite uses synthetic observations and temporary carriers with unchanged #592/#622/#598/#662. All 28 fixture edges were reviewable. Restoring combined stage maps gave zero. Omitting the timeseries backend gave 20. No real Windows execution or positive local-only production run occurred.

The actual #839 replay matched 24/24 original archives, dispatches and independent approval hashes. #853 found both preflight fields missing on 12/12 producers. The #662 connected replay with 12 producers, four record consumers and four exact SDK receipts returned exit 2, all 28 held. #635 verified 64/64 linked checks and 28 static holds on the #814 projection. #664's 40 targeted checks preserved the four old cron sidecars. None of these changes affects the separate NOTICE verdict.

### Roster test from staging

The candidate test expects a materialized `build/` tree. Bare staging keeps the cron license and three record inputs only under `extensions/`, so a direct run there stops at `BRIDGE_REGULAR_FILE` after the roster check. All four existing public files have the exact candidate digests. This scratch-only arrangement passed 29/29 + 31/31 with the same test and retained archives, independently of the private overlay.

```sh
T=$(mktemp -d "$TMP/roster.XXXXXXXX")
cp -R build scripts metadata .github "$T/"
cp extensions/pg_cron/licenses/LICENSE "$T/build/extensions/pg_cron/licenses/"
mkdir -p "$T/build/extensions/pgfr_record/licenses"
cp extensions/pgfr_record/extension.json "$T/build/extensions/pgfr_record/"
cp extensions/pgfr_record/licenses/LICENSE extensions/pgfr_record/licenses/NOTICE "$T/build/extensions/pgfr_record/licenses/"
python3 -B "$T/scripts/final-private-prep/test-bridge-first-inputs.py" \
  --retained-cron-outer "$RETAINED/17407928591.zip" --retained-cron15-outer "$RETAINED/17408536155.zip" \
  --retained-cron17-outer "$RETAINED/17407954272.zip" --retained-cron18-outer "$RETAINED/17407849646.zip"
```
