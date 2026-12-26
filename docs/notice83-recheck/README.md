# NOTICE producer receipts

All 83 slots were checked again. No new record identifies a frozen producer. Individual judgments remain 6/83 and formal closure remains 0/83 (FINAL_PRODUCER_HOLD).

- Six have diagnostic evidence only, pg_cron PG16 and orafce PG15–19. Their run numbers belong to diagnostics. Even the pg_cron readback for 51957702269 reports an inner ZIP starting f7752c41 against the e6fece58 pin.
- The other 77 have mismatched or absent evidence (NO_FROZEN_RECEIPT).
- Wave0 #1188 covers five plpgsql_check slots outside this roster. Of the 164 old originals through #1193, five from #1106 are pg_statviz and 159 have per-major rows. Joining by tag extension and PG major gives 53 roster overlaps, all different ZIPs. A null old release means no overlap in this set.

## Scope and next supply

The manifest joins #1091 determination.json with #1099 manifest.json (SHA-256 c7e01dcb17640229d59ac81d68e0ceae9218b73ed811fa51de42a7b7418d0e32) by slot and component ZIP. Individual judgments carry forward the supplied six diagnostic cases. They grant no approval.

For each pinned PR head #1100–#1194, enumerate the entire Git tree recursively and read each distinct blob once (635 total). Compare lowercase SHA-256 strings in those files and PR descriptions with all 83 ZIP pins. Zero digest hits. This covers staging records through the stated cutoff. External archives, comments and unrecorded Actions artifacts are outside the scan.

Muse is proposed to coordinate both requests in nextSupply. The archive custodian is unknown. Require a final run, attempt, workflow, commit and artifact bound to the exact slot and inner ZIP before crediting identity. Then verify actual recipe use and same-build license evidence separately. The 83 recipe pins and linked corrected SPDX hashes alone cannot close a slot.

Run `python3 test_offline.py` here to check snapshot consistency without network access.
