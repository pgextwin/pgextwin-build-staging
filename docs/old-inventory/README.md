# Old release inventory

Through #1210, staging receipts account for 212 of 1,080 originals. Another 868 lack receipts. All seven categories were checked. This recount adds zero originals.

| Asset | Preserved | Remaining | Total | Next proposed record review |
|---|---:|---:|---:|---|
| Latest central package ZIP |189|66|255|dot only, http ×5 after reservation |
| SPDX JSON |5|250|255|Muse, pgtap ×5 |
| SLSA provenance Sigstore bundle |5|250|255|Muse, h3 ×5 |
| SPDX Sigstore bundle |5|250|255|Muse, pgbouncer_fdw ×5 |
| Release SHA256SUMS.txt |1|52|53|Muse, timescaledb ×1 |
| Catalog feed and signature |2|0|2|Complete |
| CLI v0.8.2 release assets |5|0|5|Complete |

## Counting rules

Use #597 old-public-publication-assets.csv for Build (4 × 255 + 53 = 1,073) and owner-decision-and-public-baseline.json for Catalog and CLI (7). The five pg_statviz ZIPs in #1106 already count toward 255. Its other 23 assets comprise 16 Build sidecars and 7 Catalog assets including CLI. The original conditional recovery subset therefore has 184/250 receipts and 66 outstanding. The 37 later receipts add 184 distinct ZIPs to the 28 critical originals. No count drift against #1210. The earlier 149/255 snapshot predates eight groups of five.

Each credited ID matched baseline size and SHA-256 against a MATCH receipt in the pinned #1210 tree. Critical rehash 28/28 and signature verification 12/12 are historical records (#1106, #1109, #1112). Signature checks add no assets. Current custody and live release drift are unknown. No originals fetched, uploaded or independently rehashed here.

## Queue

Read manifest.json batches in order within each category. Each release tag lists the exact asset IDs. Five-item groups come first, then smaller groups, ordered within each tier by aggregate bytes and tag. Muse assignments are proposals. Check newer receipts before any review. No acquisition authorized here.

Exclude all 21 sslutils assets pending permission. Reserve pgq ZIPs ×5 for dot based on the unique 1,284,158-byte next group in #1210. Actual in-flight selection is unconfirmed. All ZIP work stays with dot. This leaves 56 future ZIPs and 786 non-ZIP records in the proposed queues. The 26 excluded IDs remain outstanding.

Run `python3 test_offline.py` here to check the inventory partition and receipt ID arithmetic offline. Draft only. No merge or operational action.
