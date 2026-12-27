# Step 5: Ordinary-180 Formal Adoption — Batch 4 (30 Slots) Direct-Input Pack (`90/180 -> 120/180` post-apply)

## Overview
This direct-input pack prepares **Batch 4 (next 30 non-overlapping regular slots)** following Batch 1 (`#1298`), Batch 2 (`#1300`), and Batch 3 (`#1301`) in existing `#1191` / `#1076` ledger order for Muse to apply and dispatch on the clean side (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `90/180` → **Muse適用・生産後 `120/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `95/296` → **Muse適用・生産後 `125/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（ドラフト直接入力のみ）

## Overlap Exclusion Audit (Open PRs through `#1301`)
- Checked all open PRs through `#1301` (including Batch 1 `#1298`, Batch 2 `#1300`, Batch 3 `#1301`, `q3c` `#1288`/`#1299`, Priority 12 `#1194`, `plpgsql_check` 5 slots, Supply 3 `#1293`/`#1296`, Bridge `#1294`/`#1295`, `packageInfo` `#1291`, SEO `#1292`, and non-included `#1100`/`#1198`).
- Ledger indices `93–122` contain `0` overlaps and `0` skipped slots; all 30 slots are `group: standard`.

## Selected Batch 4 — 30 Slots (7 Extensions, Ledger Indices `93–122`)
All 7 extensions' `extensions/<ext>/extension.json` in `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` were live-verified to match frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` `manifestSha256` bit-for-bit (`7/7`).

| Batch # | 180-Ledger Idx | 296-Plan Ordinals | Extension | Upstream Ref (Version) | Target PG Majors | Historical Helper (PR) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `93` | `173` | `pg_textsearch` | `v1.6.1` | PG19 | `scripts/final-private-prep/textsearch-build-inputs.py` (`#892`) |
| 2–6 | `94–98` | `174–178` | `pg_track_settings` | `2.1.2` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/track-settings-build-inputs.py` (`#872`) |
| 7–10 | `99–102` | `179–182` | `pg_variables` | `v1.2.1` | PG15, PG16, PG17, PG18 | `scripts/final-private-prep/variables-build-inputs.py` (`#890`) |
| 11–15 | `103–107` | `183–187` | `pg_wait_sampling` | `v1.1.11` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/wait-sampling-build-inputs.py` (`#903`) |
| 16–20 | `108–112` | `188–192` | `pgaudit` | `1.7.2` (PG15), `16.2` (PG16), `17.2` (PG17), `18.1` (PG18), `19.0` (PG19) | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/pgaudit-build-inputs.py` (`#901`) |
| 21–25 | `113–117` | `193–197` | `pgbouncer_fdw` | `v1.4.0` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/pgbouncer-fdw-build-inputs.py` (`#896`) |
| 26–30 | `118–122` | `198–202` | `pgfaceting` | `v0.2.0` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/faceting-build-inputs.py` (`#874`) |

## Pack Contents
1. `README.md` — Summary, 30-slot roster, overlap exclusion record, and governance boundaries.
2. `ordinary180-batch4-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch4-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, overlap exclusion audit, and numerator projection.
4. `test_ordinary180_batch4_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new gates/denominators/validator hardening/meta-aggregation/safety-pack mass production; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, or priority-12 re-run.
