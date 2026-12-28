# pg_statsinfo 公開用文面 直接入力（0/1 → 1/1, Draft Only）

- **対象**: `pg_statsinfo`（第5手・Windows 移植候補 1/1 件）
- **区分**: **新規正式収録**（`pgextwin/catalog` `registry/current.json` 未収録を確認済み・既収録拡張の更新ではない）
- **ステータス**: ドラフト／候補段階（**未正式収録・未公開・未署名・未マージ・上流未送信**）
- **照合済み一次記録**:
  - `pgextwin/catalog` `registry/current.json`（`pg_statsinfo` 未収録＝新規正式収録であることを確認）
  - `pgextwin/pgextwin-build-staging` PR `#1748`（`candidate/pg-statsinfo-win32-probe`：監視セット `pg_statsinfo.dll` + `pg_statsinfod.exe` + `pg_statsinfo.exe` の Windows ビルド・デーモン起動・スナップショット確認）
  - `pgextwin/pgextwin-build-staging` PR `#1790`（`candidate/pg-statsinfo-summary-cross-pg-v1`：PG15–18 での 2 スナップショット取得および Summary 10/10 項目試行 PASS、PG19 は上流非宣言の実験フォワードポートで検証継続中）
  - `pgextwin/catalog` PR `#32`（`site/data/catalog-summaries.json` の正規化紹介文 EN/JA および `category: monitoring`）
  - `pgextwin/catalog` PR `#33`（`site/data/not-included.json` の `in-progress` 掲載エントリおよび公式 URL `https://github.com/ossc-db/pg_statsinfo`）

> **重要**: 未確定の正式収録版・対応 PostgreSQL メジャーバージョン範囲・PG19 収録可否・Windows 機能制限の最終文言・ライセンス通知構成・公開日・アセット URL・SHA-256 は推測で埋めず、すべて **`要確認・真正値へ差し替え`** として分離しています。私的マスタや非公開の準備内容は一切含みません。

## 1. Website / Catalog 紹介文（EN / JA）と個別収録告知の短文（EN / JA）

### 基本メタデータ（照合済み・候補段階）
- **拡張 ID**: `pg_statsinfo`
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **表示名**: `pg_statsinfo`（JA: `pg_statsinfo（NTT）` ※最終表記は既存カタログ規則に合わせ要確認）
- **カテゴリ**: `monitoring`
- **公式リポジトリ**: `https://github.com/ossc-db/pg_statsinfo`
- **候補構成（2026-12-28 オーナー判断）**: 監視セット（`pg_statsinfo.dll` + `pg_statsinfod.exe` + `pg_statsinfo.exe` + SQL スクリプト群）
- **プリロード要件**: `shared_preload_libraries = 'pg_statsinfo'`（サーバー再起動が必要）

### カタログ紹介文（既存 `catalog PR #32` 照合済み・標準版）
- **EN**:
  > A PostgreSQL monitoring extension that periodically collects and stores database statistics and server activity.
- **JA**:
  > PostgreSQL の統計情報やサーバーの稼働状況を定期的に収集・記録するための監視拡張機能です。

### 補足付き紹介文案（正式公開時のカード／詳細ページ向け・未確定値は差し替え前提）
- **EN**:
  > A PostgreSQL monitoring extension that periodically collects and stores database statistics and server activity. Requires `shared_preload_libraries = 'pg_statsinfo'` and bundles the server agent (`pg_statsinfo.dll`), daemon (`pg_statsinfod.exe`), and reporter CLI (`pg_statsinfo.exe`) (`[要確認・真正値へ差し替え: confirmed PG major versions, exact versions, and finalized Windows OS-metric limitations]`).
- **JA**:
  > PostgreSQL の統計情報やサーバーの稼働状況を定期的に収集・記録するための監視拡張機能です。`shared_preload_libraries = 'pg_statsinfo'` の設定が必要で、サーバーエージェント（`pg_statsinfo.dll`）、デーモン（`pg_statsinfod.exe`）、レポーター CLI（`pg_statsinfo.exe`）を同梱します（`[要確認・真正値へ差し替え: 確定対応 PG メジャー範囲・正式バージョン・Windows 固有 OS 統計制限の最終表記]`）。

### 個別収録告知の短文（EN / JA・各 2 文）
- **EN**:
  `pg_statsinfo` has been added to the pgextwin Windows x64 catalog as a native Windows monitoring set (`pg_statsinfo.dll`, `pg_statsinfod.exe`, `pg_statsinfo.exe`, and repository SQL scripts; requires `shared_preload_libraries = 'pg_statsinfo'`). Signed packages for `[要確認・真正値へ差し替え: confirmed PG major versions (PG 15–18 candidate pass; PG 19 unconfirmed)]`, SHA-256 checksums, and Windows OS-metric limitation notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **JA**:
  PostgreSQL の統計情報・稼働状況を収集・記録する監視セット `pg_statsinfo`（`pg_statsinfo.dll`・`pg_statsinfod.exe`・`pg_statsinfo.exe`・SQL スクリプト群、`shared_preload_libraries = 'pg_statsinfo'` 必須）を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲（PG15–18 候補試行 PASS、PG19 未確定）]`）、SHA-256 チェックサム、および Windows 固有の OS 統計制限はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 2. GitHub Discussions 詳細告知用短文テンプレート（EN / JA・各 4 文）

> **用途**: 正式収録・署名・カタログ反映が完了した後に、`pgextwin/catalog` の GitHub Discussions へ投稿するためのテンプレートです。`[要確認・真正値へ差し替え: ...]` をすべて真正値へ置換してから使用してください。

### EN（4 sentences）
1. We have added a native Windows x64 port of `pg_statsinfo` to the pgextwin catalog (`[要確認・真正値へ差し替え: release date]`).
2. The package includes the monitoring set (`pg_statsinfo.dll`, `pg_statsinfod.exe`, `pg_statsinfo.exe`, and repository SQL scripts) for `[要確認・真正値へ差し替え: confirmed PG major versions and exact upstream versions per PG major]`, and requires `shared_preload_libraries = 'pg_statsinfo'`.
3. Because this is a Windows port, some Linux-specific OS metrics differ or are unavailable (`[要確認・真正値へ差し替え: finalized Windows limitation notes, e.g., loadavg / diskstats / partial cpuinfo]`), so please review the limitation notes before deployment.
4. Signed packages, SHA-256 checksums, license notices, and installation instructions (`pgextwin install` runs in dry-run mode by default; add `--apply` to write) are published on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### JA（4 文）
1. Windows x64 向けに移植した `pg_statsinfo` を pgextwin カタログへ新たに収録しました（`[要確認・真正値へ差し替え: 公開日]`）。
2. 本パッケージは監視セット（`pg_statsinfo.dll`・`pg_statsinfod.exe`・`pg_statsinfo.exe`・リポジトリ用 SQL スクリプト群）を同梱し、`[要確認・真正値へ差し替え: 確定対応 PG メジャー範囲および各 PG メジャーの正式採用バージョン]` に対応します（`shared_preload_libraries = 'pg_statsinfo'` の設定が必要です）。
3. Windows 移植版のため、一部 Linux 固有の OS 統計項目は取得不可または挙動が異なります（`[要確認・真正値へ差し替え: loadavg・diskstats・cpuinfo 一部項目などの最終制限表記]`）。導入前にカタログ上の注意点をご確認ください。
4. 署名付きパッケージ、SHA-256 チェックサム、ライセンス表記および導入手順（`pgextwin install` は既定ドライラン、`--apply` 指定時に配置）はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 3. 未確認事項一覧（推測禁止・正式公開前に確定必須）

1. **正式収録版バージョン・各 PG メジャー別の上流タグ／コミット・`packagingRevision`**（候補試行では PG15 `REL15_3-2` / PG16 `REL16_1` / PG17 `REL17_0-2` / PG18 `18.0` を使用しているが、正式採用版は `要確認・真正値へ差し替え`）
2. **確定対応 PostgreSQL メジャーバージョン範囲**（PG15–18 は候補試行 PASS 済み、PG19 は上流非宣言 `upstreamDeclaredSupport: false` の実験フォワードポートでネイティブ検証未完了。正式公開対象に含める PG メジャー範囲は `要確認・真正値へ差し替え`）
3. **Windows 固有の機能制限の最終確定と `package-limitations.json` 反映**（候補段階では `loadavg` が NULL、`diskstats` 非対応、メモリ `buffers/cached/dirty=0`、`cpuinfo` 一部項目未取得、ロック／PID ファイルの PGDATA 配置、メンテナンスコマンドの `cmd.exe` 経由実行を確認済み。最終版での仕様・公開文言は要確認）
4. **ライセンス通知・`NOTICE`／`THIRD-PARTY-NOTICES.md` の最終同梱確認**（`pg_statsinfo` の BSD-style ライセンス（Copyright NTT, Inc. / PostgreSQL Global Development Group / Regents of the University of California）およびフロントエンドに組み込む PostgreSQL `common`/`port` サブセットの PostgreSQL License 表記の最終確認）
5. **正式パッケージの ZIP 配置構成・同梱ファイル一覧**（`pg_statsinfo.dll`、`pg_statsinfod.exe`、`pg_statsinfo.exe`、`pg_statsinfo.sql`、`pg_statsrepo.sql`、`pg_statsrepo_alert.sql` およびアンインストール SQL の最終確認）
6. **正式パッケージ公開日・ダウンロード URL・アセット名・SHA-256・署名付き install grant**（すべて未確定、`要確認・真正値へ差し替え`）
7. **`site/data/not-included.json` からの除外および非収録 4 分類件数（対応中 10 件等）の更新整合**（正式収録時の `build_site.py --check` 確認）

## 4. 公開直前チェックリスト（真正値差し替え・整合確認）

- [ ] 各対応 PG メジャーの正式採用バージョン・上流タグ／コミット SHA・`packagingRevision` を確定し、真正値へ差し替える
- [ ] 確定対応 PostgreSQL メジャーバージョン範囲（PG15–18 確定／PG19 の扱い）を確定し、紹介文・告知文へ反映する
- [ ] Windows 固有の機能制限（`loadavg`・`diskstats`・`cpuinfo`・メモリ項目・PGDATA ロック配置等）を最終確認し、`site/data/package-limitations.json` と告知文の表記を一致させる
- [ ] `pg_statsinfo` 本体（BSD-style）および組み込み PostgreSQL `common`/`port` サブセット（PostgreSQL License）のライセンス表記・`NOTICE`／`THIRD-PARTY-NOTICES.md` 同梱を確認する
- [ ] 各スロットのダウンロード URL・アセット名・SHA-256 ハッシュおよび署名付き install grant の一致を確認する
- [ ] `site/data/package-meta.json`（`hasPatches: true`・`officialUrl`・`upstreamUpdatedOn`・`packagePublishedOn` 等）および `site/data/not-included.json`（`pg_statsinfo` 除外・件数更新）を更新し、`tools/site/build_site.py --check` が通ることを確認する
- [ ] 紹介文・告知文内の `[要確認・真正値へ差し替え: ...]` をすべて真正値へ置換し、オーナーの最終承認を得てから公開・投稿する
