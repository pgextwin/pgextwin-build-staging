# Priority12 producer evidence

**Rechecked 12/12. Real evidence remains 0/12.** Eleven slots have mismatched producers. One has a matching build but lacks the original inputs needed to verify it. All twelve remain on hold.

| Consumer | PG16 | PG15 | PG17 | PG18 |
|---|---|---|---|---|
| pgfr_record | absent | mismatched | mismatched | mismatched |
| pgfr_analyze | mismatched | mismatched | mismatched | mismatched |
| timeseries | mismatched | mismatched | mismatched | mismatched |

Start with pgfr_record PG16. Ask the original custodian for the exact frame and approval for pg_cron run 51957702269 attempt 1, plus the independently recorded approval hash. The readback matches the frozen recipe. Its reported frame hash cannot replace either original. Check combined artifact 17916195161 and both ZIP hashes before constructing the descriptor. Muse is the proposed coordinator. Custody remains unconfirmed.

For PG15, 17 and 18, the cron builds have different commits and effective recipes. For analyze and timeseries, all eight consumers require specific pairs of producer runs and artifacts. Those producers also have different commits and recipes. Even the frozen cron16 build has the wrong ID for these consumers. A separate owner decision is needed to resolve incompatible pins. Do not substitute another run.

## What was checked

The review covers the 27 December 2026 01:26 JST cutoff through #1193. We searched staging additions from #1089 through #1192 including the earlier design baseline, reviewed recent PR descriptions and checked #1193 separately (vector only). The manifest records the scanned heads through #1192. #1113 preserved timeseries and #1189 preserved pg_cron release ZIPs. Neither supplies private build inputs. The old feed reached 164/255 in #1193.

We used #1089 for the 20 provider requirements and read the frozen analyze-runtime.py, record16-runtime.py and timeseries-inputs.py pair tables. We joined each of 12 distinct historical artifacts to its Actions run and checked the effective recipe index at that commit. We also checked all 18 private-prep runs on 095ebfc6f48b97d6163b190e1e4e95f8feb2608f and verified the downloaded readback ZIP digests. Twelve runs are runtime witnesses, five build orafce and one builds cron16. The witnesses do not supply producer builds.

In manifest.json, found records the closest observation even when rejected. A null fixedRunArtifact means the record input has no fixed pair. A null observed field means unavailable in this review. Outer ZIP hashes are Actions artifact metadata. The cron16 inner hash comes from readback. Combined ZIPs and original approval bytes were not independently rehashed. Each provider requires both ZIPs, readback, matching run and artifact, original frame and approval, independent approval hash and verified descriptor. Missing originals take the absent verdict when the build otherwise matches.

Run `python3 test_offline.py` beside this file to check the snapshot. This staging draft grants no execution or formal authority.
