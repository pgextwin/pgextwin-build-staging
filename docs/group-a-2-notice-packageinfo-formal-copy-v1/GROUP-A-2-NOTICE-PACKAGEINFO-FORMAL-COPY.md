# グループA 残2拡張（`pg_stat_kcache`・`pg_uuidv7`）NOTICE / `packageInfo` 正式表現案（EN/JA 公開前ドラフト）

> **[DRAFT — Pre-Publication Copy Replacement Proposal / 公開前ドラフト]**
> 本ファイルは `pg_stat_kcache` および `pg_uuidv7` の `NOTICE`・`extension.json` 内 `packaging.packageInfo` について、正式収録向けの EN/JA 文面を整理した**公開前ドラフト入力**です（グループA 3件目の `pg_similarity` は `pgextwin/pgextwin-build-staging#1928` で準備済み）。
> **正式収録・正式公開・署名・マージ・上流送信・ワークフロー起動は未実施です（`unpublished: true`）。** 本PRは `pgextwin/pgextwin-build-staging` のドラフトのみであり、`pgextwin/build` および `pgextwin/catalog` への書き込みは行っていません。

## 1. 参照元（Read-Only・既存PRとの重複回避）

| 拡張 | 参照PR（HEAD） | 対象ファイル | 主な整理・確認内容 |
| --- | --- | --- | --- |
| `pg_stat_kcache` | `#1926` (`995680cac34fd4b080bdd8cf2c9a33dfbe14fffa`) / `#1848` (`1ce2eae75b43d888da3d6c3f78e7bab9db4ebfb5`) | `NOTICE`, `extension.json` (`packageInfo`) | `NOTICE` は既に正式表現（候補・staging 語なし）のため EN 原文を保持して JA 対訳を追加。`packageInfo` は `pg_stat_kcache version:{version}` のスペース欠落と `Compiler: MSVC` → `MSVC x64` を最小整形して JA 対訳を追加。 |
| `pg_uuidv7` | `#1926` (`995680cac34fd4b080bdd8cf2c9a33dfbe14fffa`) / `#1843` (`03d141cb1af5b528c01882fa92b7674ff76f959b`) | `licenses/NOTICE`, `extension.json` (`packageInfo`)（付帯メモ: `licenses/MODIFICATIONS.md`） | MPL-2.0 に基づき対応ソース ZIP（`SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip`）の配置が必須である旨を EN/JA の `NOTICE`・`packageInfo` に明記。`pinned commit` を `commit` へ整理し、`shared_preload_libraries` 不要・`CREATE EXTENSION pg_uuidv7` を補完。付帯確認として `licenses/MODIFICATIONS.md` 2行目の未展開変数 `$ExpectedTree` を実ツリー SHA `1a6d44954a01b37cf101ae681d62008bb20b511c` へ差し替える手順を明記。 |

- 既存のグループA関連ドラフト（`#1928` `pg_similarity`、`#1925` 承認16件カタログ紹介文、`#1824` グループA公開告知）とは重複させず、パッケージ内 `NOTICE` / `packageInfo` のみを取り扱います。

---

## 2. `pg_stat_kcache`（`powa-team/pg_stat_kcache` `REL2_3_2` / `2.3.2` / PG15–19 Windows x64）

### 2-1. `NOTICE`（EN 正式案 — Draft）

```text
pg_stat_kcache 2.3.2 (pgextwin unofficial Windows package)

This package is an unofficial Windows x64 (MSVC) binary distribution built by
pgextwin for PostgreSQL 15-19. It is not an official release of the upstream
project.

Upstream Source & Attribution
-----------------------------
- Project: powa-team/pg_stat_kcache
- Version: 2.3.2 (tag: REL2_3_2)
- Commit:  1e39814453ab747a3817cfdf4f6f6bd5c0fb9507
- Copyright (c) 2014-2017, Dalibo
- Copyright (c) 2018-2023, The PoWA-team

License
-------
pg_stat_kcache is distributed under a PostgreSQL License-style license.
See the bundled LICENSE file for the full license text.

pgextwin Modifications
----------------------
This build includes the following pgextwin-specific patches on top of upstream
REL2_3_2:
1. Measures planning and execution reads/writes on Windows using
   GetProcessIoCounters (ReadTransferCount / WriteTransferCount), instead of
   always returning NULL on Windows.
2. Fixes MSVC warning C4273 (DLL linkage mismatch) on pgsk_counters_hook and
   exports the symbol.

Summary of Windows Limitations
------------------------------
- User and system CPU time are collected as before.
- On Windows, reads/writes represent process I/O transfer byte counts
  (including reads served from the OS cache), not Linux physical block I/O
  (ru_inblock/ru_oublock). Values cannot be directly compared with Linux, and
  even fully cached scans record reads.
- Only the backend process executing the query is measured. Writes by
  checkpointer and background writer are not attributed. On PostgreSQL 18+
  with io_method=worker (default), heap reads are executed by AIO worker
  processes and are not attributed to the query backend (exec_reads may be 0);
  they are attributed when io_method=sync. The backend's own WAL writes are
  attributed under either setting.
- minflts, majflts, nswaps, msgsnds, msgrcvs, nsignals, nvcsws, and nivcsws
  are NULL on Windows (getrusage-specific counters with no equivalent
  breakdown).
```

### 2-2. `NOTICE`（JA 対訳 — 公開前ドラフト）

```text
pg_stat_kcache 2.3.2（pgextwin 非公式 Windows パッケージ）

本パッケージは PostgreSQL 15〜19 向けに pgextwin がビルドした非公式 Windows x64（MSVC）バイナリ配布物です。上流プロジェクトの公式リリースではありません。

上流ソースおよび著作権表示
--------------------------
- プロジェクト: powa-team/pg_stat_kcache
- バージョン: 2.3.2（タグ: REL2_3_2）
- コミット: 1e39814453ab747a3817cfdf4f6f6bd5c0fb9507
- Copyright (c) 2014-2017, Dalibo
- Copyright (c) 2018-2023, The PoWA-team

ライセンス
----------
pg_stat_kcache は PostgreSQL License 準拠のライセンスで配布されています。全文は同梱の LICENSE ファイルを参照してください。

pgextwin による変更点
---------------------
本ビルドでは上流 REL2_3_2 に対して以下の pgextwin 固有パッチを適用しています。
1. Windows 上で常に NULL となっていた計画時・実行時の読み書き計測について、GetProcessIoCounters（ReadTransferCount / WriteTransferCount）を用いて取得するよう対応。
2. pgsk_counters_hook における MSVC 警告 C4273（DLL リンケージ不一致）を修正し、シンボルをエクスポート。

Windows 環境における制約の概要
------------------------------
- ユーザー CPU 時間およびシステム CPU 時間は従来どおり計測されます。
- Windows では reads/writes はプロセス I/O 転送バイト数（OS キャッシュからの読み込みを含む）を表し、Linux の物理ブロック I/O（ru_inblock/ru_oublock）とは異なります。Linux 計測値とは直接比較できず、完全にキャッシュされたスキャンでも reads が計上されます。
- 計測対象はクエリを実行するバックエンドプロセスのみです。checkpointer や background writer による書き込みは計上されません。PostgreSQL 18 以降の既定設定 io_method=worker では、ヒープ読み込みが AIO ワーカープロセスで実行されるためクエリバックエンドに計上されません（exec_reads が 0 となる場合があります）。io_method=sync の場合は計上されます。バックエンド自身の WAL 書き込みはいずれの設定でも計上されます。
- minflts、majflts、nswaps、msgsnds、msgrcvs、nsignals、nvcsws、nivcsws は Windows では NULL です（getrusage 固有カウンタのため同等の内訳が存在しません）。
```

### 2-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_stat_kcache Windows binary package",
  "=====================================",
  "",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref:        {upstreamRef}",
  "Upstream commit:     {upstreamCommit}",
  "pg_stat_kcache version: {version}",
  "PostgreSQL major:    {pgMajor}",
  "PostgreSQL tested:   {pgTested}",
  "Architecture:        {architecture}",
  "Compiler:            MSVC x64",
  "License:             PostgreSQL-style; see LICENSE and NOTICE",
  "",
  "This is an unofficial pgextwin Windows package built from the official pg_stat_kcache source with the pgextwin Windows I/O counters patch (see NOTICE).",
  "Requires shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache' (and server restart), then CREATE EXTENSION pg_stat_kcache CASCADE;",
  "Windows limitation: plan/exec reads/writes are process I/O transfer bytes including OS-cache reads, not Linux physical block I/O; minflts/majflts/nswaps/msgsnds/msgrcvs/nsignals/nvcsws/nivcsws are NULL on Windows. See NOTICE."
]
```

### 2-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_stat_kcache Windows バイナリパッケージ
=========================================

上流リポジトリ:         {upstreamRepository}
上流参照:               {upstreamRef}
上流コミット:           {upstreamCommit}
pg_stat_kcache バージョン: {version}
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL:    {pgTested}
アーキテクチャ:         {architecture}
コンパイラ:             MSVC x64
ライセンス:             PostgreSQL 互換ライセンス（同梱の LICENSE および NOTICE を参照）

本パッケージは公式 pg_stat_kcache ソースに pgextwin の Windows I/O カウンタパッチを適用した非公式 Windows パッケージです（詳細は NOTICE を参照）。
shared_preload_libraries = 'pg_stat_statements,pg_stat_kcache' の設定と PostgreSQL 再起動の後、CREATE EXTENSION pg_stat_kcache CASCADE; を実行してください。
Windows 制約: plan/exec の reads/writes は OS キャッシュ読み込みを含むプロセス I/O 転送バイト数であり、Linux の物理ブロック I/O とは異なります。minflts/majflts/nswaps/msgsnds/msgrcvs/nsignals/nvcsws/nivcsws は Windows では NULL です（詳細は NOTICE を参照）。
```

---

## 3. `pg_uuidv7`（`fboulnois/pg_uuidv7` `v1.8.0` / `1.8.0` / PG15–19 Windows x64 / MPL-2.0）

### 3-1. `licenses/NOTICE`（EN 正式案 — Draft）

```text
pg_uuidv7 1.8.0 - unofficial Windows x64 build by pgextwin
(not an official upstream release)

Upstream: fboulnois/pg_uuidv7
Upstream tag: v1.8.0
Upstream commit: a1632a27e8de149c5bad4a40e11d0c4a8db41804
Upstream tree: 1a6d44954a01b37cf101ae681d62008bb20b511c
Architecture: Windows x64
License: Mozilla Public License 2.0 (MPL-2.0); see LICENSE for the full text.

Corresponding source (required under MPL-2.0):
SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip must be placed in and
distributed with this package to satisfy MPL-2.0 source code availability
requirements. It contains the complete upstream source tree at the commit
above, plus the pgextwin build additions under pgextwin/ (windows-clock-shim.h,
adapter.ps1, build-source-bundle.py, extension.json, MODIFICATIONS.md, NOTICE,
tests/). No upstream source file was modified; see MODIFICATIONS.md.
```

### 3-2. `licenses/NOTICE`（JA 対訳 — 公開前ドラフト）

```text
pg_uuidv7 1.8.0 - pgextwin による非公式 Windows x64 パッケージ
（上流の公式リリースではありません）

上流リポジトリ: fboulnois/pg_uuidv7
上流タグ: v1.8.0
上流コミット: a1632a27e8de149c5bad4a40e11d0c4a8db41804
上流ツリー: 1a6d44954a01b37cf101ae681d62008bb20b511c
アーキテクチャ: Windows x64
ライセンス: Mozilla Public License 2.0（MPL-2.0。全文は同梱の LICENSE を参照してください）

対応ソース ZIP（MPL-2.0 に基づき配置必須）:
MPL-2.0 のソースコード提供要件を満たすため、本パッケージ配布時には対応ソース ZIP（SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip）の配置・同梱が必須です。この ZIP には上記コミットの完全な上流ソースツリーに加え、pgextwin/ 配下のビルド追加物（windows-clock-shim.h、adapter.ps1、build-source-bundle.py、extension.json、MODIFICATIONS.md、NOTICE、tests/）が含まれます。上流ソースファイル自体は変更していません（詳細は MODIFICATIONS.md を参照してください）。
```

### 3-3. `packageInfo`（EN 正式案 — Draft）

```json
[
  "pg_uuidv7 Windows x64 (unofficial pgextwin build)",
  "Upstream repository: {upstreamRepository}",
  "Upstream ref: {upstreamRef}",
  "Upstream commit: {upstreamCommit}",
  "Source version: {version}",
  "SQL default version: 1.8",
  "PostgreSQL major: {pgMajor}",
  "PostgreSQL tested: {pgTested}",
  "Architecture: {architecture}",
  "License: MPL-2.0; see LICENSE, NOTICE, MODIFICATIONS.md",
  "Corresponding source (MPL-2.0 required): SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip must be placed in the release package.",
  "No shared_preload_libraries required; run CREATE EXTENSION pg_uuidv7."
]
```

### 3-4. `packageInfo`（JA 対訳 — 公開前ドラフト）

```text
pg_uuidv7 Windows x64（pgextwin 非公式ビルド）
上流リポジトリ: {upstreamRepository}
上流参照: {upstreamRef}
上流コミット: {upstreamCommit}
ソースバージョン: {version}
SQL default_version: 1.8
対象 PostgreSQL メジャー: {pgMajor}
検証済み PostgreSQL: {pgTested}
アーキテクチャ: {architecture}
ライセンス: MPL-2.0（同梱の LICENSE、NOTICE、MODIFICATIONS.md を参照）
対応ソース（MPL-2.0 要件により配置必須）: リリースパッケージには SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip の配置が必須です。
shared_preload_libraries 不要。CREATE EXTENSION pg_uuidv7 で有効化できます。
```

---

## 4. 本番適用時の最小チェック手順（本番リポ未変更）

1. `pg_stat_kcache`: `extensions/pg_stat_kcache/NOTICE` は EN 原文どおり維持（SHA-256 変更なし）、`extensions/pg_stat_kcache/extension.json` の `packaging.packageInfo` をセクション 2-3 へ最小整形する。
2. `pg_uuidv7`:
   - `extensions/pg_uuidv7/licenses/NOTICE` をセクション 3-1 へ更新し、`extension.json` 内 `license.files` の `licenses/NOTICE` SHA-256 を再計算・更新する。
   - **付帯修正確認**: `extensions/pg_uuidv7/licenses/MODIFICATIONS.md` 2行目に未展開の `$ExpectedTree` が残存しているため、正式適用時に実ツリー SHA `1a6d44954a01b37cf101ae681d62008bb20b511c` へ置換し、`licenses/MODIFICATIONS.md` の SHA-256 も再計算・更新する。
   - `extensions/pg_uuidv7/extension.json` の `packaging.packageInfo` をセクション 3-3 へ更新し、公開前ゲートとして `SOURCES/pg_uuidv7-1.8.0-corresponding-source.zip` の配置完了を必ず確認する。
3. 日本語案内・カタログ補足・リリースノートへ反映する際は公開前ドラフトバナーを外し、確定した公開日時・検証済みバージョンと整合させる。
