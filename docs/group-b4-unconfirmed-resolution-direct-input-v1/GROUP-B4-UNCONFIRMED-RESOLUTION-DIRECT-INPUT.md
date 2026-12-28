# Group B4（5件）正式候補計上に向けた未確定事項 確定入力（direct input v1）

- **対象拡張（5件）**: `pg_graphql` / `pg_jsonschema` / `vectorscale` / `wrappers` / `zombodb`
- **進捗増分**: Group B4 未確定事項 確定入力 `0/5 → 5/5`（各 `0/1 → 1/1`、+5）。正式なグループB候補数（`14/26`）および正式収録・公開（`0/5`）は不変。
- **既存PRとの非重複**:
  - 公開文面直接入力（`staging PR #1837`）
  - B4構成部品・ビルド可否調査（`staging PR #1763`）
  - Rust B4 クレートライセンス棚卸し（`staging PR #1784`）および `vectorscale` 固定生成 lock 補完（`staging PR #1859`）
  - 各候補の単枠 Windows プローブ PR（`#1778/#1798/#1803/#1807`, `#1776/#1801/#1806/#1810`, `#1777/#1804/#1809/#1816`, `#1836/#1847/#1851/#1852/#1854`）
  - これら既存 PR の成果物を再入力せず、正式候補計上・カタログ反映に向けた確定済み入力・EN/JA 適用可能文言・適用手順・未確定事項（確定条件・確認先）を 1 バンドルに整理する。
- **状態フラグ**: `draftOnly: true` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 確定済み事実の一覧（公開情報・既存 staging PR・catalog 実測）

| 拡張 | 上流リポジトリ（公式URL） | 固定タグ / commit | ライセンス | Rust / `pgrx`・lock | 確認済み Windows プローブ状況 | `registry/current.json` | `site/data/not-included.json`（`main` / `PR #33`） |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `pg_graphql` | `https://github.com/supabase/pg_graphql` | `v1.6.3` / `b0f17eb181ada671a6902a429796a7cee5c49d1d` | Apache-2.0 | `pgrx =0.19.2`, lock `282` crates（`#1784` 全量計測） | PG 15 (`#1807` Run `52349683514`), PG 16 (`#1803` Run `52346901342`), PG 17 (`#1778` Run `52340287373`), PG 18 (`#1798` Run `52343612956`) いずれも `success` | 未収録 | 未掲載（削除不要） |
| `pg_jsonschema` | `https://github.com/supabase/pg_jsonschema` | `v0.3.4` / `cbe74b570d38aa0c4d42914e7a118bcb3adaee7a` | Apache-2.0 | `pgrx 0.16.1`, lock `269` crates（`#1784` 全量計測） | PG 15 (`#1810` Run `52352562033`), PG 16 (`#1806` Run `52349242685`), PG 17 (`#1776` Run `52342502024`), PG 18 (`#1801` Run `52345836529`) いずれも `success` | 未収録 | **掲載あり**（`lastReviewedOn: 2026-12-21`, `PR #33` 分類 `in-progress`）→ **正式収録時に削除必須** |
| `vectorscale` | `https://github.com/timescale/pgvectorscale` | `0.9.1` / `9d9851ce9966f01cdbbdc80e510d4938e3cd26bf` | PostgreSQL | `pgrx =0.16.1`, 上流 `Cargo.lock` なし（生成 lock `306` crates, `#1859` 全量計測） | PG 15 (`#1816` Run `52355376615`), PG 16 (`#1809` Run `52352033734`), PG 17 (`#1777` Run `52344440991`), PG 18 (`#1804` Run `52348674193`) いずれも `success` | 未収録 | 未掲載（削除不要） |
| `wrappers` | `https://github.com/supabase/wrappers` | `v0.6.4` / `1f5b3f6905bd5b2c5d0299957c374994297cf373` | Apache-2.0 | `pgrx =0.19.2`, lock `1010` crates（B4 最大） | Auth0 FDW フィクスチャ単枠: PG 17 (`#1847` Run `52373730604`), PG 18 (`#1836` Run `52366182325`), 実験 PG 19 (`#1854` Run `52386324844`) `success` / PG 15 (`#1852` Run `52375209591`), PG 16 (`#1851` Run `52375201983`) `cancelled` | 未収録 | 未掲載（削除不要） |
| `zombodb` | `https://github.com/zombodb/zombodb`（`archived: true`） | `v3000.2.8` / `1da7dd583e83783d2f7d4e74075c49ee23ab8d0a` | Apache-2.0 (`LICENSE.md`) | `pgrx 0.13.1`, lock `322` crates（PG 13–15 のみ） | 未実施（上流アーカイブ済み・PG 15 限定方針により現行対象外） | 未収録 | **掲載あり**（`lastReviewedOn: 2026-12-28`, `PR #33` 分類 `out-of-scope`）→ **据え置き維持** |

---

## 2. 適用可能な確定文言（EN / JA）

### 2.1 `pg_graphql`
- **ライセンス・静的リンク告知（EN）**:
  > `pg_graphql` is distributed under the Apache License 2.0. Rust crate dependencies statically linked into the Windows extension DLL are listed with their applicable license texts and notices in `THIRD-PARTY-NOTICES.md` included in the package.
- **ライセンス・静的リンク告知（JA）**:
  > `pg_graphql` は Apache License 2.0 のもとで配布されています。Windows 向け拡張 DLL に静的リンクされる Rust クレート依存のライセンス全文および著作権表示は、パッケージ同梱の `THIRD-PARTY-NOTICES.md` に記載しています。
- **`not-included.json` 同期方針**: 現在 `site/data/not-included.json` に未掲載のため、正式収録時の削除作業は不要。

### 2.2 `pg_jsonschema`
- **ライセンス・静的リンク告知（EN）**:
  > `pg_jsonschema` is distributed under the Apache License 2.0. Rust crate dependencies statically linked into the Windows extension DLL are listed with their applicable license texts and notices in `THIRD-PARTY-NOTICES.md` included in the package.
- **ライセンス・静的リンク告知（JA）**:
  > `pg_jsonschema` は Apache License 2.0 のもとで配布されています。Windows 向け拡張 DLL に静的リンクされる Rust クレート依存のライセンス全文および著作権表示は、パッケージ同梱の `THIRD-PARTY-NOTICES.md` に記載しています。
- **`not-included.json` 同期説明（EN）**:
  > Upon formal inclusion of `pg_jsonschema` in `registry/current.json`, remove the `pg_jsonschema` entry from `site/data/not-included.json` in the same catalog update so the included catalog and the non-included list remain consistent.
- **`not-included.json` 同期説明（JA）**:
  > `pg_jsonschema` を `registry/current.json` に正式収録する際は、同一のカタログ更新で `site/data/not-included.json` から `pg_jsonschema` の項目を削除し、収録済み一覧と非収録一覧の整合性を維持します。

### 2.3 `vectorscale`
- **ライセンス・依存前提告知（EN）**:
  > `vectorscale` (`pgvectorscale`) is distributed under the PostgreSQL License and requires `pgvector` at runtime (`CREATE EXTENSION vectorscale CASCADE;`). Rust crate dependencies statically linked into the Windows extension DLL are listed in `THIRD-PARTY-NOTICES.md` included in the package.
- **ライセンス・依存前提告知（JA）**:
  > `vectorscale`（`pgvectorscale`）は PostgreSQL License のもとで配布されており、実行時に `pgvector` が必要です（`CREATE EXTENSION vectorscale CASCADE;`）。Windows 向け拡張 DLL に静的リンクされる Rust クレート依存のライセンス表示は、パッケージ同梱の `THIRD-PARTY-NOTICES.md` に記載しています。
- **`not-included.json` 同期方針**: 現在 `site/data/not-included.json` に未掲載のため、正式収録時の削除作業は不要。

### 2.4 `wrappers`
- **ライセンス・構成範囲告知（EN）**:
  > `wrappers` (Supabase Wrappers) is distributed under the Apache License 2.0. Enabled Foreign Data Wrapper features and statically linked Rust crate notices are documented in the package metadata and `THIRD-PARTY-NOTICES.md`.
- **ライセンス・構成範囲告知（JA）**:
  > `wrappers`（Supabase Wrappers）は Apache License 2.0 のもとで配布されています。有効化された Foreign Data Wrapper 機能の範囲および静的リンクされた Rust クレート依存のライセンス表示は、パッケージメタデータと同梱の `THIRD-PARTY-NOTICES.md` に記載しています。
- **`not-included.json` 同期方針**: 現在 `site/data/not-included.json` に未掲載のため、正式収録時の削除作業は不要。

### 2.5 `zombodb`
- **現行非収録（`out-of-scope`）維持説明（EN）**:
  > `ZomboDB` remains listed under `out-of-scope` in `site/data/not-included.json` because the upstream repository is archived (`v3000.2.8`, 2025-03-01) and supports only PostgreSQL 12–15 (`pgrx 0.13.1`), and pgextwin does not include extensions limited solely to PostgreSQL 15. Inclusion will be reconsidered only if upstream development resumes or PostgreSQL 16+ support is added.
- **現行非収録（`out-of-scope`）維持説明（JA）**:
  > `ZomboDB` は上流リポジトリがアーカイブ済み（`v3000.2.8`、2025-03-01）かつ PostgreSQL 12〜15（`pgrx 0.13.1`）のみの対応であり、pgextwin では PostgreSQL 15 限定の収録を行っていないため、`site/data/not-included.json` の `out-of-scope` として据え置きます。開発再開または PostgreSQL 16 以降への対応が加わった場合のみ収録を再検討します。

---

## 3. `pgextwin/catalog` 対象ファイルと適用手順（オーナー承認・正式ビルド完了後）

1. **`registry/current.json`**: 承認・署名済みの拡張のみエントリを追加（`version`・`packagingRevision`・対応 PG 枠・アセット URL・SHA-256・署名付き install grant を確定値で記入）。
2. **`site/data/not-included.json`**:
   - `pg_jsonschema` を正式収録する場合は、同一 PR で `pg_jsonschema` 項目を削除する。
   - `pg_graphql`・`vectorscale`・`wrappers` は未掲載のため変更不要。
   - `zombodb` は現行方針どおり `out-of-scope` を維持する（昇格承認時のみ削除）。
3. **`site/data/package-limitations.json`**（該当がある場合のみ）: `vectorscale` の `pgvector` 前提、`wrappers` の有効 FDW 範囲、または PG 19 非対応等の制限注記が必要な場合のみ追加する。
4. **公開前チェックリスト**:
   - 全対象拡張で最終配布閉包（actual distributed closure）に基づく `THIRD-PARTY-NOTICES.md` および OR ライセンス選択・scope 確認が完了していること。
   - 採用版・`packagingRevision`・対応 PG メジャー範囲・アセット URL・SHA-256・署名付き install grant が正式ビルド成果物と 1 対 1 一致すること。
   - `pg_jsonschema` 収録時に `not-included.json` から重複削除されていること。

---

## 4. 未確定事項（未確定・確定条件・確認先）

### 4.1 `pg_graphql`
1. **配布閉包ベース（actual distributed closure）のライセンス通知確定と OR ライセンス選択・scope 確認**
   - 確定条件: `#1784` の lock 全体棚卸し（282 crates）から、Windows x64 配布 DLL に実際にリンクされる依存閉包での `THIRD-PARTY-NOTICES.md` 生成および choice / scope / expression 要確認項目の解決完了
   - 確認先: 最終配布 ZIP・ライセンス確認記録・オーナー承認
2. **確定対応 PostgreSQL メジャーバージョン範囲（PG 15–18 承認および PG 19 要否）**
   - 確定条件: PG 15–18 プローブ通過（`#1778/#1798/#1803/#1807`）に基づく採用枠の確定、および上流 PG 19 未対応に対する `package-limitations.json` 注記要否のオーナー承認
   - 確認先: staging プローブ証跡・オーナー承認記録
3. **正式採用バージョン・`hasPatches`・`packagingRevision`**
   - 確定条件: 正式ビルドワークフローでの採用版（`v1.6.3` 維持可否）・パッチ有無・`packagingRevision` のオーナー承認
   - 確認先: 正式ビルドワークフロー・オーナー承認記録
4. **正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant**
   - 確定条件: `pgextwin/build` での正式ビルド・署名・リリース公開完了
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 4.2 `pg_jsonschema`
1. **配布閉包ベース（actual distributed closure）のライセンス通知確定と OR ライセンス選択・scope 確認**
   - 確定条件: `#1784` の lock 全体棚卸し（269 crates）から、Windows x64 配布 DLL に実際にリンクされる依存閉包での `THIRD-PARTY-NOTICES.md` 生成および choice / scope / expression 要確認項目の解決完了
   - 確認先: 最終配布 ZIP・ライセンス確認記録・オーナー承認
2. **確定対応 PostgreSQL メジャーバージョン範囲（PG 15–18 承認および PG 19 未対応注記）**
   - 確定条件: PG 15–18 プローブ通過（`#1776/#1801/#1806/#1810`）に基づく採用枠の確定、および `not-included.json` に記載されていた PG 19 未対応の扱い（`package-limitations.json` 記載要否）のオーナー承認
   - 確認先: staging プローブ証跡・オーナー承認記録
3. **`site/data/not-included.json` からの削除適用タイミング**
   - 確定条件: `pg_jsonschema` の `registry/current.json` 正式収録 PR との同時適用確認
   - 確認先: `pgextwin/catalog` 正式収録 PR
4. **正式採用バージョン・`hasPatches`・`packagingRevision`・公開アセット一式**
   - 確定条件: 正式ビルド・署名・リリース公開完了およびオーナー承認
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 4.3 `vectorscale`
1. **配布閉包ベースのライセンス通知確定および固定 `Cargo.lock` の正式ビルド運用確定**
   - 確定条件: `#1859` の 306 クレート棚卸し（lock SHA-256 `d3102a987dc5c94c66436f39bcfb333c5189aed428adde7e3797e2afa7bc6e3e`）に基づき、Windows x64 配布閉包での `THIRD-PARTY-NOTICES.md` 生成・choice(6) / scope(7) / expression(8) 確認および正式ビルドでの lock 固定方法のオーナー承認
   - 確認先: `#1859` 棚卸し結果・最終配布 ZIP・オーナー承認
2. **確定対応 PostgreSQL メジャーバージョン範囲と `pgvector` 併用注記要否**
   - 確定条件: PG 15–18 プローブ通過（`#1777/#1804/#1809/#1816`）に基づく採用枠の確定、および `pgvector` 前提・PG 19 未対応の `package-limitations.json` 記載要否のオーナー承認
   - 確認先: staging プローブ証跡・オーナー承認記録
3. **正式採用バージョン・`hasPatches`・`packagingRevision`・公開アセット一式**
   - 確定条件: 正式ビルド・署名・リリース公開完了およびオーナー承認
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 4.4 `wrappers`
1. **正式配布に含める FDW feature 構成範囲の確定**
   - 確定条件: 現行プローブの Auth0 FDW 単体フィクスチャから、正式収録で有効化する FDW feature 群と除外 FDW のオーナー決定
   - 確認先: オーナー判断・`wrappers` ビルド設定
2. **PG 15 / PG 16 プローブ完了および確定対応 PostgreSQL メジャーバージョン範囲（PG 15–19）**
   - 確定条件: `cancelled` 状態の PG 15（`#1852`）・PG 16（`#1851`）プローブ再実行 PASS、および実験的 PG 19（`#1854`）を含む採用枠のオーナー承認
   - 確認先: staging プローブ PR（`#1836/#1847/#1851/#1852/#1854`）・オーナー承認
3. **1010 クレート規模（採用 FDW 閉包）のライセンス棚卸しと `THIRD-PARTY-NOTICES.md` 確定**
   - 確定条件: 確定した FDW feature 集合に対する全依存クレート棚卸し・GPL/AGPL 非混入確認・`THIRD-PARTY-NOTICES.md` 生成完了
   - 確認先: ライセンス棚卸し PR・最終配布 ZIP
4. **`package-limitations.json` 要否および正式採用バージョン・公開アセット一式**
   - 確定条件: 有効 FDW 範囲・制限注記の確認、正式ビルド・署名・リリース公開完了
   - 確認先: `pgextwin/build` 正式リリース・`registry/current.json`

### 4.5 `zombodb`
1. **上流開発再開・PG 16 以降対応の有無、または PG 15 限定非収録方針の変更有無**
   - 確定条件: `zombodb/zombodb` のアーカイブ解除および PG 16+ 対応リリース、またはオーナーによる PG 15 限定収録方針の改定
   - 確認先: `https://github.com/zombodb/zombodb` 公式リリース・オーナー判断
2. **将来昇格する場合の Windows 候補ビルド検証・ライセンス通知・公開アセット一式**
   - 確定条件: 上記前提解消後の Windows x64 候補ビルド PASS・`THIRD-PARTY-NOTICES.md` 確定・正式署名・`not-included.json` からの削除承認
   - 確認先: 将来の候補 PR・`pgextwin/build`・オーナー承認
