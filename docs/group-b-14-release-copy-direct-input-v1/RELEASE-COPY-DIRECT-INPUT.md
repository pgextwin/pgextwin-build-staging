# グループB候補 14件 正式公開用文面 直接入力（Draft Only）

> **Status**: Draft direct input only — **14 拡張はいずれも候補段階であり、現時点で正式収録・公開・署名・マージ・上流送信は未実施です。** staging / catalog の既存記録で確認できた候補化完了済み 14 件（B1: 6件・B2: 5件・B5: 2件・B6: 1件 `pgsodium`）のみを対象とし、未完分 12 件（B3 0/4・B4 0/5・B6 残り 3/4）は対象外として明記しています。正式公開時に確定する版・対応 PG 範囲・公開日・URL・SHA-256 等はすべて**「要確認・真正値へ差し替え」**としています。

## 対象範囲と対象外（計 26 件）

- **対象（候補化完了済み 14 件）**:
  - **B1（6/6 件）**: `hll`, `pg_hashids`, `icu_ext`, `pgauditlogtofile`, `pgextwlist`, `sqlite_fdw`
  - **B2（5/5 件）**: `mongo_fdw`, `mysql_fdw`, `redis_fdw`, `tds_fdw`, `pg_clickhouse`
  - **B5（2/2 件）**: `pljava`, `plv8`
  - **B6（1/4 件）**: `pgsodium`
- **対象外（未完分 12 件）**:
  - **B3（0/4 件）**: `parquet_fdw`, `parquet_s3_fdw`, `pg_parquet`, `pg_mooncake`
  - **B4（0/5 件）**: `pg_graphql`, `pg_jsonschema`, `vectorscale`, `wrappers`, `zombodb`
  - **B6 残り（3/4 件）**: `citus`, `documentdb`, `pg_net`

---

## 1. Website / Catalog 紹介文（EN / JA、対象 14 拡張）

### 1-1. `hll`（B1・候補段階 / category: `analytics`）
- **EN**: A PostgreSQL extension that implements the HyperLogLog data structure for memory-efficient approximate distinct counting.
- **JA**: HyperLogLog データ構造を用いて、ユニーク件数を省メモリで近似計算するための PostgreSQL 拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1758, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MurmurHash 等同梱依存の第三者ライセンス通知・ビルド条件（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-2. `pg_hashids`（B1・候補段階 / category: `utilities`）
- **EN**: A PostgreSQL extension that provides Hashids encoding and decoding to convert integers to and from short string IDs.
- **JA**: 整数値を短い文字列 ID に相互変換（エンコード・デコード）するための Hashids 機能を提供する PostgreSQL 拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1759, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 組み込み Hashids C の MIT 通知・採用タグ/コミット確定（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-3. `icu_ext`（B1・候補段階 / category: `text-search`）
- **EN**: A PostgreSQL extension that exposes additional ICU (International Components for Unicode) functions such as collation, normalization, and text transformation.
- **JA**: ICU（International Components for Unicode）の照合順序・正規化・文字変換などの機能を PostgreSQL から利用できるようにする拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1757, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Windows 上で使用する ICU ライブラリ・データ互換性およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-4. `pgauditlogtofile`（B1・候補段階 / category: `security`）
- **EN**: A PostgreSQL extension that redirects pgAudit audit log entries to a dedicated log file separate from PostgreSQL's main server log.
- **JA**: pgAudit の監査ログを、PostgreSQL の標準ログとは別の独立したファイルへ出力するための拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1761, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - pgAudit 連携前提および Windows ログ出力パス・権限制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-5. `pgextwlist`（B1・候補段階 / category: `security`）
- **EN**: A PostgreSQL extension that allows non-superuser roles to install only explicitly allowlisted extensions.
- **JA**: スーパーユーザー権限を持たないユーザーに対しても、事前に許可した拡張機能のみインストールを許可するための PostgreSQL 拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1753, staging PR #1795, staging PR #1796, staging PR #1797, staging PR #1800, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - shared_preload_libraries 設定前提および拡張ホワイトリスト運用注記（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-6. `sqlite_fdw`（B1・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying and working with tables stored in SQLite databases.
- **JA**: 外部データラッパー（FDW）として SQLite データベース上のテーブルを PostgreSQL から参照・操作できるようにする拡張機能です。
- **参照記録**: staging PR #1756, staging PR #1754, staging PR #1799, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 同梱 SQLite 依存の来歴・ライセンス通知および PG メジャー別対応枠（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-7. `mongo_fdw`（B2・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying and modifying MongoDB collections from PostgreSQL.
- **JA**: 外部データラッパー（FDW）として MongoDB のコレクションを PostgreSQL から参照・操作できるようにする拡張機能です。
- **参照記録**: staging PR #1760, staging PR #1766, staging PR #1814, staging PR #1819, staging PR #1826, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MongoDB C Driver / Schannel 等の静的リンク・依存通知および機能制限（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-8. `mysql_fdw`（B2・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying and modifying tables in MySQL and MariaDB databases from PostgreSQL.
- **JA**: 外部データラッパー（FDW）として MySQL や MariaDB のテーブルを PostgreSQL から参照・操作できるようにする拡張機能です。
- **参照記録**: staging PR #1760, staging PR #1767, staging PR #1815, staging PR #1818, staging PR #1820, staging PR #1827, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MySQL / MariaDB クライアント依存およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-9. `redis_fdw`（B2・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for accessing and working with Redis data from PostgreSQL.
- **JA**: 外部データラッパー（FDW）として Redis のデータを PostgreSQL から参照・操作できるようにする拡張機能です。
- **参照記録**: staging PR #1760, staging PR #1773, staging PR #1808, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク hiredis のバージョン・ライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-10. `tds_fdw`（B2・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL foreign data wrapper (FDW) extension for querying SQL Server and Sybase databases via the TDS protocol.
- **JA**: 外部データラッパー（FDW）として TDS プロトコル経由で SQL Server や Sybase のテーブルを PostgreSQL から参照できるようにする拡張機能です。
- **参照記録**: staging PR #1760, staging PR #1765, staging PR #1811, staging PR #1823, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - FreeTDS 静的リンク構成・LGPL/ライセンス通知および接続制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-11. `pg_clickhouse`（B2・候補段階 / category: `fdw`）
- **EN**: A PostgreSQL extension for connecting to and querying data stored in ClickHouse from PostgreSQL.
- **JA**: PostgreSQL から ClickHouse 上のデータへ接続・クエリを実行できるようにする拡張機能です。
- **参照記録**: staging PR #1760, staging PR #1774, staging PR #1813, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - libcurl (Schannel) 静的リンク依存およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-12. `pljava`（B5・候補段階 / category: `procedural-languages`）
- **EN**: A procedural language extension that allows functions, stored procedures, and triggers written in Java to run inside PostgreSQL.
- **JA**: Java で記述した関数やストアドプロシージャ、トリガーなどを PostgreSQL 上で実行できるようにする手続き言語拡張機能です。
- **参照記録**: staging PR #1768, staging PR #1769, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - JVM ランタイム要件・環境変数設定手順および Windows 固有制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-13. `plv8`（B5・候補段階 / category: `procedural-languages`）
- **EN**: A procedural language extension powered by the V8 JavaScript engine for writing and running functions and triggers in JavaScript inside PostgreSQL.
- **JA**: V8 JavaScript エンジンを組み込み、JavaScript で関数やトリガーを記述・実行できるようにする PostgreSQL 手続き言語拡張機能です。
- **参照記録**: staging PR #1768, staging PR #1770, staging PR #1789, staging PR #1793, staging PR #1805, staging PR #1825, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク V8 の版・第三者ライセンス通知および PG メジャー別対応枠（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-14. `pgsodium`（B6・候補段階 / category: `security`）
- **EN**: A PostgreSQL extension that exposes libsodium cryptographic functions such as encryption, decryption, hashing, and signing.
- **JA**: libsodium を用いた暗号化・復号・ハッシュ計算・署名などの暗号機能を PostgreSQL で利用できるようにする拡張機能です。
- **参照記録**: staging PR #1772, staging PR #1783, staging PR #1785, staging PR #1786, staging PR #1787, staging PR #1788, catalog PR #32
- **要確認・真正値へ差し替え**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク libsodium の版・通知、および上流非推奨化に関する補足注記（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

---

## 2. 告知用短文（GitHub Discussions 投稿用テンプレート・各 4 文）

> **注意**: 以下は正式公開が完了したタイミングで、`[要確認・真正値へ差し替え: ...]` を実測の真正値に置換してから投稿するためのテンプレートです（現時点で正式収録済みではありません）。

### English (4 sentences)
We have updated the pgextwin Windows x64 catalog with 14 newly included extensions from our dependency-packaging track (`hll`, `pg_hashids`, `icu_ext`, `pgauditlogtofile`, `pgextwlist`, `sqlite_fdw`, `mongo_fdw`, `mysql_fdw`, `redis_fdw`, `tds_fdw`, `pg_clickhouse`, `pljava`, `plv8`, and `pgsodium`) (`[要確認・真正値へ差し替え: release date]`). Supported PostgreSQL major versions and exact release versions vary by extension (`[要確認・真正値へ差し替え: confirmed PG major versions and exact versions per extension]`). Each package is distributed through the signed catalog feed with provenance metadata, bundled dependency notices, and third-party license files, and can be verified and installed with `pgextwin` (`install` runs in dry-run mode by default; add `--apply` to write). Per-extension versions, SHA-256 checksums, and any Windows-specific notes or prerequisites are published on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### 日本語 (4文)
Windows x64 向け pgextwin カタログを更新し、依存構成を整備した 14 拡張機能（`hll`・`pg_hashids`・`icu_ext`・`pgauditlogtofile`・`pgextwlist`・`sqlite_fdw`・`mongo_fdw`・`mysql_fdw`・`redis_fdw`・`tds_fdw`・`pg_clickhouse`・`pljava`・`plv8`・`pgsodium`）を新たに収録しました（`[要確認・真正値へ差し替え: 公開日]`）。各拡張の確定収録バージョンおよび対応 PostgreSQL メジャーバージョン範囲は拡張ごとに異なります（`[要確認・真正値へ差し替え: 各拡張の確定バージョンおよび対応 PG メジャー範囲]`）。各パッケージは来歴情報および同梱依存物の第三者ライセンス表記を添えて署名付きカタログフィードから配布しており、`pgextwin` CLI（`install` は既定ドライラン、`--apply` 指定時に配置）で確認・導入できます。拡張ごとの収録バージョン、SHA-256 チェックサム、および Windows 環境での前提条件・注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

---

## 3. 公開直前チェックリスト（正式公開時に差し替える真正値の一覧）

- [ ] 対象 14 拡張それぞれの正式採用バージョン・packagingRevision・上流タグ／コミット SHA を真正値へ差し替え
- [ ] 対象 14 拡張それぞれの確定対応 PostgreSQL メジャーバージョン範囲を真正値へ差し替え
- [ ] 各スロットのダウンロード URL・アセット名・SHA-256 ハッシュおよび署名付き install grant の一致確認
- [ ] 同梱依存ライブラリ（SQLite / MongoDB C Driver / MySQL / hiredis / FreeTDS / libcurl / V8 / libsodium / ICU / Hashids 等）の LICENSE・THIRD-PARTY-NOTICES.md 整合
- [ ] site/data/package-meta.json（hasPatches・officialUrl・upstreamUpdatedOn・packagePublishedOn）および package-limitations.json の更新確認
- [ ] site/data/not-included.json から除外される項目がある場合、非収録件数・分類件数・tools/site/build_site.py --check の整合確認
- [ ] 告知文の [要確認・真正値へ差し替え: ...] をすべて実測値へ置換し、オーナーの最終承認を得てから公開・投稿すること
