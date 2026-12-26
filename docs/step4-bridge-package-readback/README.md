# Step 4 · Consumer package readback for the 296-slot candidate

**20/20 central edges now have a diagnostic consumer package SHA (4/20 in [#811](https://github.com/pgextwin/pgextwin-build-staging/pull/811) at `3df800f6`).** The 16 additions are the two provider edges per analyze and timeseries slot across PG15–18. Eight same-run package receipts supply those hashes. The four record ZIPs were independently rehashed. The eight additional packages were deleted by their jobs, so their hashes come from receipts.

This closes **28/28 runtime evidence reconciliations** on the same edge set already reported ready by #811. Count each edge once. No further witness dispatch is indicated. Final closure remains **0/28**, formal inclusion **0/296**. No workflow changes, dispatch, merge, signing or release.

## Apply the evidence locally

[actual-by-key.json](actual-by-key.json) supplies 96 measured fields for a disposable copy of the [#603 ledger](https://github.com/pgextwin/pgextwin-build-staging/blob/a18617601e8c1fef3e94ab1bee3d016d5b37b185/docs/priority-bridge-closure-cross-audit-v1/dependency-edges-28.json). Use exact keys, since #714 and #603 order the rows differently. The receipt strings use a filename followed by `#` and a literal JSON Pointer relative to this directory. Keep [receipts.json](receipts.json) and [install-maps.json](install-maps.json) with the update. Leave the original #603 bytes intact for #662.

Run from this directory with Bash and jq. Only public metadata is read.

```bash
set -eu
work=$(mktemp -d)
repo=pgextwin/pgextwin-build-staging
base=a18617601e8c1fef3e94ab1bee3d016d5b37b185
file=docs/priority-bridge-closure-cross-audit-v1/dependency-edges-28.json
~/.local/bin/gh api -H 'Accept: application/vnd.github.raw+json' \
  "repos/$repo/contents/$file?ref=$base" > "$work/original.json"
echo "3558ee6449de7fe6f1e051fb21749c9e65f2de9d48127014e6eea5112be0dc8c  $work/original.json" | sha256sum -c -
jq --slurpfile delta actual-by-key.json '.rows |= map(.actual += $delta[0][.key])' \
  "$work/original.json" > "$work/pr603_dependency-edges-28.json"
echo "$work/pr603_dependency-edges-28.json"
```

For #635 use that output in a scratch copy of its ten inputs. The other nine are unchanged (#603 crosscheck and summary plus #617, #618, #620, #626, #628, #629 and #632). Tested with [the unchanged script](https://github.com/pgextwin/pgextwin-build-staging/blob/9963087b9a037fbed20fe58fdb712f3711d90c45/scripts/validate-dependency-supply-28-closure.py) and `--inputs-dir` on both copies. The script checks field presence and shape. The byte comparisons below were performed separately.

| #635 result | Original #603 | With measured fields |
|---|---:|---:|
| Edges missing data | 28 | 0 |
| Edges missing live checks | 28 | 0 |
| Owner decision / implementation holds | 28 / 28 | 28 / 28 |
| Static or graph deficiencies | 0 | 0 |
| Final closures | 0 | 0 |

## Evidence by edge

`closed-with-evidence` means the dependency matched the same-major consumer's observed runtime within the scope described below. The final gate stays on HOLD for every row. Edge numbers follow #714. Source and runtime cells show Run / artifact IDs. Each Run succeeded on attempt 1. Full HEADs, archive sizes and digests, receipt digests and expiry times are in [receipts.json](receipts.json).

| # | PG | Dependency → consumer | Source Run / artifact | Runtime Run / artifact | Members | Diagnostic status |
|---:|---:|---|---|---|---:|---|
| 1 | 16 | pg_cron → pgfr_record | 51828331539 / 17865103136 | 51837430921 / 17868482109 | 10 | closed-with-evidence |
| 2 | 16 | SDK selection → pgfr_record | 51808551945 / 17857825772 | 51837430921 / 17868482109 | 14 | closed-with-evidence |
| 3 | 15 | pg_cron → pgfr_record | 51829857526 / 17865446994 | 51856801976 / 17875928579 | 10 | closed-with-evidence |
| 4 | 15 | SDK selection → pgfr_record | 51808551945 / 17857825772 | 51856801976 / 17875928579 | 14 | closed-with-evidence |
| 5 | 17 | pg_cron → pgfr_record | 51830025571 / 17865559094 | 51857220610 / 17875943776 | 10 | closed-with-evidence |
| 6 | 17 | SDK selection → pgfr_record | 51808551945 / 17857825772 | 51857220610 / 17875943776 | 15 | closed-with-evidence |
| 7 | 18 | pg_cron → pgfr_record | 51830167802 / 17865402497 | 51857657129 / 17876766907 | 10 | closed-with-evidence |
| 8 | 18 | SDK selection → pgfr_record | 51808551945 / 17857825772 | 51857657129 / 17876766907 | 16 | closed-with-evidence |
| 9 | 16 | pg_cron → pgfr_analyze | 51828331539 / 17865103136 | 51860748366 / 17877169994 | 10 | closed-with-evidence |
| 10 | 16 | pgfr_record → pgfr_analyze | 51833359719 / 17866293131 | 51860748366 / 17877169994 | 2 | closed-with-evidence |
| 11 | 16 | SDK selection → pgfr_analyze | 51808551945 / 17857825772 | 51860748366 / 17877169994 | 14 | closed-with-evidence |
| 12 | 15 | pg_cron → pgfr_analyze | 51829857526 / 17865446994 | 51861408672 / 17878041366 | 10 | closed-with-evidence |
| 13 | 15 | pgfr_record → pgfr_analyze | 51838378830 / 17868552692 | 51861408672 / 17878041366 | 2 | closed-with-evidence |
| 14 | 15 | SDK selection → pgfr_analyze | 51808551945 / 17857825772 | 51861408672 / 17878041366 | 14 | closed-with-evidence |
| 15 | 17 | pg_cron → pgfr_analyze | 51830025571 / 17865559094 | 51862163796 / 17878237435 | 10 | closed-with-evidence |
| 16 | 17 | pgfr_record → pgfr_analyze | 51838515081 / 17869265762 | 51862163796 / 17878237435 | 2 | closed-with-evidence |
| 17 | 17 | SDK selection → pgfr_analyze | 51808551945 / 17857825772 | 51862163796 / 17878237435 | 15 | closed-with-evidence |
| 18 | 18 | pg_cron → pgfr_analyze | 51830167802 / 17865402497 | 51862692381 / 17877324580 | 10 | closed-with-evidence |
| 19 | 18 | pgfr_record → pgfr_analyze | 51838644022 / 17869172804 | 51862692381 / 17877324580 | 2 | closed-with-evidence |
| 20 | 18 | SDK selection → pgfr_analyze | 51808551945 / 17857825772 | 51862692381 / 17877324580 | 16 | closed-with-evidence |
| 21 | 16 | pg_cron → timeseries | 51828331539 / 17865103136 | 51865575221 / 17880066335 | 10 | closed-with-evidence |
| 22 | 16 | pg_partman → timeseries | 51831527929 / 17865614605 | 51865575221 / 17880066335 | 104 | closed-with-evidence |
| 23 | 15 | pg_cron → timeseries | 51829857526 / 17865446994 | 51866122765 / 17880290796 | 10 | closed-with-evidence |
| 24 | 15 | pg_partman → timeseries | 51831679227 / 17865772869 | 51866122765 / 17880290796 | 104 | closed-with-evidence |
| 25 | 17 | pg_cron → timeseries | 51830025571 / 17865559094 | 51866715395 / 17880635344 | 10 | closed-with-evidence |
| 26 | 17 | pg_partman → timeseries | 51831836441 / 17866356524 | 51866715395 / 17880635344 | 104 | closed-with-evidence |
| 27 | 18 | pg_cron → timeseries | 51830167802 / 17865402497 | 51867319005 / 17879912460 | 10 | closed-with-evidence |
| 28 | 18 | pg_partman → timeseries | 51832030131 / 17866961155 | 51867319005 / 17879912460 | 104 | closed-with-evidence |

## What the receipts establish

The last witness ran at `dbef3fc6094943228dc7e1dfe91631107deabdc3`. The branch then advanced to `07f7a08036f0f6c2cbf5147c8069577a228eadae` for plpgsql_check. Each observation retains its own Run HEAD. No result is attributed to the newer commit. I matched GitHub Actions Run and artifact metadata to all 25 downloaded ZIPs by repository, branch, HEAD, attempt, size and SHA-256. The 12 builds contain `readback.json` and `unsigned-inner.zip`. The 12 runtime artifacts contain only `readback.json`. The host artifact supplied four SDK receipts.

* **Provider identity.** I rehashed each inner ZIP and its install members using #590's path selection. The 12 maps match the corresponding build roster hashes. I compared the outer and inner digests with each consumer's provider receipts. Each record build also matches the cron and selected SDK maps before and after build. Record and analyze used the same cron and record descriptor hashes per major.
* **Own package.** Record matches the rehashed record build. Analyze uses `stage.actualNewOwnPackage.{sha256,bytes,installedMembers}` and timeseries uses `stage.actualNewOwnPackage.{actualInnerSha256,actualInnerBytes,actualInstallMembers}`. Both match `stage.packageSha256` and `stage.packageBytes`. Both report `actualOwnPackageDeleted=true`. Timeseries' 11 members also match the source checkout receipt. The four analyze and four timeseries Run IDs above supply the 16 additional `consumerFinalInnerSha256` values in the diagnostic copy.
* **Runtime.** For each slot, the disjoint union of own and central provider maps equals `stage.installedMembers`, `result.installedBefore` and `result.installedAfter` in full. That is 12 files for record, 14 for analyze and 125 for timeseries, including 544 provider observations across the 20 central edges. I also ran #662's `require_exact_runtime_installed_paths` for all 12. All reported runtime execution, normal stop and cleanup.
* **Selected SDK.** #662's `sdk_receipt` accepted all four host receipts. For both pgfr consumers per major, all selected paths, lengths and hashes match the #590 lock, host roster hash, stage and both runtime maps (118 member observations). #598's `check_consumer` confirmed the pgfr representative scopes and same-backend cron and pg_stat_statements module identities. The SDK archive hashes come from host intake. No new SDK downloads were used.
* **Policy A.** All four timeseries runs passed only `basic_usage` (1/3). They report cron and partman installed, the same postmaster PID and creation time across cron module observations, and the loaded cron hash matches the provider DLL. No partman BGW execution claim. Compression and incremental views remain excluded. Ordinary libpq checks add no selected SDK edge.

The maps use relative paths mapped to `[bytes, sha256]`. Roster SHA-256 covers UTF-8 JSON with sorted keys and compact separators as in #590. The SDK keys omit the archive prefix `pgsql/`. ZIP and readback hashes cover the raw bytes. To look up exact private inputs, for example for PG16, use

```bash
jq '.builds["pg_cron|16"].locator' receipts.json
jq '.runtime["pgfr_analyze|16"].identity' receipts.json
jq '.host.receipts["16"]' receipts.json
```

The build locators use the candidate's numeric IDs for `bridge-first-inputs.py` and `timeseries-inputs.py`. The runtime identities use the #662 observation format. All 12 passed `runtime_locator` and #598 `read_receipt`. Original artifacts begin expiring **2026-12-28 15:40 UTC**. Retain any authorized originals privately.

## Remaining boundaries for a separate final review

* **Muse** would supply the original frame, approval and receipt files. The 24 manifest and approval-record digests are lookup values from the readbacks. Independent rehashes of original approvals are still required. #635 retains `trueActualProducerAndRuntimeApproval` on 20 edges and `trueActualRuntimeApproval` on eight as missing. **Owner/Muse** retain all formal decisions.
* **Muse and the candidate workflow maintainer** would need original consumer packages and producer evidence for a raw-package replay of the eight analyze and timeseries slots. The observed hashes cannot recover deleted ZIPs. A different build would need its own runtime binding. The 12 two-member producer artifacts also differ from the sole-readback archive expected by #622. Preserve the actual bytes.
* **Candidate workflow maintainer** owns the timeseries wire-format gap. On all four raw receipts #662's `strict_runtime_receipt` encounters missing `stage.derivedLibpqZipMember`. The receipts supply `result.libpqSha256` and `libpqSha256After` matching the locked libpq digest and use `cronModuleBefore/After`. They retain `samePackageBindingPending=true`. No fields were synthesized. No connected #662 final verdict is claimed.
* **Muse** can apply this diagnostic update offline. No workflow inputs or new dispatch are needed for this reconciliation. The #635 companion files still report zero connected final reviews, so its implementation hold remains.
