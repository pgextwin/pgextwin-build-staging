# Step 5: Ordinary-180 Formal Adoption — Batch 5 (30 Slots) Direct-Input Pack (`120/180 -> 150/180` post-apply)

## Overview
This direct-input pack prepares **Batch 5 (next 30 non-overlapping regular slots)** following Batch 1–4 (`#1298`, `#1300`, `#1301`, `#1302`) in existing `#1191` / `#1076` ledger order for Muse to apply and dispatch on the clean side (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `120/180` → **Muse適用・生産後 `150/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `125/296` → **Muse適用・生産後 `155/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（ドラフト直接入力のみ）

## Overlap Exclusion & Skipped Slots (Open PRs through `#1302`)
- Checked all open PRs through `#1302` (Batch 1–4 `#1298`/`#1300`/`#1301`/`#1302`, `q3c` `#1288`/`#1299`, Priority 12 `#1194`, `plpgsql_check` 5 slots, Supply 3 `#1293`/`#1296`, Bridge `#1294`/`#1295`, `packageInfo` `#1291`, SEO `#1292`, non-included `#1100`/`#1198`).
- **Skipped in range (`147–152`)**:
  - `pllua|16` (ledger index `147`, ordinal `295`, `group: lua` / PL/Lua HOLD)
  - `powa|15..19` (ledger indices `148–152`, ordinals `252–256`, overlaps Bridge `#1294`/`#1295`)
- All 30 selected slots (ledger indices `123–146, 153–158`) are `group: standard` with `0` overlaps.

## Selected Batch 5 — 30 Slots (7 Extensions, Ledger Indices `123–146, 153–158`)
**29 / 30** slots match frozen HEAD `095ebfc6` `manifestSha256` bit-for-bit on `build-clean-candidate@aadcc623`; only **`pgsentinel|15`** (`1/30`) carries a measured SHA-256 diff (`clean e6e9e48a8fb0...` vs `frozen 093853e050db...`), recorded verbatim in its ticket for pre-dispatch reconciliation.

| Batch # | 180-Ledger Idx | 296-Plan Ordinals | Extension | Upstream Ref (Version) | Target PG Majors | Clean `aadcc623` == Frozen `095ebfc6` |
| --- | --- | --- | --- | --- | --- | --- |
| 1–5 | `123–127` | `218–222` | `pgsentinel` | `v1.5.2` | PG15, PG16, PG17, PG18, PG19 | PG16–19 exact; PG15 diff (`e6e9e48a...` vs `093853e0...`) |
| 6–10 | `128–132` | `223–227` | `pgtap` | `v1.3.4` | PG15, PG16, PG17, PG18, PG19 | Exact match (5/5) |
| 11–15 | `133–137` | `228–232` | `pgtt` | `v4.6` | PG15, PG16, PG17, PG18, PG19 | Exact match (5/5) |
| 16–20 | `138–142` | `233–237` | `pguint` | `1.20260630` | PG15, PG16, PG17, PG18, PG19 | Exact match (5/5) |
| 21–24 | `143–146` | `238–241` | `plan_filter` | `v1.0.0` | PG15, PG16, PG17, PG18 | Exact match (4/4) |
| 25–29 | `153–157` | `257–261` | `safeupdate` | `1.7` | PG15, PG16, PG17, PG18, PG19 | Exact match (5/5) |
| 30 | `158` | `267` | `system_stats` | `v4.1` | PG15 | Exact match (1/1) |

## Pack Contents
1. `README.md` — Summary, 30-slot roster, skipped-slot record, and governance boundaries.
2. `ordinary180-batch5-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch5-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, skipped-slot record, and numerator projection.
4. `test_ordinary180_batch5_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new gates/denominators/validator hardening/meta-aggregation; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, or priority-12 re-run.
