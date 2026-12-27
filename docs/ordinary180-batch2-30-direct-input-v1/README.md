# Step 5: Ordinary-180 Formal Adoption — Batch 2 (30 Slots) Direct-Input Pack (`30/180 -> 60/180` post-apply)

## Overview
This direct-input pack prepares **Batch 2 (next 30 non-overlapping regular slots)** following Batch 1 (`#1298`, HEAD `5d56caca370e743952c29bc771f4ea64f3e098b3`) in existing `#1191` / `#1076` ledger order for Muse to apply and dispatch on the clean side (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `30/180` → **Muse適用・生産後 `60/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `35/296` → **Muse適用・生産後 `65/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（ドラフト直接入力のみ）

## Overlap Exclusion & Skipped Slots (Open PRs through `#1298`)
- Excluded Batch 1 (`#1298`, ledger indices `1–30`), Priority 12 (`#1194`), `plpgsql_check` 5 slots, Supply 3 (`#1293`/`#1296`), Bridge (`#1294`/`#1295`), `q3c` (`#1288`), `packageInfo` (`#1291`), SEO (`#1292`), and non-included (`#1100`/`#1198`).
- **Skipped in range (`31–62`)**: `pg_hint_plan|15` (index 45, ordinal 110, `core`) and `pg_hint_plan|16` (index 46, ordinal 111, `core`) — skipped due to overlap with Supply 3 (`#1293`/`#1296`).
- All 30 selected slots are `group: standard` with `0` overlaps.

## Selected Batch 2 — 30 Slots (8 Extensions, Ledger Indices `31–44, 47–62`)
All 8 extensions' `extensions/<ext>/extension.json` in `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` were live-verified to match frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` `manifestSha256` bit-for-bit (`8/8`).

| Batch # | 180-Ledger Idx | 296-Plan Ordinals | Extension | Target PG Majors | Upstream Ref | Historical Helper (PR) |
| --- | --- | --- | --- | --- | --- | --- |
| 1–4 | `31–34` | `96–99` | `pg_bigm` | PG16, PG17, PG18, PG19 | `v1.2-20261118` | `scripts/final-private-prep/bigm-ordinary-build-inputs.py` (`#887`) |
| 5 | `35` | `296` | `pg_bulkload` | PG18 | `VERSION3_1_23` | `scripts/final-private-prep/pg-bulkload-build-inputs.py` (`#924`) |
| 6–10 | `36–40` | `101–105` | `pg_dbms_metadata` | PG15, PG16, PG17, PG18, PG19 | `v1.1.0` | `scripts/final-private-prep/dbms-metadata-build-inputs.py` (`#867`) |
| 11–14 | `41–44` | `106–109` | `pg_failover_slots` | PG15, PG16, PG17, PG18 | `v1.2.1` | `scripts/final-private-prep/failover-slots-build-inputs.py` (`#884`) |
| 15–19 | `47–51` | `112–116` | `pg_incremental` | PG15, PG16, PG17, PG18, PG19 | `v1.6.1` | `scripts/final-private-prep/incremental-build-inputs.py` (`#910`) |
| 20–24 | `52–56` | `117–121` | `pg_ivm` | PG15, PG16, PG17, PG18, PG19 | `v1.17` | `scripts/final-private-prep/pg-ivm-build-inputs.py` (`#918`) |
| 25–29 | `57–61` | `122–126` | `pg_jobmon` | PG15, PG16, PG17, PG18, PG19 | `v1.4.1` | `scripts/final-private-prep/jobmon-build-inputs.py` (`#879`) |
| 30 | `62` | `127` | `pg_permissions` | PG15 | `REL_1_6` | `scripts/final-private-prep/permissions-build-inputs.py` (`#869`) |

## Pack Contents
1. `README.md` — Summary, 30-slot roster, overlap exclusion record, and governance boundaries.
2. `ordinary180-batch2-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch2-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, skipped-slot record, and numerator projection.
4. `test_ordinary180_batch2_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new denominators/gates/meta-aggregation/validator hardening; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, priority-12 re-run, or safety-pack mass production.
