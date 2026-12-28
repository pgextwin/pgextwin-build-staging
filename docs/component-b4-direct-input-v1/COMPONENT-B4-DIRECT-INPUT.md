# 構成部品条件グループB（B4 5件）直接入力バンドル

- 対象: `pg_graphql` / `pg_jsonschema` / `vectorscale` / `wrappers` / `zombodb`（5件）
- 進捗対象: `B直接入力 15/26 → 20/26`（B4: `0/5 → 5/5`）
- 状態フラグ: `sent: false` / `approved: false` / `published: false` / `dispatched: false`
- グループ件数（個別名非開示）: A `8` / B `26` / C `12` / D `2` = 計 `48`（本資料で扱うのは B4 の 5 件のみ）
- 上流実測日: `2026-12-28`（GitHub API・各タグの `Cargo.toml` / `Cargo.lock` / `LICENSE` 直接参照）

## 1. 一覧・固定バージョン・pgrx・crate数・初回 dispatch 枠

| 拡張 | 上流リポジトリ | 固定タグ | 固定 commit SHA | ライセンス | `pgrx` 版 | 対応 PG 版 | `Cargo.lock` crate数 | 初回 dispatch 枠 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pg_graphql` | `supabase/pg_graphql` | `v1.6.3` | `b0f17eb181ada671a6902a429796a7cee5c49d1d` | Apache-2.0 | `=0.19.2` | `pg14`–`pg18`（既定 `pg18`） | `282` | `PG 17 x64` |
| `pg_jsonschema` | `supabase/pg_jsonschema` | `v0.3.4` | `cbe74b570d38aa0c4d42914e7a118bcb3adaee7a` | Apache-2.0 | `0.16.1` | `pg13`–`pg18`（既定 `pg16`） | `269` | `PG 17 x64` |
| `vectorscale` | `timescale/pgvectorscale` | `0.9.1` | `9d9851ce9966f01cdbbdc80e510d4938e3cd26bf` | PostgreSQL | `=0.16.1` | `pg14`–`pg18`（既定 `pg18`） | 未同梱（ビルド時生成） | `PG 17 x64` |
| `wrappers` | `supabase/wrappers` | `v0.6.4` | `1f5b3f6905bd5b2c5d0299957c374994297cf373` | Apache-2.0 | `=0.19.2` | `pg13`–`pg18`（既定 `pg15`） | `1010` | `PG 17 x64`（代表FDW単位で分割検証推奨） |
| `zombodb` | `zombodb/zombodb`（`archived: true`） | `v3000.2.8` | `1da7dd583e83783d2f7d4e74075c49ee23ab8d0a` | Apache-2.0（`LICENSE.md`） | `0.13.1` | `pg13`–`pg15` のみ（既定 `pg14`） | `322` | `PG 15 x64`（新規現行ライン対象外候補） |

## 2. 共通: リンク形態とライセンス通知の機械生成方法

- **リンク形態**: 5件とも Rust / `pgrx` による `cdylib` 構成で、依存 Rust クレートは拡張 DLL へ**静的リンク**される。
- **通知条件**: 拡張本体のライセンスファイル（Apache-2.0 / PostgreSQL）に加え、静的リンクされた全依存クレートの著作権・ライセンス全文（および Apache-2.0 の `NOTICE` 該当分）を `THIRD_PARTY_NOTICES.txt`（または `.html`）として配布 ZIP に同梱する。
- **機械生成手順（共通パイプライン）**:
  1. 対象ターゲット `x86_64-pc-windows-msvc` と対象 PG feature を指定した状態で、`cargo about generate --target x86_64-pc-windows-msvc --no-default-features --features pg17`（または `cargo license --json` / `cargo deny check licenses`）を実行し、実リンク依存のみのライセンス通知を機械生成する。
  2. `Cargo.lock` がリポジトリに同梱されていない `vectorscale` は、CI ビルド開始時に `cargo generate-lockfile` で lockfile を確定・保存した後に上記コマンドを実行し、生成時の lockfile SHA-256 を証跡として残す。
  3. 生成された通知に GPL/AGPL 系クレート（例外なし）が混入していないことを `cargo deny check licenses` で自動検査する。
- **Rust / `pgrx` の Windows 対応状況（共通）**:
  - `pgrx` 0.16.1 / 0.19.2 とも上流主検証は Linux/macOS 中心だが、MSVC ツールチェーン + `--no-default-features --features pg17` 指定での単枠ビルド可否を検証することで、`bindgen`（libclang）・`cargo-pgrx` 一致条件・Unix 固有クレートの有無を切り分けられる。
  - `pgrx` バージョンが `0.19.2`（`pg_graphql` / `wrappers`）、`0.16.1`（`pg_jsonschema` / `vectorscale`）、`0.13.1`（`zombodb`）の3系統に分かれるため、runner 側では `cargo-pgrx` をバージョン別にキャッシュする。

## 3. 各件の要点とオーナー判断事項

### 3.1 `pg_graphql`（`supabase/pg_graphql` `v1.6.3`）
- `pgrx = "=0.19.2"`、`pg14`–`pg18` 対応、`Cargo.lock` `282` crates、Apache-2.0。
- 初回 dispatch 枠: `PG 17 x64`（`--no-default-features --features pg17`）。
- オーナー判断: **判断不要・着手可**（`wrappers` と同じ `pgrx 0.19.2` の先行検証に最適）。

### 3.2 `pg_jsonschema`（`supabase/pg_jsonschema` `v0.3.4`）
- `pgrx = "0.16.1"`、`pg13`–`pg18` 対応、`Cargo.lock` `269` crates、Apache-2.0。
- 初回 dispatch 枠: `PG 17 x64`（`--no-default-features --features pg17`）。
- オーナー判断: **判断不要・着手可**（`vectorscale` と同じ `pgrx 0.16.1` の先行検証に最適）。

### 3.3 `vectorscale`（`timescale/pgvectorscale` `0.9.1`）
- `pgrx = "=0.16.1"`、`pg14`–`pg18` 対応、PostgreSQL License。`Cargo.lock` はリポジトリ未同梱のため、ビルド時に生成・固定した上で `cargo-about` を回す。
- 実行前提として `pgvector` との併用確認が必要（スモークテストでは `pgvector` 導入済み環境での `CREATE EXTENSION vectorscale CASCADE;` を検証）。
- 初回 dispatch 枠: `PG 17 x64`。
- オーナー判断: **判断不要・着手可**（`pg_jsonschema` で `pgrx 0.16.1` の Windows 通過を確認後に実施推奨）。

### 3.4 `wrappers`（`supabase/wrappers` `v0.6.4`）
- `pgrx = "=0.19.2"`、`pg13`–`pg18` 対応、`Cargo.lock` `1010` crates（B4 最大）、Apache-2.0。
- 多数の FDW feature を持つモノレポのため、初回から全 feature 有効にするとビルド時間・推移依存・ライセンス監査が一気に膨張する。単枠検証では最小コア＋代表 1〜2 FDW feature に絞ってビルド通過と `cargo-about` 出力を確認する。
- 初回 dispatch 枠: `PG 17 x64`（feature 絞り込み版）。
- オーナー判断: **要判断**（初回検証に含める代表 FDW feature 群の範囲: (a) 最小コア＋代表2件程度に絞って段階拡大【推奨】 / (b) 既定全 feature を一括試行）。

### 3.5 `zombodb`（`zombodb/zombodb` `v3000.2.8`）
- **`archived: true`**（最終 push `2025-03-01`）。`pgrx = "0.13.1"`、`Cargo.lock` `322` crates、Apache-2.0（`LICENSE.md`）。
- **PG13–15 固定の扱い**: `Cargo.toml` 上 `pg13` / `pg14` / `pg15` のみ対応で、`pg16` / `pg17` / `pg18` feature は存在しない。上流アーカイブ済みのため PG16 以降への公式対応は見込めない。
- 現行主力ライン（PG 16〜18）では対象外候補とし、レガシー PG 15 向け需要がある場合のみ `PG 15 x64` で単枠検証する扱いとする。
- 初回 dispatch 枠: `PG 15 x64`（需要確認後のみ）。
- オーナー判断: **要判断**（(a) アーカイブ済み・PG13–15 固定のため現行ライン対象外として凍結【推奨】 / (b) PG 15 x64 限定で単枠ビルド検証を実施）。

## 4. 推奨着手順序

1. `pg_graphql`（`pgrx 0.19.2` 先行・判断不要）
2. `pg_jsonschema`（`pgrx 0.16.1` 先行・判断不要）
3. `vectorscale`（`pgrx 0.16.1`・`Cargo.lock` ビルド時生成・判断不要）
4. `wrappers`（`pgrx 0.19.2`・feature 範囲確定後）
5. `zombodb`（アーカイブ済み / PG13–15 固定のため凍結推奨・判断待ち）
