# `wrappers` 対応中 10 件目追加登録 直接入力パック（ドラフト）

- **ステータス**: staging ドラフト直接入力（**未公開・未マージ・未署名・正式収録なし・上流未送信・workflow_dispatch なし**）
- **進捗管理**: 内部 direct-input `0/1 → 1/1`（親項目「非収録ページ分類 `0/1`」「対応中一覧公開 `0/1`」はいずれも公開適用まで不変）
- **前提アンカー**:
  - `staging#1833`（HEAD `a6f5ca18043701b0e00a12f34acb783f52a830f2`）: 非収録 4 分類 `9 / 7 / 5 / 9 = 30 件`（`pgagent` は `out-of-scope`）
  - `staging#1834`（HEAD `6df9e4ab36eaaeb725f98d82c553cbdb22536646`）: 対応中 9 件＋`wrappers` 対応中維持メモ、`catalog#32` 先行マージ済み（`146be91bf9c7f8f3546b58daefffd40d85f5ee90`）
  - **オーナー決定 2A（2026-12-29 13:14 JST）**: `wrappers` は今回見送り・対応中維持とし、対応中 10 件目として登録する（内部保留理由や私的情報は公開文面へ一切出さない）。

## 1. 件数整合サマリー（30 → 31 件）

| カテゴリ ID | 見出し（JA） | Heading（EN） | 旧件数 (`#1833`) | 新件数（`wrappers` 追加後） |
|---|---|---|---:|---:|
| `in-progress` | 対応中 | In progress | 9 | **10** |
| `planned` | 対応予定（返事・リリース待ち） | Planned (awaiting upstream response or release) | 7 | **7** |
| `ineligible-by-terms` | 条件により収録不可 | Not eligible under current terms | 5 | **5** |
| `out-of-scope` | 対象外 | Out of scope | 9 | **9** |
| **合計** | **全 4 分類合計** | **Total** | **30** | **31** |

## 2. 追加登録エントリ（`site/data/not-included.json` 形式）

- **`id`**: `wrappers`
- **`displayName`**: Supabase Wrappers（wrappers） / Supabase Wrappers (wrappers)
- **`category`**: `in-progress`
- **公開理由文面（JA）**: 複数の外部データラッパーを提供する拡張機能群です。Windows x64 向けのビルド構成および依存関係の検証を現在進めています。
- **Public Reason Copy (EN)**: A suite of foreign data wrapper extensions for PostgreSQL. Windows x64 build configuration and dependency verification are currently in progress.
- **`officialUrl`**: https://github.com/supabase/wrappers
- **`lastReviewedOn`**: `2026-12-29`

## 3. 対応中 10 件 ID 一覧（`pgagent` 不在・`wrappers` 在籍）

1. `pg_uuidv7`
2. `hll`
3. `pg_jsonschema`
4. `sqlite_fdw`
5. `icu_ext`
6. `pg_hashids`
7. `pg_statsinfo`
8. `pg_similarity`
9. `pgsodium`
10. `wrappers`（今回追加・10件目）

## 4. 公開文面更新（EN / JA）

### 非収録ページ（31 件）
- **JA リード**: 現在 pgextwin の Windows x64 カタログに収録していない 31 件の拡張機能・関連項目について、現在の対応状況および収録可否の観点から 4 つの分類に整理して掲載しています。
- **JA 件数サマリー**: 合計 31 件（対応中 10 件／対応予定 7 件／条件により収録不可 5 件／対象外 9 件）。
- **EN Lead**: This page lists 31 PostgreSQL extensions and related items that are not currently included in the pgextwin Windows x64 catalog, grouped into four categories by current status and eligibility.
- **EN Count Summary**: Total: 31 items (In progress: 10 / Planned: 7 / Not eligible under current terms: 5 / Out of scope: 9).

### 対応中一覧ページ（10 件）
- **JA 件数表示**: `対応中: 10 件` / **タイトル**: `対応中の拡張機能一覧 — pgextwin`
- **EN Count Display**: `10 extensions currently in progress` / **Title**: `Extensions in Progress — pgextwin`

## 5. `pgextwin/catalog#33` 適用対象ファイル

| 対象ファイル | 変更内容 |
|---|---|
| `site/data/not-included.json` | pgagent を out-of-scope へ移行した上で、wrappersCatalogEntry を items に追加（合計 30 -> 31 件、10/7/5/9）。正式収録確定分 k 件がある場合は同時控除。 |
| `site/data/in-progress-candidate.json` | expectedCount=10, actualCount=10 とし、inProgressIds を pgagent 除外・wrappers 追加の 10 ID へ同期。 |
| `site/en/not-included.html & site/ja/not-included.html` | python3 tools/site/build_site.py で 10/7/5/9＝31 件へ再生成。 |
| `docs/website/in-progress-candidate/en/in-progress.html & docs/website/in-progress-candidate/ja/in-progress.html` | python3 tools/site/render_in_progress_candidate.py で対応中 10 件（wrappers 含む・pgagent 不在）へ再生成。 |
| `tools/site/test_not_included_classification.py & tools/site/test_in_progress_candidate.py` | 期待件数を 10/7/5/9=31 および対応中 10 件（wrappers 在籍・pgagent 不在）へ更新し、unittest と build_site.py --check 全件 PASS を確認。 |

## 6. 未確認項目

1. 未確認: 公開適用時点での正式収録確定分 k 件の同時控除後件数（本ドラフトは控除前ベースライン 31 件・対応中 10 件を定義）
2. 未確認: https://github.com/supabase/wrappers を含む全 31 件の officialUrl に対する公開直前 HTTP 疎通確認
3. 未確認: catalog PR #33 の本番マージ・公開承認日時（オーナー最終承認待ち）
