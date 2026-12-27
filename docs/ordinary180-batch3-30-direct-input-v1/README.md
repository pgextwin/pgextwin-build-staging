# Step 5: Ordinary-180 Formal Adoption — Batch 3 (30 Slots) Direct-Input Pack (`60/180 -> 90/180` post-apply)

## Overview
This direct-input pack prepares **Batch 3 (next 30 non-overlapping regular slots)** following Batch 1 (`#1298`) and Batch 2 (`#1300`) in existing `#1191` / `#1076` ledger order for clean-side application and dispatch (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `60/180` → **適用・生産後 `90/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `65/296` → **適用・生産後 `95/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（ドラフト直接入力のみ）

## Overlap Exclusion Audit (Open PRs through `#1300`)
- Checked all open PRs through `#1300` (including Batch 1 `#1298`, Batch 2 `#1300`, `q3c` `#1288`/`#1299`, Priority 12 `#1194`, `plpgsql_check` 5 slots, Supply 3 `#1293`/`#1296`, Bridge `#1294`/`#1295`, `packageInfo` `#1291`, SEO `#1292`, and non-included `#1100`/`#1198`).
- Ledger indices `63–92` contain `0` overlaps and `0` skipped slots; all 30 slots are `group: standard`.

## Selected Batch 3 — 30 Slots (7 Extensions, Ledger Indices `63–92`)
All 7 extensions' `extensions/<ext>/extension.json` in `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` were live-verified to match frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` `manifestSha256` bit-for-bit (`7/7`).

| Batch # | 180-Ledger Idx | 296-Plan Ordinals | Extension | Upstream Ref (Version) | Target PG Majors | Historical Helper (PR) |
| --- | --- | --- | --- | --- | --- | --- |
| 1–4 | `63–66` | `128–131` | `pg_permissions` | `REL_1_6` | PG16, PG17, PG18, PG19 | `scripts/final-private-prep/permissions-build-inputs.py` (`#869`) |
| 5–9 | `67–71` | `132–136` | `pg_profile` | `4.16` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/pg-profile-build-inputs.py` (`#909`) |
| 10–14 | `72–76` | `137–141` | `pg_qualstats` | `2.1.4` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/pg-qualstats-build-inputs.py` (`#906`) |
| 15–19 | `77–81` | `142–146` | `pg_repack` | `ceda969343edc6884cb7e12af157b1e72eace3d5` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/pg-repack-build-inputs.py` (`#925`) |
| 20–24 | `82–86` | `162–166` | `pg_statviz` | `v1.3` | PG15, PG16, PG17, PG18, PG19 | `scripts/final-private-prep/statviz-build-inputs.py` (`#864`) |
| 25–28 | `87–90` | `167–170` | `pg_store_plans` | `1.10` | PG15, PG16, PG17, PG18 | `scripts/final-private-prep/store-plans-build-inputs.py` (`#894`) |
| 29–30 | `91–92` | `171–172` | `pg_textsearch` | `v1.6.1` | PG17, PG18 | `scripts/final-private-prep/textsearch-build-inputs.py` (`#892`) |

## Pack Contents
1. `README.md` — Summary, 30-slot roster, overlap exclusion record, and governance boundaries.
2. `ordinary180-batch3-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch3-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, overlap exclusion audit, and numerator projection.
4. `test_ordinary180_batch3_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new gates/denominators/open items; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, or priority-12 re-run.
