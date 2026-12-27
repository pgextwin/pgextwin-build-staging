# Step 5: Ordinary-180 Formal Adoption — Batch 1 (30 Slots) Direct-Input Pack (`0/180 -> 30/180` post-apply)

## Overview
This direct-input pack prepares **Batch 1 (first 30 non-overlapping regular slots)** from the existing adapter-wired **180/180 ordinary non-NOTICE ledger** (`#1076` @ `b38b4e871638f4263c343ac38c48ba6ab6bf066d` & `#1191` @ `6136259cda35cfd452121b4e4dd3629a41a5dca4`) for Muse to apply and dispatch on the clean side (`pgextwin/build-clean-candidate`, ID `1512723678`, root commit `aadcc6230ae7fe091911a60e540c5bc1b0620034`).

### Numerator Projection (Zero Execution in This PR)
- **通常180正式採用**: `0/180` → **Muse適用・生産後 `30/180`（`+30`見込み）**
- **正式結合生産（296枠）**: `5/296` → **Muse適用・生産後 `35/296`（`+30`見込み）**
- **本PRでの実実行・dispatch**: `0/30`（ドラフト直接入力のみ）

## Ledger Measurement & Overlap Audit (Open PRs through `#1297`)
- **Measured 180-slot ledger (`#1076` & `#1191`)**: `180/180` slots (`177 standard`, `2 core` [`pg_hint_plan|15..16`], `1 lua` [`pllua|16`]).
- **First 30 slots order agreement**: `#1076` and `#1191` match 100% identically for indices `1..30`.
- **Excluded / Existing-PR overlap check (`#1297`まで全照合)**:
  - Priority 12 (`#1194`): `0` overlaps with Batch 1
  - `plpgsql_check` 5 slots: `0` overlaps with Batch 1
  - Supply 3 (`#1293`/`#1296`): `0` overlaps with Batch 1 (`pg_hint_plan|15..16` are at indices 45–46)
  - Bridge (`#1294`/`#1295`): `0` overlaps with Batch 1 (`powa|15..19` are at indices 148–152)
  - `q3c` (`#1288`), `packageInfo` (`#1291`), SEO (`#1292`), non-included (`#1100`/`#1198`): `0` overlaps with Batch 1

## Selected Batch 1 — 30 Slots (6 Extensions × PG 15–19)
All 6 extensions' `extensions/<ext>/extension.json` in `pgextwin/build-clean-candidate@aadcc6230ae7fe091911a60e540c5bc1b0620034` were live-verified to match frozen HEAD `095ebfc6f48b97d6163b190e1e4e95f8feb2608f` `manifestSha256` bit-for-bit (`6/6`).

| Batch # | 296-Plan Ordinals | Extension | PG Majors (Versions) | Upstream Ref / Commit | Historical Helper (PR) | Clean `aadcc623` `extension.json` == Frozen `095ebfc6` |
| --- | --- | --- | --- | --- | --- | --- |
| 1–5 | `46–50` | `anon` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `3.4.0` (`af4444866892`) | `scripts/final-private-prep/anon-build-inputs.py` (`#915`) | Exact match (`911e9ca4...`) |
| 6–10 | `51–55` | `credcheck` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `v6.0` (`ac9127dfe089`) | `scripts/final-private-prep/credcheck-build-inputs.py` (`#913`) | Exact match (`1fe9abe5...`) |
| 11–15 | `56–60` | `duckdb_fdw` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `v2.0.2` (`4c444d19f80e`) | `scripts/final-private-prep/duckdb-fdw-build-inputs.py` (`#922`) | Exact match (`b641895f...`) |
| 16–20 | `71–75` | `index_advisor` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `v0.2.1` (`b41d1f5f42f8`) | `scripts/final-private-prep/index-advisor-build-inputs.py` (`#875`) | Exact match (`ee757798...`) |
| 21–25 | `76–80` | `ip4r` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `2.4.3` (`261341b1a411`) | `scripts/final-private-prep/ip4r-build-inputs.py` (`#908`) | Exact match (`81fbc2d1...`) |
| 26–30 | `91–95` | `pg_background` | `15, 16, 17, 18, 19` (`15.20`–`19.0`) | `v2.0.5` (`989b0b453a7c`) | `scripts/final-private-prep/background-build-inputs.py` (`#900`) | Exact match (`8dd88b71...`) |

## Pack Contents
1. `README.md` — Summary, 30-slot roster, overlap audit, and governance boundaries.
2. `ordinary180-batch1-30-tickets.jsonl` — 30 per-slot direct-input tickets (frozen `095ebfc6` pins, `aadcc623` clean verification, `#1076`/`#1191` provenance, SDK pins, apply steps, verification criteria, non-fabricated `null` operator receipts).
3. `ordinary180-batch1-30-audit.json` — Machine-readable summary, source ledger SHA-256 hashes, overlap exclusion audit, and numerator projection.
4. `test_ordinary180_batch1_30_pack.py` — Offline `unittest` suite (`5/5 PASS`).

## Governance
- Draft PR to `pgextwin/pgextwin-build-staging` (`base: main`) only.
- No formal inclusion, publication, signing, merging, mark-ready, workflow dispatch, repo mutation, external/upstream submission, `#930` NOTICE-bound ready restart, priority-12 re-run, or safety-pack mass production.
