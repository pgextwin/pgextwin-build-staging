# NOTICE 83-slot agy result receipt (operator-confirmed aggregate)

**Draft only. Do not merge, formally include, publish, sign, dispatch, contact upstream, acquire originals or restart #930.**

This is the new actual result supplied by Muse from agy at frozen candidate `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`. It extends [#1072](https://github.com/pgextwin/pgextwin-build-staging/pull/1072) without resubmitting its six direct determinations, #1068 input preparation or agy's generation. No private original ZIP, raw ledger, preflight, receipt or approval payload is included.

## Counts and evidence boundary

| Counter / scope | Before | After |
|---|---:|---:|
| Frozen assessment-result coverage received by this lane | 6/83 individually evidenced | **83/83 operator-reported component results (+77)** |
| #1072 individual same-run frozen-producer input determinations | 6/83 | **6/83, 77 remain unjoined** |
| Operator-reported actual SPDX generation / validation | Previously independently recorded 6/83 in #1070 | **83/83 / 83/83 (agy report)** |
| Formal NOTICE closure | 0/83 | **0/83 – FINAL_PRODUCER_HOLD** |
| Formal binding | 0/296 | 0/296 |

Muse relays that agy actually generated and validated SPDX for all 83 with Syft 1.54.1, ran unchanged #664, and observed `componentMatched=83/83`, delta **163/163**, non-delta **234/234** (397 total), and **332/332** negative-case passes. Formal producer closure remained `FINAL_PRODUCER_HOLD`; formal producer, effective recipe and license identity binding is a separate stage. This accepts the aggregate result for the component lane, not an inference that 77 more original `095ebfc6` same-run pairs were independently reviewed here. It also does not retroactively change the earlier #885 derived-component evidence into original production proof.

The five explicitly reported orafce 4.17.3 reruns already appear in #1072, all successful: 51967141901, 51967366272, 51967600329, 51967780115, 51968000236. Their individual evidence remains credited once only. #1064's 4.17.3/4.17.4 scope decision and #878's prior wheel-payload observation gap remain distinct; this result does not adopt 4.17.4 or backfill the old missing digests.

### Received public-safe ledger identities

| Existing agy file | Reported bytes | Reported SHA-256 |
|---|---:|---|
| `final-83-roster.json` | 51836 | `5d9169301c888cca859904a2dc937271689cf51cdf2bcfff4d61f0a045859a6a` |
| `spdx-sha256-manifest.json` | 52688 | `144280241ad728e932e8e3640cbc3bfcf9f2989315b564f3b8305a2a2f8ba65c` |
| `closure-83-summary.json` | 9998 | `0d8b3968dac2740bec7d47d6dc94a1ec42c484602cc9f4c54c7dc1c64a7379de` |
| `closure-83-slots.json` | 227066 | `5bb969c22d2f6603b805f253b20d96a1162b19aafb547ca2f8a9d641fe051593` |

These are Muse-supplied file identities; the raw files were not supplied to this lane and have not been independently rehashed here. They are retained as the locator for the actual work, not substituted for per-slot producer provenance.

## Remaining individual direct determinations (77/83)

Exactly the #1072 undetermined slots remain unjoined at the same-run producer layer: pg_cron PG15/17/18/19 (4), pg_hint_plan PG17–19 (3), and PG15–19 of h3, http, hypopg, odbc_fdw, pg_show_plans, pg_squeeze, pg_stat_monitor, pg_tle, pglogical, pgmq, pgq, pldebugger, roaringbitmap, set_user (70). No new Run or artifact ID was supplied for those 77; do not substitute the old candidate's equivalent slot. Exact existing ledger fields required to reconcile them are listed in `receipt.json`. The operator can retain all byte-bearing originals privately and supply only the public-safe per-slot linkage/result projection; never publish any raw original or approval.

10/10 static consistency assertions passed in this lane: distinct ledger identities and valid digest/size spelling, frozen head match, five already-credited Run IDs, exact 83 distinct baseline slots, aggregate counts, 397 members, coverage and zero-formal accounting. These are not a rerun of agy's 332 tests or a rehash of the four private ledgers. No verifier, acceptance requirement, workflow, candidate HEAD, #930 or previously completed task changed.
