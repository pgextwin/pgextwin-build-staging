# 非収録実表示 公開可能切り出し補完（8/29 → 12/29、+4件）

## 位置づけ・ガバナンス
- **対象バッチ（+4件）**: `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`
- **分子増分（現行実表示基準）**: **非収録実表示 `8/29 → 12/29`（+4件）**
  - 現行 `pgextwin/catalog` `site/data/not-included.json` の `cli-unsupported` 8件（`pgroonga`, `pg_lockout`, `pg_prohibit_commands`, `pgagent`, `edb_language_pack`, `asp_bluefin`, `postgresql_minor_updates`, `edb_commercial_tools`）を基準とし、公開一次資料（`pgextwin/catalog` `docs/windows-candidate-intake-20261218.md` の「Reviewed but not registered」節および各上流リポジトリ）で裏付けられる未カバー4件を公開可能フィールド（`id`, `displayName`, `reason`, `lastReviewed`, `officialUrl`, `officialLabel`）のみで切り出し補完。
- **`pg_stat_kcache` の扱い確定（公開可能範囲）**:
  - `pg_stat_kcache`（公式リンク: https://github.com/powa-team/pg_stat_kcache/releases/tag/REL2_3_2 、最終確認日: `2026-12-26`）は中央配布対象外（`kcacheNotCentral: true`）として確定済み（Windows 環境では CPU 計測のみでディスク I/O 統計が `NULL` となる制約および製品梱包・第三者通知未承認）。
  - 既にドラフトPR `#813` にて `not-included-pending-windows-or-scope-review` へ収録済みのため、本PRではファイル・項目の重複計上を行わず、確定参照（`alreadyCoveredInPr: 813`）として明記します。
- **非実施事項**: マージ・正式収録・公開・署名・dispatch・上流への実送信・私的マスタの転記／捏造・検証器硬化・メタ集計・NOTICE束縛readyバッチの再開は一切行いません。

## 重複確認結果
- **現行 `pgextwin/catalog` `site/data/not-included.json`（13件: `cli-unsupported` 8件 + `official-not-adopted-self-built` 5件）**: 重複 0 件
- **既存 open PR（`#627`, `#679` [+6: `oracle_fdw`, `pg_crash`, `pg_sphere`, `pg_trickle`, `pgrouting`, `postgis`], `#681` [+4: `hll`, `ip4r`, `pg_uuidv7`, `semver`], `#728`, `#813` [+3: `pg_stat_kcache`, `documentdb`, `periods`]）**:
  - `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids` の4件はいずれの既存 open PR とも **重複 0 件**（`periods` は `#813` で既カバーのため本バッチから除外済み）。

## 新規補完対象一覧（4件: `8/29 → 12/29`）

| # | id | 表示名 | 公式リンク | 最終確認日 | 公開可能理由（要約） |
|---|---|---|---|---|---|
| 1 | `pg_jsonschema` | `pg_jsonschema` | https://github.com/supabase/pg_jsonschema/releases/tag/v0.3.4 | `2026-12-26` | Apache-2.0。Rust/pgrx 0.16.1 ベースで PG19 feature 未対応かつ Windows 実ビルド・推移的依存閉包が未検証のため非収録。 |
| 2 | `sqlite_fdw` | `sqlite_fdw` | https://github.com/pgspider/sqlite_fdw/tree/v2.5.0 | `2026-12-26` | v2.5.0 の README は PG15–17 対象、Windows プロジェクトは v141＋静的 vcpkg SQLite、PG18/19 対応 PR #118 が未マージのため非収録。 |
| 3 | `icu_ext` | `icu_ext` | https://github.com/dverite/icu_ext/tree/v1.11.0 | `2026-12-26` | PostgreSQL ライセンス系。ICU を直接リンクする構成であり、PG メジャー別の EDB Windows ICU ABI・データ DLL・通知要件が未確立のため非収録。 |
| 4 | `pg_hashids` | `pg_hashids` | https://github.com/iCyberon/pg_hashids | `2026-12-26` | MIT。control は 1.3（最新タグ v1.2.1）だが README のテスト記載は PG 9.5/9.6 のみで、PG15–19 対応マトリクスおよび 1.3 リリースが未確認のため非収録。 |

## 未確認事項（捏造禁止による明示）
1. 29件非公開マスタ上での各項目（`pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`）の正確な行IDおよび29件枠との1対1対応関係は、非公開マスタ未参照のため `UNCONFIRMED_PRIVATE_MASTER_LOOKUP_REQUIRED` と明記します。
2. 既存ドラフトPR `#679`・`#681`・`#813` の未マージ分と統合した際の最終29件確定および本番 `pgextwin/catalog` `site/data/not-included.json` への反映は、オーナー承認・統合フェーズ待ちです。
