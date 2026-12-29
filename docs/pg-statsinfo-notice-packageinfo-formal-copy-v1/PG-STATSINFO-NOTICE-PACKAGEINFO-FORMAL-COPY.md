# `pg_statsinfo`（PG18 単枠先行）NOTICE / `packageInfo` 正式表現案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルはオーナー一括承認済み 16 件のうち `pg_statsinfo`（PostgreSQL 18 単枠先行・監視セット）について、正式収録適用（`pg_statsinfo` 移植 `0/1` 件）に向けた `NOTICE.md` および `extension.json` 内 `packaging.packageInfo` の正式 EN/JA 文面を整理した**公開前ドラフト入力**です。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です（`unpublished: true`）。** 本PRは `pgextwin/pgextwin-build-staging` のドラフトのみであり、`pgextwin/build` および `pgextwin/catalog` への書き込みは行っていません。

## 1. 参照元（Read-Only・既存PRとの重複回避）

- **中央ビルド定義入力**: `pgextwin/pgextwin-build-staging#1858`（HEAD `3a2a246dd2c3e0627a883361df687de98115a4a8`）
- **Summary 検証契約入力**: `pgextwin/pgextwin-build-staging#1879`（HEAD `db353003fd45e8a15b736cf6a04c9e7aa1cc768a`）
- **判断入力・カタログ紹介文（重複回避・整合参照）**: `#1917`（HEAD `3c470c3d29`）、`#1921`（HEAD `74b23059fe`）、`#1925`（HEAD `88ffe17aecc05cc26be5c993c52dca16287455ea`）、`#1832`（HEAD `23f91ba337`）
- **上流・ライセンス・構成事実**:
  - 上流: `ossc-db/pg_statsinfo` / tag `18.0` / version `18.0` / commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`
  - 対象 PG: **PostgreSQL 18 単枠先行**（PG18.7 検証済み。PG19 実験枠は本バッチ対象外）
  - 監視セット同梱物: `lib/pg_statsinfo.dll`、`bin/pg_statsinfod.exe`、`bin/pg_statsinfo.exe`、`share/contrib/pg_statsinfo.sql`、`share/contrib/pg_statsrepo.sql`、`share/contrib/pg_statsrepo_alert.sql`、および Windows 移植パッチ（`patches/win32-port.patch`、`patches/win32-compat.c`）
  - ライセンス: BSD-3-Clause 準拠 / PostgreSQL 由来（`LICENSE` = `licenses/PG_STATSINFO-LICENSE`: `Copyright (c) 2009-2026, NTT, Inc.`、`Portions Copyright (c) 1996-2025, PostgreSQL Global Development Group`、`Portions Copyright (c) 1994, The Regents of the University of California`、NTT, Inc. 非推奨条項あり）および `LICENSES/POSTGRESQL-COPYRIGHT`
  - `#1858` からの最小整備点: `NOTICE.md` 新設案＋`packageInfo` への非公式注記・監視セット構成・`shared_preload_libraries = 'pg_statsinfo'` 要件・PG18 単枠先行・Windows 移植制約の補完。

---

## 2. `NOTICE.md` 正式表現案（EN / JA 公開前ドラフト）

### 2-1. English（`extensions/pg_statsinfo/licenses/NOTICE.md` 向け — Draft）

```text
pg_statsinfo 18.0 - unofficial Windows x64 monitoring set by pgextwin
(not an official NTT, Inc. / ossc-db release)

Upstream: ossc-db/pg_statsinfo
Upstream tag: 18.0
Upstream commit: add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7
Supported PostgreSQL major: 18 (PostgreSQL 18 single-slot release; PostgreSQL 19 is not included)
Architecture: Windows x64 (MSVC x64)

License & Attribution
---------------------
- pg_statsinfo is licensed under a 3-clause BSD-style / PostgreSQL-derived license:
  Copyright (c) 2009-2026, NTT, Inc.
  Portions Copyright (c) 1996-2025, PostgreSQL Global Development Group
  Portions Copyright (c) 1994, The Regents of the University of California
  See LICENSE for the full license text and disclaimer. Neither the name of
  NTT, Inc. nor the names of its contributors may be used to endorse or promote
  products derived from this software without specific prior written permission.
- PostgreSQL license notice: see LICENSES/POSTGRESQL-COPYRIGHT.

Monitoring Set Contents & pgextwin Windows Port
-----------------------------------------------
- Components: lib/pg_statsinfo.dll (server agent), bin/pg_statsinfod.exe
  (background daemon), bin/pg_statsinfo.exe (reporter CLI), and SQL scripts
  under share/contrib/ (pg_statsinfo.sql, pg_statsrepo.sql,
  pg_statsrepo_alert.sql).
- Windows port patches applied by pgextwin are bundled under
  patches/win32-port.patch and patches/win32-compat.c.
- Prerequisite: add pg_statsinfo to shared_preload_libraries in
  postgresql.conf (shared_preload_libraries = 'pg_statsinfo') and restart
  PostgreSQL before running the setup SQL scripts.

Summary of Windows Limitations
------------------------------
Because this is a Windows port, some Linux-specific OS metrics and behaviors
differ from upstream Linux builds:
- loadavg is reported as NULL; diskstats is not supported on Windows.
- Memory counters buffers, cached, and dirty are reported as 0.
- Some cpuinfo fields are not collected on Windows.
- Lock/PID files are placed under PGDATA, and maintenance commands are executed
  via cmd.exe.
```

### 2-2. 日本語（日本語案内・カタログ補足・リリースノート向け対訳 — 公開前ドラフト）

```text
pg_statsinfo 18.0 - pgextwin による非公式 Windows x64 監視セット
（NTT, Inc. / ossc-db による公式リリースではありません）

上流リポジトリ: ossc-db/pg_statsinfo
上流タグ: 18.0
上流コミット: add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7
対応 PostgreSQL メジャー: 18（PostgreSQL 18 単枠先行。PostgreSQL 19 は対象外）
アーキテクチャ: Windows x64（MSVC x64）

ライセンスおよび著作権表示
--------------------------
- pg_statsinfo は 3 条項 BSD 準拠 / PostgreSQL 由来ライセンスで提供されています:
  Copyright (c) 2009-2026, NTT, Inc.
  Portions Copyright (c) 1996-2025, PostgreSQL Global Development Group
  Portions Copyright (c) 1994, The Regents of the University of California
  全文および免責事項は同梱の LICENSE を参照してください。事前の書面による許諾なく NTT, Inc. またはコントリビュータの名称を本ソフトウェアの派生製品の推奨・宣伝に使用することはできません。
- PostgreSQL ライセンス表記は同梱の LICENSES/POSTGRESQL-COPYRIGHT を参照してください。

監視セット構成および pgextwin Windows 移植内容
----------------------------------------------
- 同梱コンポーネント: lib/pg_statsinfo.dll（サーバーエージェント）、bin/pg_statsinfod.exe（バックグラウンドデーモン）、bin/pg_statsinfo.exe（レポーター CLI）、および share/contrib/ 配下の SQL スクリプト群（pg_statsinfo.sql、pg_statsrepo.sql、pg_statsrepo_alert.sql）。
- pgextwin が適用した Windows 移植パッチは patches/win32-port.patch および patches/win32-compat.c として同梱しています。
- 導入前提: postgresql.conf に shared_preload_libraries = 'pg_statsinfo' を設定し、PostgreSQL を再起動したうえでセットアップ用 SQL スクリプトを適用してください。

Windows 環境における制約の概要
------------------------------
Windows 移植版のため、一部 Linux 固有の OS 統計項目および動作は上流 Linux 版と異なります:
- loadavg は NULL、diskstats は Windows 非対応です。
- メモリ項目の buffers・cached・dirty は 0 となります。
- cpuinfo の一部項目は Windows では未取得です。
- ロック／PID ファイルは PGDATA 配下へ配置され、メンテナンスコマンドは cmd.exe 経由で実行されます。
```

---

## 3. `packageInfo` 正式表現案（EN / JA 公開前ドラフト）

### 3-1. English（`extensions/pg_statsinfo/extension.json` `packaging.packageInfo` 向け — Draft）

```json
[
  "pg_statsinfo Windows x64 monitoring set package",
  "===============================================",
  "",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref:        {upstreamRef}",
  "Upstream commit:     {upstreamCommit}",
  "pg_statsinfo version: {version}",
  "PostgreSQL major:    {pgMajor}",
  "PostgreSQL tested:   {pgTested}",
  "Supported PostgreSQL majors: 18 (single-slot release; PostgreSQL 19 not included)",
  "Architecture:        {architecture}",
  "Compiler:            MSVC x64",
  "License:             BSD-3-Clause / PostgreSQL-derived; see LICENSE, LICENSES/POSTGRESQL-COPYRIGHT, and NOTICE.md",
  "",
  "This is an unofficial pgextwin Windows monitoring set (not an official NTT, Inc. / ossc-db release) bundling lib/pg_statsinfo.dll, bin/pg_statsinfod.exe, bin/pg_statsinfo.exe, and share/contrib/ SQL scripts with Windows port patches (patches/win32-port.patch, patches/win32-compat.c).",
  "Requires shared_preload_libraries = 'pg_statsinfo' (and PostgreSQL restart) before installing the repository SQL scripts.",
  "Windows limitations: loadavg is NULL, diskstats is unsupported, memory buffers/cached/dirty are 0, partial cpuinfo is unavailable, lock/PID files reside in PGDATA, and maintenance commands run via cmd.exe. See NOTICE.md."
]
```

### 3-2. 日本語（日本語案内・パッケージ情報対訳 — 公開前ドラフト）

```text
pg_statsinfo Windows x64 監視セットパッケージ
=============================================

上流リポジトリ:      {upstreamRepository}
上流参照:            {upstreamRef}
上流コミット:        {upstreamCommit}
pg_statsinfo バージョン: {version}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
対応 PostgreSQL メジャー: 18（単枠先行。PostgreSQL 19 は対象外）
アーキテクチャ:      {architecture}
コンパイラ:          MSVC x64
ライセンス:          BSD-3-Clause 準拠 / PostgreSQL 由来（同梱の LICENSE、LICENSES/POSTGRESQL-COPYRIGHT、NOTICE.md を参照）

本パッケージは pgextwin による非公式 Windows 監視セット（NTT, Inc. / ossc-db の公式リリースではありません）であり、lib/pg_statsinfo.dll・bin/pg_statsinfod.exe・bin/pg_statsinfo.exe・share/contrib/ 配下の SQL スクリプト群、および Windows 移植パッチ（patches/win32-port.patch、patches/win32-compat.c）を同梱しています。
リポジトリ用 SQL スクリプトの適用前に、shared_preload_libraries = 'pg_statsinfo' の設定と PostgreSQL の再起動が必要です。
Windows 制約: loadavg は NULL、diskstats は非対応、メモリ buffers/cached/dirty は 0、cpuinfo 一部項目は未取得、ロック／PID ファイルは PGDATA 配置、メンテナンスコマンドは cmd.exe 経由で実行されます（詳細は NOTICE.md を参照）。
```

---

## 4. 本番適用時の最小チェック手順（本番リポ未変更）

1. `extensions/pg_statsinfo/licenses/NOTICE.md` をセクション 2-1 で配置し、`extensions/pg_statsinfo/extension.json` の `packaging.files`（`destination: "NOTICE.md"`）および `license.files`（`origin: "packaging"` + SHA-256）へ登録する。
2. `extensions/pg_statsinfo/extension.json` の `packaging.packageInfo` をセクション 3-1 へ更新する。
3. `THIRD-PARTY-NOTICES.md`（ルート集約表）へ `pg_statsinfo` の `LICENSE`・`POSTGRESQL-COPYRIGHT`・`NOTICE.md` 参照行を追加する。
4. 日本語案内・カタログ補足・リリースノートへ反映する際は、公開前ドラフトバナーを外し、確定した公開日時・検証済みバージョンと整合させる。
