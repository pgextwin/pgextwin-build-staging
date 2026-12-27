# Step 5: Ordinary-180 Formal Adoption — Batch 6 (Final 30 Slots) Direct-Input Pack (`150/180 -> 180/180` post-apply)

## Overview
This direct-input pack prepares **Batch 6 (Final 30 remaining slots)** of the existing `#1191` / `#1076` 180-slot ordinary ledger, completing the full `180/180` disjoint partition across Batch 1–6 (`#1298`, `#1300`, `#1301`, `#1302`, `#1303`, and this PR) for Muse to apply and produce on the clean side (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `150/180` → **Museのclean適用・生産後 `180/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `155/296` → **Museのclean適用・生産後 `185/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（入力readyのみでは分子はまだ増えません）

## Disjoint Partition & Cross-PR Dependency Notes (Open PRs through `#1303`)
- Zero overlap with Batch 1–5 (`#1298`, `#1300`, `#1301`, `#1302`, `#1303`), which covered 150 ledger indices (`1–44, 47–146, 153–158`).
- Batch 6 covers the exact remaining **30 ledger indices** (`45–46, 147–152, 159–180`):
  - **22** remaining clean `standard` slots (`system_stats|16..19`, `tdigest|15..19`, `timescaledb|16..18`, `vector|15..19`, `wal2json|15..19`).
  - **8** previously deferred slots with explicit cross-PR dependency notes: `pg_hint_plan|15..16` (`core`, supply3 `#1293`/`#1296`), `pllua|16` (`lua`, `#1080`), and `powa|15..19` (`standard`, bridge `#1294`).

## Selected Batch 6 (Final) — 30 Slots (8 Extensions, Ledger Indices `45–46, 147–152, 159–180`)
All **30 / 30** slots' `extensions/<ext>/extension.json` on `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` were live-verified to match frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` `manifestSha256` bit-for-bit (`30/30`).

| Batch # | 180-Ledger Idx | 296-Plan Ordinals | Extension | Upstream Ref (Version) | Target PG Majors | Group / Note |
| --- | --- | --- | --- | --- | --- | --- |
| 1–2 | `45–46` | `110–111` | `pg_hint_plan` | `REL15_1_5_4`(15), `REL16_1_6_3`(16) | PG15, PG16 | `core` (supply3 `#1293`/`#1296` 連携) |
| 3 | `147` | `295` | `pllua` | `REL_2_0_12` | PG16 | `lua` (`#1080` 連携) |
| 4–8 | `148–152` | `252–256` | `powa` | `REL_5_3_0` | PG15, PG16, PG17, PG18, PG19 | `standard` (bridge `#1294` 連携) |
| 9–12 | `159–162` | `268–271` | `system_stats` | `v4.1` | PG16, PG17, PG18, PG19 | `standard` |
| 13–17 | `163–167` | `272–276` | `tdigest` | `v1.4.7` | PG15, PG16, PG17, PG18, PG19 | `standard` |
| 18–20 | `168–170` | `277–279` | `timescaledb` | `2.32.2` | PG16, PG17, PG18 | `standard` |
| 21–25 | `171–175` | `280–284` | `vector` | `v1.0.0` | PG15, PG16, PG17, PG18, PG19 | `standard` |
| 26–30 | `176–180` | `285–289` | `wal2json` | `wal2json_2_7` | PG15, PG16, PG17, PG18, PG19 | `standard` |

## Pack Contents
1. `README.md` — Summary, final 30-slot roster, cross-PR dependency notes, and governance boundaries.
2. `ordinary180-batch6-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch6-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, disjoint partition audit, and numerator projection.
4. `test_ordinary180_batch6_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No new gates/denominators/formal-combination conditions/validator hardening/meta-aggregation; no formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` restart, or priority-12 re-run.
