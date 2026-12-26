# Frozen-`095ebfc6` 296-Slot Release Upload & Atomic Catalog-v4 Feed Cutover Direct-Input Pack

**DRAFT ONLY / NO FORMAL INCLUSION / NO PUBLICATION / NO SIGNING / NO MERGE / NO DISPATCH / NO REPO MUTATION / FROZEN HEAD `095ebfc6` UNCHANGED.**

## Numerator Impact
- **Frozen-`095ebfc6` 296-slot release-upload & atomic catalog-v4 feed-cutover direct-input coverage**: **`0/296 -> 296/296` (`+296`)**
- **Unchanged formal/actual counts (strictly `0`)**: `formalIntegrationCount = 0/296`, `formalPublishedCount = 0/296`, `formalSignedCount = 0/296`, `cleanRepoRealIdBoundCount = 0/2`, `dispatchExecutedCount = 0/296`, `upstreamSentCount = 0/79`.

## Priority & Non-Duplication Check
- **(a) NOTICE final individual determinations (`6/83 -> (6+n)/83`)**: `n = 0` (`pgextwin/private-prep` remains at `18/18` completed runs on frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f`; no new per-slot ZIPs/receipts; `#930` NOTICE-bound ready batch not restarted).
- **(b) True-blocker technical closure (`5/6 -> 6/6`)**: Blocked (sole remaining 6th item is dot-owned `HOLD-OWN-01`).
- **(c) Largest non-duplicate direct-input pack (`+296`)**: Zero overlap with `#1087` (catalog-v4 assembly), `#1096` (CLI smoke tests), `#1105` (pre-integration gates), `#1107` (post-integration readback & rollback), `#1114` (signing/attestation/SHA256SUMS), or dot's `#1109`/`#1112`/`#1113` (legacy critical-28 / old-feed originals).

## 3-Wave Dependency-Safe Upload & Cutover Order
1. **Wave 1 (`WAVE_1_BRIDGE_CENTRAL_PROVIDERS`, `12` slots)**: `pg_cron|15..18`, `pg_partman|15..18`, `pgfr_record|15..18` — uploaded and anonymous HTTP-200 verified before any bridge consumer.
2. **Wave 2 (`WAVE_2_STANDARD_AND_BRIDGE_CONSUMERS`, `280` slots)**: All remaining non-`HOLD-OWN-01` slots (including 83 NOTICE/SPDX-bearing slots once individually cleared).
3. **Wave 3 (`WAVE_3_HOLD_OWN_01_POLICY_A_GATED`, `4` slots)**: `timeseries|15..18` — held until `HOLD-OWN-01` Policy A owner clearance.

## Grounding Anchors
- Frozen HEAD: `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` (`effective-recipes.json` SHA-256: `a0fafbecb007e5cae56b98c4db7acadf021fd8f7c8a1f7bccaeee969e18f9a63`)
- Referenced upstream packs: `#1087` (`70d4cbf4057613ed3d848c4dc4e1c26c605400b8`), `#1105` (`287f9f10038f507707ff1c0d1b11f8d648201d04`), `#1114` (`0db6425c58fc3069158337e645df7746037ce753`)
- `formal296-release-upload-feed-cutover.jsonl` SHA-256: `719f08118b056f469b60c144fa3efd86472b47c7ef2521a72410373c4c83faee`

## Offline Verification
```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/formal296-release-upload-feed-cutover-direct-input-v1/test_formal296_release_upload_feed_cutover.py
```
