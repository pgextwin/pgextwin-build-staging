# グループA 3件（pg_stat_kcache・pg_uuidv7・pg_similarity）＋ odbc_fdw 正式公開用文面 直接入力（Draft Only）

> **Status**: Draft direct input only — **正式収録・公開・署名・マージ・上流送信は未実施です。** 既存カタログデータおよび候補 PR で確認できる事実のみを記載し、正式公開時に確定する版・対応 PG メジャー範囲・制約注記などは**「要確認」**として明記しています。

---

## 1. Website / Catalog 紹介文（EN / JA）

既存カタログ（`pgextwin/catalog`）の文体・分量（1〜2文、機能と前提を簡潔・客観的に記述）に合わせて作成しています。

### 1-1. `pg_stat_kcache`（新規正式収録候補 / category: `monitoring`）
- **EN**: A PostgreSQL extension that complements `pg_stat_statements` query statistics with OS-level CPU and I/O usage statistics.
- **JA**: `pg_stat_statements` が収集するクエリ統計を、OS レベルの CPU・I/O 統計情報で補完する PostgreSQL 拡張機能です。
- **確認済み出典**: `powa-team/pg_stat_kcache`（PostgreSQL License、PR `#1745` で `REL2_3_2` 照合済み、catalog PR `#32` 紹介文整合）。
- **公開前 要確認事項**:
  - 正式収録するバージョン／タグ・コミット
  - 対応 PostgreSQL メジャーバージョン範囲（PG 15–19 のうち対象枠）
  - Windows 環境における一部機能制限・OS 統計取得範囲（`package-limitations.json` 記載要否）
  - 互換パッチの有無・公式パッケージ公開日・SHA-256

### 1-2. `pg_uuidv7`（新規正式収録候補 / category: `data-types`）
- **EN**: A PostgreSQL extension that provides functions for generating UUIDv7 values.
- **JA**: PostgreSQL 上で UUIDv7 を生成するための関数を提供する拡張機能です。
- **確認済み出典**: `fboulnois/pg_uuidv7`（`MPL-2.0`、PR `#1745` で `v1.8.0` 照合済み、`site/data/not-included.json`・catalog PR `#32` 紹介文整合）。
- **公開前 要確認事項**:
  - 正式収録するバージョン／タグ・コミット
  - 対応 PostgreSQL メジャーバージョン範囲（PG 18 以降の組み込み関数との併記・補足要否を含む）
  - 互換パッチの有無・`site/data/not-included.json` からの除外および非収録件数更新タイミング
  - 公式パッケージ公開日・SHA-256

### 1-3. `pg_similarity`（新規正式収録候補 / category: `text-search`）
- **EN**: A PostgreSQL extension that provides functions and operators for measuring string similarity.
- **JA**: PostgreSQL で文字列の類似度を判定するための関数および演算子を提供する拡張機能です。
- **確認済み出典**: `eulerto/pg_similarity`（`BSD-3-Clause`、PR `#1745`・`site/data/not-included.json`・catalog PR `#32` 紹介文整合）。
- **公開前 要確認事項**:
  - 正式収録版の採用バージョン／コミット（公開タグ `1.0` か上流 `main` 由来か）
  - 対応 PostgreSQL メジャーバージョン範囲（特に PG 19 ヘッダー対応可否）
  - 公式回帰テスト残件および Windows 版の一部機能制限（`package-limitations.json` 記載要否）
  - 互換パッチの有無・`site/data/not-included.json` からの除外タイミング・公式パッケージ公開日・SHA-256

### 1-4. `odbc_fdw`（正式収録更新候補 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying tables in external databases (such as SQL Server, MySQL, or Oracle) through the Windows ODBC Driver Manager. No preload is required; an appropriate Windows ODBC driver for the target database is needed.
- **JA**: Windows ODBC Driver Manager 経由で外部データベース（SQL Server、MySQL、Oracle など）のテーブルを参照できる外部データラッパー（FDW）拡張機能です。プリロードは不要ですが、接続先データベースに応じた Windows 用 ODBC ドライバーが必要です。
- **確認済み出典**: 現行カタログ `registry/current.json`（`0.5.2.3`、PG 15–19、PostgreSQL License、互換パッチあり）・PR `#1751`（`CartoDB/odbc_fdw` はアーカイブ済み、`ShutenOishi/odbc_fdw` フォークでの Windows x64 ビルド／CI 案）。
- **公開前 要確認事項**:
  - 更新後の新バージョン／リビジョン番号、参照リポジトリ・コミット表記
  - 更新差分の要約（ビルド経路・互換パッチ・依存変更点）
  - 更新後の対応 PostgreSQL メジャーバージョン範囲（PG 15–19 維持か）
  - 一部機能制限注記（`package-limitations.json` 更新要否）・新パッケージ公開日・SHA-256

---

## 2. 告知用短文（GitHub Discussions 投稿用・各 4 文）

> 公開直前に `[要確認: ...]` の箇所のみ確定した真正値へ差し替えて投稿してください。

### English (4 sentences)
We have updated the pgextwin Windows x64 catalog to add `pg_stat_kcache`, `pg_uuidv7`, and `pg_similarity`, along with an updated build of `odbc_fdw`. Each package is distributed through the signed catalog feed with provenance metadata and third-party license notices for supported PostgreSQL versions (`[要確認: exact PG major versions per extension]`). You can inspect available versions and verify packages using `pgextwin list`, `pgextwin download`, and `pgextwin verify`, and preview installation with `pgextwin install` (dry-run by default; add `--apply` to write). Release details, per-version checksums, and any Windows-specific notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### 日本語 (4文)
Windows x64 向け pgextwin カタログを更新し、`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity` の 3 拡張機能を新たに収録するとともに、`odbc_fdw` の更新版を公開しました。各パッケージは、対応する PostgreSQL メジャーバージョン（`[要確認: 各拡張の確定 PG メジャー範囲]`）向けに、来歴情報と第三者ライセンス表記を添えて署名付きカタログフィードから配布しています。`pgextwin list`・`download`・`verify` で収録版の確認と検証ができ、`pgextwin install` は既定ドライランで内容を確認したうえで `--apply` 指定時に配置できます。各拡張の収録バージョン、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

---

## 3. 公開直前チェックリスト（正式公開時に差し替える真正値の一覧）

- **1. 収録バージョン・タグ・コミット（4 拡張すべて）**
  - [ ] `pg_stat_kcache` / `pg_uuidv7` / `pg_similarity` / `odbc_fdw` の確定バージョン・`packagingRevision`・上流タグまたはコミット SHA
  - [ ] `odbc_fdw` の更新差分（旧 `0.5.2.3` からの変更点・参照リポジトリ表記）
- **2. 対応 PostgreSQL メジャーバージョン範囲**
  - [ ] 各拡張で正式に署名・収録された PG メジャーバージョン（例: PG 15–19 のうち実際の対象枠）を確定し、告知文の `[要確認: ...]` を差し替え
- **3. 配布アセット・チェックサム・署名証跡**
  - [ ] 各スロットのダウンロード URL、アセット名、SHA-256 ハッシュが `registry/current.json` および署名済みカタログフィードと一致すること
  - [ ] 署名付き install grant および来歴照合（`pgextwin verify` / `pgextwin install` ドライラン）が通過すること
- **4. ライセンス表記・互換パッチ・機能制限注記**
  - [ ] 各拡張のライセンス表記（PostgreSQL License / MPL-2.0 / BSD-3-Clause）と同梱 `LICENSE` / `NOTICE` の一致
  - [ ] `site/data/package-meta.json` の `hasPatches`・`officialUrl`・`upstreamUpdatedOn`・`packagePublishedOn` を真正値へ更新
  - [ ] Windows 固有の機能制限がある拡張（特に `pg_stat_kcache`・`pg_similarity`・`odbc_fdw`）について `site/data/package-limitations.json` の記載要否と文面を確定
- **5. カタログ・非収録リストの整合**
  - [ ] `pg_uuidv7`・`pg_similarity` を `site/data/not-included.json` から除外する場合、非収録件数・分類件数・Website 再生成（`tools/site/build_site.py --check`）と整合していること
  - [ ] `site/en/index.html`・`site/ja/index.html` で新収録 3 件＋更新 1 件の表示・カテゴリ・紹介文が意図どおり反映されていること
- **6. 投稿・公開承認**
  - [ ] 告知文の `[要確認: ...]` がすべて実測の真正値に置換され、未置換プレースホルダが残っていないこと
  - [ ] 正式公開・署名・Discussions 投稿に対するオーナーの明示的な最終承認が完了していること
