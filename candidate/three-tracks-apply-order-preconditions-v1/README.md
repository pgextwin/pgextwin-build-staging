# 判断待ち3系統 既存候補PR（#2104〜#2122）HEAD一覧・適用順序前提条件表

dot が準備中の「判断待ち3系統（候補5件＋EXE／`semver`・`pgsodium`／`wrappers` 1A）統合適用順序」を独立検証するための、現行候補PR群の実測スナップショットおよび前提条件表です。

- **境界条件**: `candidateOnly=true` / `ownerSelectionConfirmed=false` / `formalInclusion=false` / `formalPublication=false` / `addsNewDenominatorsOrGates=false`
- **基準本番 commit**:
  - `pgextwin/catalog` `main`: `ea8a8715b4ecfb2584d6df335e077994287a4fce`
  - `pgextwin/build` `main`: `99130932a5a98dd9cedf35667fa10f6e30b3e7a0`
  - `pgextwin/pgextwin-build-staging` `main`: `6e896d78685fd303e9d49f08eea10f59bbfc378f`
- **対象外（closed）**: `#2115`（`de33700e`、`state=closed` / `draft=false`）
- **staging 層ファイル競合**: オープン18 PR・全153組で **0件**

## 1. 適用対象PR HEAD一覧（オープン18件、実測 2027-01-01）

| PR | 系統 | 役割 | HEAD（短縮） | ファイル数 |
| :--- | :--- | :--- | :--- | ---: |
| `#2104` | 系統1（候補5件＋EXE） | `#2110` へ統合済 | `7ddfd496` | 4 |
| `#2105` | 系統1（候補5件＋EXE） | 直接適用入力（Pages / grant-feed pair） | `3f7751cb` | 2 |
| `#2106` | 系統1（候補5件＋EXE） | 直接適用入力（CLI exact release EXE） | `1ed2bb8b` | 4 |
| `#2107` | 系統1（候補5件＋EXE） | 直接適用入力（CLI production E2E 369件） | `cb9d76a5` | 4 |
| `#2108` | 系統1（候補5件＋EXE） | `#2110` へ統合済 | `ed6e087d` | 4 |
| `#2109` | 系統1（候補5件＋EXE） | リハーサル（`#2104`–`#2107`） | `2516e2cb` | 2 |
| `#2110` | 系統1（候補5件＋EXE） | 直接適用入力（`#2104`+`#2108` 統合サイト改修） | `f5573108` | 5 |
| `#2111` | 系統1（候補5件＋EXE） | 統合リハーサル | `86486346` | 3 |
| `#2112` | 系統1（候補5件＋EXE） | 適用ランブック（`#2105→#2106→#2110→#2107`） | `e638b0b8` | 2 |
| `#2113` | 系統2（`semver`・`pgsodium`） | `pgsodium` PG17 Windows 実測元 | `f197fffa` | 14 |
| `#2114` | 系統2（`semver`・`pgsodium`） | `semver` 0.43.0 PG16–19 実測元 | `a8e8821a` | 13 |
| `#2117` | 系統2（`semver`・`pgsodium`） | 直接適用入力（直列 build＋catalog handoff） | `523fb782` | 25 |
| `#2116` | 系統3（`wrappers` 1A） | FDW 判断入力・NOTICE handoff | `798821f4` | 2 |
| `#2118` | 系統3（`wrappers` 1A） | 直接適用入力（build 側 1A＋NOTICE 原本・4枠必須） | `4b3da899` | 10 |
| `#2119` | 系統3（`wrappers` 1A） | 直接適用入力（対応中表示文面のみ・件数無変更） | `73cae019` | 3 |
| `#2120` | 系統3（`wrappers` 1A） | 併用リハーサル（`#2118`+`#2119`） | `b939e0bd` | 3 |
| `#2121` | 系統3（`wrappers` 1A） | 直接適用入力（1A 承認後 catalog 在庫・件数更新） | `75f454f0` | 4 |
| `#2122` | 系統3（`wrappers` 1A） | 直接適用入力（`#2121` 向け `reviewedSite` 文面） | `65da7881` | 2 |

（40桁フル SHA は同ディレクトリの `preconditions-table.json` に記録）

## 2. 本番対象リポジトリ別の相互競合・適用順序前提条件

| 競合／依存ID | 対象リポジトリ | 関係PR | 共有パス | 競合 | 前提条件 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `build_extension_directories_disjoint` | `pgextwin/build` | `#2117`, `#2118` | なし | なし | `extensions/{semver,pgsodium}` と `extensions/wrappers` は完全分離。build 側ファイル競合なし。 |
| `catalog_pages_deploy_yml` | `pgextwin/catalog` | `#2105`, `#2110` | `.github/workflows/pages-deploy.yml` | あり | 系統1内は `#2112` ランブック順（`#2105 → #2106 → #2110 → #2107`）で解決済み。 |
| `catalog_build_site_py` | `pgextwin/catalog` | `#2110`, `#2121` | `tools/site/build_site.py` | あり | `#2121` は `#2110` 適用後パッチ互換テスト済み。`#2110` 先行 → `#2121` 後行が安全。 |
| `catalog_registry_and_fixed_counts_serialization` | `pgextwin/catalog` | `#2117`, `#2121`, `#2119` | `registry/current.json`, `site/data/{not-included,package-meta,package-categories,package-summaries-ja,package-limitations}.json` | あり | `#2121` は `OLD=(78,347,23,2)`・`in-progress=[pgsodium,wrappers]` 固定で fail-closed。`#2117` と `#2121` は同時適用不可（直列化＋後行側の再ベースライン必須）。`#2119` は未承認期間のみ有効で `#2121` 適用時は排他。 |
| `catalog_cli_e2e_asset_count_369` | `pgextwin/catalog` | `#2107`, `#2117`, `#2121` | `.github/workflows/cli-production-e2e.yml` | あり | `#2107` は現行 `369` 件基準。`#2117` または `#2121`（`+4` → `373`）で収録増加時は実コンパイル済み feed に合わせた期待件数更新が必要。 |
| `track3_internal_dependency_chain` | `build → catalog` | `#2118`, `#2122`, `#2121` | なし | なし（順序依存） | `#2121` は `#2118` の本番 build 適用後に得られる commit / manifest blob / 実 Release 4アセット、および `#2122` の `reviewedSite` 文面が入力前提。 |
