# PR `#2124` 対 PR `#2123` 前提条件表 独立突き合わせ検証結果

- **検証対象**: PR `#2124`（HEAD `03d66e7eb90e2e0ad5d96473f6a0092ee443499d`）
- **照合基準**: PR `#2123`（HEAD `0e77f75d1f388070e4cb1d383d615ee83077e992`）および `pgextwin/catalog` `ea8a8715b4ecfb2584d6df335e077994287a4fce`
- **判定**: **PASS（満たす 6/6・不足 0件、sourceCandidates HEAD 一致 17/17）**
- **境界条件**: `candidateOnly=true` / `ownerSelectionConfirmed=false` / `formalInclusion=false` / `formalPublication=false` / `addsNewDenominatorsOrGates=false`

## 前提条件6項目の突き合わせ内訳

| 前提条件ID（`#2123`） | 判定 | `#2124` での充足根拠・実測結果 |
| :--- | :--- | :--- |
| `build_extension_directories_disjoint` | **満たす** | `buildOverlay` で `#2117`（`extensions/{semver,pgsodium}`）と `#2118`（`extensions/wrappers`）の重複0を確認し、Phase B1/B2 と C-formal を独立適用。 |
| `catalog_pages_deploy_yml` | **満たす** | Phase A で `#2105 → #2106 → #2110 → #2107` を固定。隔離 catalog での `git apply --check` / `git apply` が衝突0で通過。 |
| `catalog_build_site_py` | **満たす** | Phase A で `#2110` を先行適用後、Phase B1/B2/C-formal は `apply-numeric-edits.py` が `#2110` 適用後 preimage SHA-256 照合付きで `tools/site/build_site.py` を段階更新（実測 PASS）。 |
| `catalog_registry_and_fixed_counts_serialization` | **満たす** | B1（`semver`）→ B2（`pgsodium`）→ C-candidate（`#2119` 任意・正式収録時はスキップ＆再混入禁止）→ C-formal（別ベースライン `ea8a8715` で `#2121` `prepare.py` 実行 → `compose-keyed-overlay.py` で `wrappers` レコードのみ post-B2 へ合成＋`numeric-edits.json` で12ファイル再ベースライン）により完全解消。 |
| `catalog_cli_e2e_asset_count_369` | **満たす** | `numeric-edits.json` が `.github/workflows/cli-production-e2e.yml`（L7/L53/L54）を `369/343 → 373/347 (semver) → 374/348 (pgsodium) → 378/352 (wrappers)` へ段階追従（実測 PASS）。 |
| `track3_internal_dependency_chain` | **満たす** | Phase C-formal で `#2118` 本番 build 適用後の commit/manifest blob＋実 Release 4アセット＋`#2122` `reviewedSite` 断片 → `#2121` `prepare.py` → `compose-keyed-overlay.py` の順序を明示。 |

## 隔離 catalog 実測再現
- Phase A（`#2105 → #2106 → #2110 → #2107`＋`inventory-cohort-compat.patch`＋`build_site.py`＋`--check`＋`test_inventory_consistency.py`）: **PASS**
- `apply-numeric-edits.py` 3段階直列適用（`semver` 12ファイル → `pgsodium` 12ファイル → `wrappers` 12ファイル）: **全段階 PASS**
