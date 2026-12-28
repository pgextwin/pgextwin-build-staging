# 構成部品条件グループ B2（5 件）direct input bundle

- **進捗位置づけ**: `B2直接入力 5/5 件（1 束）`（送信・投稿・dispatch・正式収録・公開・署名・マージは未実施）
- **厳守フラグ**: `sent: false` / `approved: false` / `published: false` / `dispatched: false`
- **対象件数**: B2 **`5 件`**（構成部品条件グループ B `26 件` のうち外部クライアントライブラリ接続系 5 件）
- **全体グループ件数（個別非開示）**: A `8 件` ／ B `26 件` ／ C `12 件` ／ D `2 件`（計 `48 件`）。本 B2 の 5 件以外の個別名・内容は一切掲載しません。

---

## 1. B2 5 件 一覧（固定タグ・リンク形態・最初の 1 枠）

| 順 | 拡張名 | 公式リポジトリ | 固定タグ / commit SHA（2026-12-28 実測） | クライアントライブラリ | 推奨リンク形態 | 最初に dispatch 可能な 1 枠 | オーナー判断 |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | **`redis_fdw`** | `pg-redis-fdw/redis_fdw` | `v3.0.0` / `44cb2f1491ca31ad7d331f15516fdde16f5dac04` | **hiredis**（BSD-3-Clause） | 静的または動的（BSD-3-Clause 通知同梱） | **PG 17 x64**（1 枠先行） | 静的／動的の固定 |
| 2 | **`pg_clickhouse`** | `ClickHouse/pg_clickhouse` | `v0.11.1` / `36c797a8a07af7656dbaef2c57677072f63ed23c` | **libcurl**（curl ライセンス） | **静的リンク＋Windows Schannel TLS**（`http` 拡張と同方針） | **PG 17 x64**（1 枠先行） | 既存 Schannel 方針踏襲の確認 |
| 3 | **`tds_fdw`** | `tds-fdw/tds_fdw` | `v2.0.6` / `15d8d5179a853cc07de67b4ea1366c12d5d1a0c9` | **FreeTDS**（LGPL-2.0+） | **動的リンク（`libsybdb` / FreeTDS DLL 分離同梱）** | **PG 17 x64**（1 枠先行） | FreeTDS 固定版・OpenSSL 扱い確認 |
| 4 | **`mongo_fdw`** | `EnterpriseDB/mongo_fdw` | `REL-5_6_0` / `9f7a925acb72f7b2f4128316eb82006671b8b31a` | **Mongo C Driver (`libmongoc` / `libbson`)**（Apache-2.0） | **動的リンク（DLL 同梱＋NOTICE 付）** | **PG 17 x64**（1 枠先行） | OpenSSL（EDB 既設 vs Schannel）確定 |
| 5 | **`mysql_fdw`** | `EnterpriseDB/mysql_fdw` | `REL-2_10_0` / `de822edd6c1229677d9a9174d2d3b10082d59d24` | **MySQL Connector/C（GPL-2.0）または MariaDB Connector/C（LGPL-2.1）** | **動的リンク（LGPL の MariaDB Connector/C 優先を推奨）** | **PG 17 x64**（1 枠先行） | **GPL 系クライアント回避／動的リンク方針の確定（必須）** |

---

## 2. 各件の詳細（リンク形態・通知条件・GPL 切り分け・OpenSSL 根拠・最初の 1 枠）

### 2.1 `redis_fdw`（順 1 — `hiredis`）
- **リンク形態・通知条件**:
  - `hiredis`（BSD-3-Clause）を静的リンクまたは動的リンク（`hiredis.dll` 同梱）で組み込む。
  - 本体ライセンス原文および `hiredis` の BSD-3-Clause 著作権表示を `THIRD-PARTY-NOTICES.txt` へ収録し、ZIP へ同梱する。
- **TLS / OpenSSL 条件**: TLS 非利用ビルド（標準 TCP）は OpenSSL 不要。TLS 有効ビルド（`hiredis_ssl`）を行う場合は、**EDB（PostgreSQL 公式 Windows 配布物）既設の OpenSSL DLL への動的リンク**とし、独自 OpenSSL DLL は同梱しない（`dumpbin /dependents` で確認）。
- **最初の 1 枠（PG 17 x64）**: 固定タグ `v3.0.0` で `redis_fdw.dll` 生成 → `CREATE EXTENSION redis_fdw;` スモーク。
- **オーナー判断事項**: `hiredis` を静的リンク（単一 DLL 運用が簡単）とするか動的リンクとするか、および初回は非 TLS ビルドで進めるか（推奨: 非 TLS・`hiredis` 静的リンクで 1 枠検証）。

### 2.2 `pg_clickhouse`（順 2 — `curl`）
- **リンク形態・通知条件**:
  - HTTP 通信に **`libcurl`** を利用。既に公開中の `http` 拡張と同様に **Windows Schannel TLS 対応の `libcurl` 静的リンク**を第一候補とし、OpenSSL 同梱自体を回避する（OpenSSL 依存を不要化）。
  - 本体 `Apache-2.0` ライセンス（`LICENSE` / `NOTICE`）に加え、`libcurl` の著作権・許諾表示（curl license）を `THIRD-PARTY-NOTICES.txt` へ収録する。
- **最初の 1 枠（PG 17 x64）**: 固定タグ `v0.11.1` で `pg_clickhouse.dll` 生成 → `dumpbin /dependents` で OpenSSL DLL 非依存を確認 → `CREATE EXTENSION pg_clickhouse;` スモーク。
- **オーナー判断事項**: `http` 拡張と同様の「`libcurl` 静的リンク＋Windows Schannel TLS」方針を踏襲してよいか（推奨: 踏襲）。

### 2.3 `tds_fdw`（順 3 — `FreeTDS`）
- **リンク形態・通知条件**:
  - **FreeTDS（`libsybdb`、LGPL-2.0+）** を利用。LGPL の再リンク可能性（差し替え可能性）要件を明確に満たすため、**静的リンクは避け動的リンク（FreeTDS DLL 分離同梱）** を推奨する。
  - 本体ライセンス原文に加え、FreeTDS の LGPL-2.0+ ライセンス全文・固定バージョン・ソース取得先 URL を `THIRD-PARTY-NOTICES.txt` へ収録する。
- **TLS / OpenSSL 条件**: FreeTDS を Windows SSPI/Schannel でビルドできる場合は OpenSSL 非依存とする。OpenSSL を使う構成とする場合は、**EDB 既設 OpenSSL DLL への動的リンク**（自前同梱なし）に限定する。
- **最初の 1 枠（PG 17 x64）**: 固定タグ `v2.0.6` で `tds_fdw.dll`＋FreeTDS DLL 生成 → `dumpbin /dependents` 確認 → `CREATE EXTENSION tds_fdw;` スモーク。
- **オーナー判断事項**: FreeTDS の TLS バックエンド（Windows SSPI 優先 vs EDB 既設 OpenSSL）および同梱する FreeTDS 固定版の確定。

### 2.4 `mongo_fdw`（順 4 — `Mongo C Driver`）
- **リンク形態・通知条件**:
  - `EnterpriseDB/mongo_fdw` 本体は **`LGPL-3.0`**。接続先の **Mongo C Driver（`libmongoc` / `libbson`、Apache-2.0）** を利用するため、`mongo_fdw` 本体の LGPL-3.0 全文と `libmongoc` / `libbson` の Apache-2.0 ライセンス・`NOTICE` を必ず ZIP へ同梱する。
  - LGPL-3.0 拡張として再配布しやすく、依存更新も分離できるよう **`libmongoc` / `libbson` は動的リンク（DLL 同梱）** を推奨する。
- **EDB 既設 OpenSSL 根拠**: `libmongoc` は Windows では Schannel（OS 標準 TLS）または OpenSSL を選択可能。OpenSSL を選ぶ場合は、**PostgreSQL 公式（EDB）Windows x64 配布物に既設の OpenSSL DLL へ動的リンク**する根拠（独自 OpenSSL DLL の重複配布・脆弱性更新責任の二重化・バージョン衝突を回避するため）を採用する。
- **最初の 1 枠（PG 17 x64）**: 固定タグ `REL-5_6_0` で `mongo_fdw.dll`＋依存 DLL 生成 → `CREATE EXTENSION mongo_fdw;` スモーク。
- **オーナー判断事項**: `libmongoc` の TLS バックエンドを Windows Schannel にするか EDB 既設 OpenSSL 動的リンクにするかの確定（推奨: 競合回避のため Schannel 優先、不可の場合のみ EDB 既設 OpenSSL 動的リンク）。

### 2.5 `mysql_fdw`（順 5 — `MySQL Connector/C` / `MariaDB Connector/C`・GPL 切り分け）
- **GPL 系クライアントのリンク条件切り分け（最重要）**:
  - **`MySQL Connector/C`（`libmysql.dll`）**: 原則 **GPL-2.0**（Oracle FOSS Exception の適用条件は複雑なため注意が必要）。拡張 DLL へ **静的リンク** すると配布物全体へ GPL 要件が波及しやすく、他拡張・カタログ標準の寛容な配布方針と衝突リスクが高い。
  - **`MariaDB Connector/C`（`libmariadb.dll`）**: **LGPL-2.1**。**動的リンク（DLL 分離同梱）** で提供すれば、再リンク可能性・ソース取得先・LGPL-2.1 全文同梱の要件を満たしたうえで、`mysql_fdw` 本体ライセンスとの両立リスクを大幅に下げられる。
- **推奨リンク形態・通知条件**: **`MariaDB Connector/C`（LGPL-2.1）への動的リンク**を第一候補とし、本体ライセンス・LGPL-2.1 全文・固定バージョン・ソース入手先 URL を `THIRD-PARTY-NOTICES.txt` へ収録する。`MySQL Connector/C`（GPL-2.0）を使う場合は、利用者側で別途配置する非同梱（外部依存）とする選択肢に限定する。
- **OpenSSL 条件**: MariaDB Connector/C は Windows Schannel（標準 TLS）ビルドを優先し、OpenSSL が必要な場合のみ EDB 既設 OpenSSL への動的リンクとする。
- **最初の 1 枠（PG 17 x64）**: 固定タグ `REL-2_10_0` で `mysql_fdw.dll`（MariaDB Connector/C 動的リンク）生成 → `CREATE EXTENSION mysql_fdw;` スモーク。
- **オーナー判断事項（必須）**:
  - 選択肢 1（推奨）: **`MariaDB Connector/C`（LGPL-2.1）を動的リンク（DLL 分離同梱）** で採用し、LGPL 通知・ソース入手先を明記する。
  - 選択肢 2: `MySQL Connector/C`（GPL-2.0）を採用する場合はバイナリ非同梱（利用者側配置）とし、再配布リスクを回避する。
