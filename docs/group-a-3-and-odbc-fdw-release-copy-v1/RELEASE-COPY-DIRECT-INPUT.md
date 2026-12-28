# グループA 正式収録 3 件（pg_stat_kcache・pg_uuidv7・pg_similarity）＋ odbc_fdw 正式収録更新 1 件 公開文面直接入力（0/4 → 4/4, Draft Only）

> **Status**: Draft direct input only — **正式収録・公開・署名・マージ・上流送信は未実施です。**
> 既存の公開情報および確認可能な公開 PR 等の範囲のみを根拠とし、未確認の事実は断定せず「未確認事項」として分離しています。私的マスタや非公開の準備内容は一切含みません。

## 0. 対象 4 件のサマリー（新規収録 3 件 ＋ 既収録更新 1 件）

| # | 拡張機能 ID | 区分 | カテゴリ | 位置づけ |
| --- | --- | --- | --- | --- |
| 1 | `pg_stat_kcache` | 新規正式収録 | `monitoring` | グループA 正式収録対象（1/3） |
| 2 | `pg_uuidv7` | 新規正式収録 | `data-types` | グループA 正式収録対象（2/3） |
| 3 | `pg_similarity` | 新規正式収録 | `text-search` | グループA 正式収録対象（3/3） |
| 4 | `odbc_fdw` | **既収録拡張の更新（新規追加ではない）** | `fdw` | 既収録 63 拡張の自前フォーク（`ShutenOishi/odbc_fdw`）へのビルド元切替更新（拡張版 `0.5.2.3` 維持 ＋ パッケージリビジョン `windows.2`） |

## 1. 各件のカタログ紹介文（EN / JA）と収録告知の短文（EN / JA）

### 1-1. `pg_stat_kcache`（新規正式収録 / `monitoring`）

- **カタログ紹介文（EN）**:
  A PostgreSQL extension that complements `pg_stat_statements` query statistics with OS-level CPU and I/O usage statistics.
- **カタログ紹介文（JA）**:
  `pg_stat_statements` が収集するクエリ統計を、OS レベルの CPU・I/O 統計情報で補完する PostgreSQL 拡張機能です。
- **収録告知の短文（EN）**:
  `pg_stat_kcache` has been added to the pgextwin Windows x64 catalog to provide OS-level CPU and I/O statistics alongside `pg_stat_statements`. Signed packages, supported PostgreSQL major versions (`[要確認: 確定 PG メジャー範囲]`), checksums, and any Windows-specific notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  `pg_stat_statements` のクエリ統計に OS レベルの CPU・I/O 統計を補完する `pg_stat_kcache` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認: 確定 PG メジャー範囲]`）、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 公開上流リポジトリ: `powa-team/pg_stat_kcache`（PostgreSQL License）
  - 既存公開 PR 等: `pgextwin/catalog` PR `#32` 紹介文整合、`pgextwin/pgextwin-build-staging` PR `#1745`（`REL2_3_2` 照合）・PR `#1746`（Windows I/O カウンタ検証候補）
- **未確認事項**:
  - 正式収録する確定バージョン／タグ・上流コミット SHA および `packagingRevision`
  - 正式収録する対応 PostgreSQL メジャーバージョン範囲（PG 15–19 のうち対象枠）
  - Windows 環境における一部機能制限・OS 統計取得範囲（`site/data/package-limitations.json` 記載要否と確定文面）
  - 互換パッチの有無（`hasPatches`）、パッケージ公開日、配布アセット名・SHA-256・署名証跡

### 1-2. `pg_uuidv7`（新規正式収録 / `data-types`）

- **カタログ紹介文（EN）**:
  A PostgreSQL extension that provides functions for generating UUIDv7 values.
- **カタログ紹介文（JA）**:
  PostgreSQL 上で UUIDv7 を生成するための関数を提供する拡張機能です。
- **収録告知の短文（EN）**:
  `pg_uuidv7` has been added to the pgextwin Windows x64 catalog, providing SQL functions for generating UUIDv7 values. Signed packages, supported PostgreSQL major versions (`[要確認: 確定 PG メジャー範囲]`), and SHA-256 checksums are available via `pgextwin list` and on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  PostgreSQL 上で UUIDv7 を生成する関数を提供する `pg_uuidv7` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認: 確定 PG メジャー範囲]`）や SHA-256 チェックサムは `pgextwin list` およびカタログページ（`https://pgextwin.github.io/catalog/ja/`）で確認できます。
- **確認済み根拠**:
  - 公開上流リポジトリ: `fboulnois/pg_uuidv7`（`MPL-2.0`）
  - 既存公開 PR 等: `pgextwin/catalog` `site/data/not-included.json`・PR `#32` 紹介文整合、`pgextwin/pgextwin-build-staging` PR `#1745`（`v1.8.0` 照合）
- **未確認事項**:
  - 正式収録する確定バージョン／タグ・上流コミット SHA および `packagingRevision`
  - 正式収録する対応 PostgreSQL メジャーバージョン範囲（PG 18 以降の組み込み UUIDv7 機能との補足注記要否を含む）
  - 互換パッチの有無（`hasPatches`）、`site/data/not-included.json` からの除外および非収録件数更新タイミング
  - パッケージ公開日、配布アセット名・SHA-256・署名証跡

### 1-3. `pg_similarity`（新規正式収録 / `text-search`）

- **カタログ紹介文（EN）**:
  A PostgreSQL extension that provides functions and operators for measuring string similarity.
- **カタログ紹介文（JA）**:
  PostgreSQL で文字列の類似度を判定するための関数および演算子を提供する拡張機能です。
- **収録告知の短文（EN）**:
  `pg_similarity` has been added to the pgextwin Windows x64 catalog, providing functions and operators for measuring string similarity. Signed packages, supported PostgreSQL major versions (`[要確認: 確定 PG メジャー範囲]`), checksums, and any Windows-specific notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  文字列の類似度を判定する関数・演算子を提供する `pg_similarity` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認: 確定 PG メジャー範囲]`）、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 公開上流リポジトリ: `eulerto/pg_similarity`（`BSD-3-Clause`）
  - 既存公開 PR 等: `pgextwin/catalog` `site/data/not-included.json`・PR `#32` 紹介文整合、`pgextwin/pgextwin-build-staging` PR `#1745`
- **未確認事項**:
  - 正式収録する確定バージョン／コミット（公開タグ `1.0` か上流 `main` 由来か）および `packagingRevision`
  - 正式収録する対応 PostgreSQL メジャーバージョン範囲（特に PG 19 ヘッダー対応可否）
  - 回帰テスト残件および Windows 版の一部機能制限（`site/data/package-limitations.json` 記載要否と確定文面）
  - 互換パッチの有無（`hasPatches`）、`site/data/not-included.json` からの除外タイミング、パッケージ公開日・SHA-256・署名証跡

### 1-4. `odbc_fdw`（既収録 63 拡張の自前フォーク切替更新・新規追加ではない / `fdw`）

- **カタログ紹介文（EN）**:
  A PostgreSQL foreign data wrapper (FDW) extension for querying tables in external databases (such as SQL Server, MySQL, or Oracle) through the Windows ODBC Driver Manager. No preload is required; an appropriate Windows ODBC driver for the target database is needed.
- **カタログ紹介文（JA）**:
  Windows ODBC Driver Manager 経由で外部データベース（SQL Server、MySQL、Oracle など）のテーブルを参照できる外部データラッパー（FDW）拡張機能です。プリロードは不要ですが、接続先データベースに応じた Windows 用 ODBC ドライバーが必要です。
- **収録告知の短文（EN）**:
  For `odbc_fdw` (an existing catalog extension, not a new addition), we have published a build-source switch update (`0.5.2.3`, packaging revision `windows.2`, updating from `v0.5.2.3-windows.1`) built from our maintained fork (`ShutenOishi/odbc_fdw`). The extension version remains `0.5.2.3`; updated signed packages, checksums, and supported PostgreSQL major versions (`[要確認: PG 15–19 維持確認]`) are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**:
  既収録 63 拡張のひとつである `odbc_fdw` について（新規追加ではなく既収録拡張の更新として）、自前フォーク（`ShutenOishi/odbc_fdw`）へのビルド元切替更新（拡張バージョン `0.5.2.3` 維持・パッケージリビジョン `windows.2`、`v0.5.2.3-windows.1` からの更新）を公開しました。更新後の署名済みパッケージ、SHA-256 チェックサム、および対応 PostgreSQL メジャーバージョン（`[要確認: PG 15–19 維持確認]`）はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**:
  - 現行公開カタログ `pgextwin/catalog` `registry/current.json`（既収録 `odbc_fdw/v0.5.2.3-windows.1`、PG 15–19、`pgextwin-build`）
  - 既存公開 PR 等: `pgextwin/catalog` PR `#32` 紹介文整合、`pgextwin/pgextwin-build-staging` PR `#1751`（アーカイブ済み `CartoDB/odbc_fdw` から `ShutenOishi/odbc_fdw` フォークでの Windows x64 ビルド／CI 案）
  - オーナー指定条件: 既収録 63 拡張の自前フォークへのビルド元切替更新（版 `0.5.2.3` 維持 ＋ `windows.2`、新規追加ではない）
- **未確認事項**:
  - 切替先フォーク（`ShutenOishi/odbc_fdw`）の正式採用コミット SHA・タグ表記および `v0.5.2.3-windows.1` からの詳細ビルド差分（互換パッチ・依存変更点）
  - 更新後の対応 PostgreSQL メジャーバージョン範囲（PG 15–19 維持の最終確認）
  - `site/data/package-meta.json` の `officialUrl`／`hasPatches`／日付更新および `site/data/package-limitations.json` の更新要否
  - 新パッケージ（`windows.2`）の公開日、配布アセット名・SHA-256・署名証跡

## 2. 4 件まとめ告知短文（GitHub Discussions 一括投稿用・各 4 文）

> 公開直前に `[要確認: ...]` の箇所のみ確定した真正値へ差し替えて投稿してください。

### English (4 sentences)
We have updated the pgextwin Windows x64 catalog to add three new extensions (`pg_stat_kcache`, `pg_uuidv7`, and `pg_similarity`) and to publish a build-source switch update for the already-included `odbc_fdw` extension (keeping version `0.5.2.3` with packaging revision `windows.2`, built from our maintained fork `ShutenOishi/odbc_fdw`). Each package is distributed through the signed catalog feed with provenance metadata and third-party license notices for supported PostgreSQL versions (`[要確認: exact PG major versions per extension]`). You can inspect available versions and verify packages using `pgextwin list`, `pgextwin download`, and `pgextwin verify`, and preview installation with `pgextwin install` (dry-run by default; add `--apply` to write). Release details, per-version checksums, and any Windows-specific notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### 日本語 (4文)
Windows x64 向け pgextwin カタログを更新し、`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity` の 3 拡張機能を新たに収録するとともに、既収録拡張である `odbc_fdw` について自前フォーク（`ShutenOishi/odbc_fdw`）へのビルド元切替更新（拡張バージョン `0.5.2.3` 維持・`windows.2`）を公開しました。各パッケージは、対応する PostgreSQL メジャーバージョン（`[要確認: 各拡張の確定 PG メジャー範囲]`）向けに、来歴情報と第三者ライセンス表記を添えて署名付きカタログフィードから配布しています。`pgextwin list`・`download`・`verify` で収録版の確認と検証ができ、`pgextwin install` は既定ドライランで内容を確認したうえで `--apply` 指定時に配置できます。各拡張の収録バージョン、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 3. 公開直前チェックリスト（正式公開時に差し替える真正値の一覧）

1. **収録バージョン・タグ・コミット（4 拡張すべて）**
   - [ ] `pg_stat_kcache` / `pg_uuidv7` / `pg_similarity` の確定バージョン・`packagingRevision`・上流タグまたはコミット SHA
   - [ ] `odbc_fdw`（`0.5.2.3` 維持 ＋ `windows.2`）の `ShutenOishi/odbc_fdw` 確定コミット SHA と `v0.5.2.3-windows.1` からの差分確認
2. **対応 PostgreSQL メジャーバージョン範囲**
   - [ ] 各拡張で正式に署名・収録された PG メジャーバージョンを確定し、告知文の `[要確認: ...]` を真正値へ置換
3. **配布アセット・チェックサム・署名証跡**
   - [ ] 各スロットのダウンロード URL、アセット名、SHA-256 ハッシュが `registry/current.json` および署名済みカタログフィードと一致すること
   - [ ] 署名付き install grant および来歴照合（`pgextwin verify` / `pgextwin install` ドライラン）が通過すること
4. **ライセンス表記・互換パッチ・機能制限注記**
   - [ ] 各拡張のライセンス表記（PostgreSQL License / MPL-2.0 / BSD-3-Clause）と同梱 `LICENSE` / `NOTICE` の一致
   - [ ] `site/data/package-meta.json` の `hasPatches`・`officialUrl`・`upstreamUpdatedOn`・`packagePublishedOn` を真正値へ更新
   - [ ] Windows 固有の機能制限がある拡張（特に `pg_stat_kcache`・`pg_similarity`・`odbc_fdw`）について `site/data/package-limitations.json` の記載要否と文面を確定
5. **カタログ・非収録リストの整合**
   - [ ] `pg_uuidv7`・`pg_similarity` を `site/data/not-included.json` から除外する場合、非収録件数・分類件数・Website 再生成（`tools/site/build_site.py --check`）と整合していること
   - [ ] `odbc_fdw` が新規追加ではなく既収録拡張の更新としてカウント・表示されていること（収録拡張数の二重計上なし）
6. **投稿・公開承認**
   - [ ] 告知文の `[要確認: ...]` がすべて実測の真正値に置換され、未置換プレースホルダが残っていないこと
   - [ ] 正式公開・署名・マージ・Discussions 投稿に対するオーナーの明示的な最終承認が完了していること
