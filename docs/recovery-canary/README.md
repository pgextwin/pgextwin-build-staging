# Can the old fleet be restored and the new one tested on Windows?

Hold both operations. Muse checked 15/15 inputs, six recovery surfaces and nine Windows surfaces. No restore, dispatch or Windows test ran here. Owner 1/1 does not authorize individual operations. Production remains 5/296, simulation 21 pass and 275 blocked (#1202), next inputs 16/16 (#1207), signing on hold (#1219).

## Recovery

1. **Slots.** All 296 #1107 keys match #1202 and the frozen 095ebfc6 recipe, SDK and manifest hashes match by slot. Receipt templates are blank. Check anonymous HTTP 200 and exact ZIP, checksum, signed feed entry and recipe against independent accepted receipts. Require authorized binary signature checks, NOTICE/SPDX where flagged and Policy A for timeseries. On any discrepancy stop promotion. For 284 isolated rows scope a staged entry reversal to that slot. For 12 providers first hold all listed consumers recursively, reverse consumers before providers and revalidate the whole feed and prior anonymous view. Preserve release history. A staged reversal cannot restore a public fleet.
2. **Identity.** Require a failed authorized change, incident scope, named recovery operator, time, separate owner approvals and private before-state ledger (#844/#1090). Recheck both IDs, names, visibility and pinned mains immediately before each step. Before rename restore only paused controls. After rename require vacant original names. If replacements occupy them, first stop writes and delivery, isolate them privately under confirmed free names with approval. Restore old Build 1405931353 and Catalog 1405939279 together under original names and approved visibility. Never delete or rely on redirects. Stop both on ambiguity.
3. **Build releases.** Match old release IDs, tag commits, asset IDs, names, lengths and SHA-256 against #597 and retained bytes. Require 255 ZIPs, 255 each of SPDX, provenance and SPDX bundles, plus 53 checksum files for full coverage. Verify checksums, ZIP contents and trusted attestations. Missing originals or changed IDs block restoration. No regeneration or substitution.
4. **Catalog feed.** Recover the original signed pair together. Verify trust, source commit and every referenced URL and digest against the same old releases. Conditional reuse requires intact old services and independently verified availability of every needed original including unpreserved files. Without that readback or complete verified custody, keep delivery stopped. ZIP coverage alone cannot establish full recovery.
5. **CLI.** Verify all five v0.8.2 assets, executable provenance, checksum and anonymous old release discovery. Require signed legacy feed resolution and matching download receipts. Keep v1 separate. #1109 binds 28 critical originals (21 Build, two feed, five CLI). #1112 reports 12 checks on seven distinct direct subjects. Recheck custody and trust before reliance.
6. **Site and controls.** Reconcile protections, required checks, environments, permissions, Actions and app assignments against the approved snapshot. #1211 assignments unknown 80/80. Check Build Pages off and Catalog workflow Pages, HTTPS, both languages and download links. Require separate restart approval and record old-route readbacks, reviewer and incident closure. Public disclosure cannot be undone.

#1213 through #1210 gives 212/1080. Subtract five critical pg_statviz ZIPs from 189/255 for **184/250**, 66 missing. Later #1214 pgq and #1218 http report five each matching distinct outstanding IDs. On those reports alone the subtotal reaches 194/250, 56 missing and 222/1080 overall, 858 missing. No acquisition or rehash here. Refresh receipts before use. Leave ZIP work with dot and sslutils on rights hold.

## Windows evidence

Latest observed legacy runs by workflow. Job results matter even when the workflow succeeded.

| Surface | Run | Limit |
|---|---|---|
| Catalog cli-authenticated-latest-canary | 51698860113 | Publication check and classification passed. Anonymous and Windows skipped |
| Catalog external-public-get-e2e | 51698822308 | Main authentication passed. Windows skipped |
| Catalog cli-published-e2e | 50621375548 | public-exe passed on older 5bd2dfce. Published download-all and signed receipt checks provide no install grant |
| Build edb-installer-503-canary | 45346180103 | Pinned fallback jobs passed PG14–18. No PG19 or package proof |

Five proposed clean Windows x64 lanes follow. Each has zero new executions. Use manifest slots for the named version only.

| PG | Exact server | Slots |
|---|---|---:|
|15|15.20|59|
|16|16.16|61|
|17|17.12|61|
|18|18.7|62|
|19|19.0|53|

For each slot after separate approval, use a fresh isolated root and database. Record server and pg_config versions, SDK digest, runner identity, port exclusion and exclusive bind checks. Require owned listener and matching server and client PGPORT. Start with plpgsql_check on each major only after #1188 judgments. Hold wider testing for production and admission.

1. Verify the CLI signer and pinned feed identity. The #1186 seed syntax is `pgextwin download NAME --pg MAJOR --arch x64 --output EMPTY_PARENT --json` then disconnected `pgextwin verify SAVED_DIRECTORY --json`. Require zero exits, exactly the expected central slot and version, signed metadata and identical original and saved hashes. Reject tampered copies and replacement downloads. #1107's name plus --pg verify form is incompatible with this seed. Fixed v1 was 404 in #1219. No fallback.
2. Require an approved real installer and compare its installed paths and SHA-256 values with the verified payload and declared install map. Reject extra files or writes outside the owned root. Seed install is plan-only (#1209). Clean aadcc623 scripts/invoke-central-build.ps1 uses `Copy-PackageFiles $plan $env:PGROOT install` from build outputs. This cannot prove CLI installation.
3. Resolve extensions/NAME/extension.json tests.smokeTest and its test contract at the approved revision. Use the isolated runner with `-PgRoot $env:PGROOT -PgPort $env:PGPORT -PostgreSqlMajor $row.major`. Require zero exit and every declared SQL/result assertion, including version where applicable. No generic CREATE substitute for DLL-only packages. pgfr_record, pgfr_analyze and timeseries hit DEPENDENCY_RUNTIME_HOLD on clean Build. Require reviewed dependency bytes and bridge first.
4. Save private per-slot receipts keyed by manifest key, run/attempt/job, UTC time and source SHA. Include redacted commands, exits, stdout/stderr, trust reports, hashes, file diff, SQL expected/actual, server logs and owned shutdown, port release and cleanup proof. Hash the evidence bundle. Any missing, skipped or failed check, timeout, crash, identity drift or unsafe cleanup stops progression. Preserve evidence, isolate affected lanes, hold consumers and escalate for scoped recovery review. No automatic retry or rollback.

Run `python3 test_offline.py` here. It checks the recorded snapshot only. Source hashes cover #1090 and #1109 READMEs, #1107 JSONL, the clean Build runner and the three Catalog workflow files.
