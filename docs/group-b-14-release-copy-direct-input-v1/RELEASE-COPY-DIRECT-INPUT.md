# グループB 候補化完了済み 14 件 正式公開用文面 直接入力（0/14 → 14/14, Draft Only）

> **Status**: Draft direct input only — **14 拡張はいずれも候補段階であり、現時点で正式収録・公開・署名・マージ・上流送信は未実施です。** `pgextwin/catalog` `registry/current.json` との照合により、対象 14 件はすべて**新規正式収録**（既収録拡張の更新 0 件）であることを確認済みです。staging / catalog の既存公開記録で確認できた範囲のみを根拠とし、正式公開時に確定する版・対応 PG 範囲・公開日・URL・SHA-256 等はすべて**「要確認・真正値へ差し替え」**として分離しています。私的マスタや非公開の準備内容は一切含みません。

## 対象範囲と対象外（グループB 計 26 件）

- **本パック対象（候補化完了済み 14 件・すべて新規正式収録）**:
  - **B1（6/6 件）**: `hll`, `pg_hashids`, `icu_ext`, `pgauditlogtofile`, `pgextwlist`, `sqlite_fdw`
  - **B2（5/5 件）**: `mongo_fdw`, `mysql_fdw`, `redis_fdw`, `tds_fdw`, `pg_clickhouse`
  - **B5（2/2 件）**: `pljava`, `plv8`
  - **B6（1/4 件）**: `pgsodium`
- **本パック対象外（未完分 12 件、別 PR `#1837` で管理）**:
  - **B3（0/4 件）**: `parquet_fdw`, `parquet_s3_fdw`, `pg_parquet`, `pg_mooncake`
  - **B4（0/5 件）**: `pg_graphql`, `pg_jsonschema`, `vectorscale`, `wrappers`, `zombodb`
  - **B6 残り（3/4 件）**: `citus`, `documentdb`, `pg_net`

## 1. 各件のカタログ紹介文（EN / JA）と収録告知の短文（EN / JA、対象 14 拡張）

### 1-1. `hll`（B1・新規正式収録候補 / category: `analytics`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that implements the HyperLogLog data structure for memory-efficient approximate distinct counting.
- **カタログ紹介文（JA）**: HyperLogLog データ構造を用いて、ユニーク件数を省メモリで近似計算するための PostgreSQL 拡張機能です。
- **収録告知の短文（EN）**: `hll` has been added to the pgextwin Windows x64 catalog, providing the HyperLogLog data structure for memory-efficient approximate distinct counting. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and SHA-256 checksums are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: HyperLogLog による省メモリな近似ユニーク件数計算を提供する `hll` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）や SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1758, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MurmurHash 等同梱依存の第三者ライセンス通知・ビルド条件（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-2. `pg_hashids`（B1・新規正式収録候補 / category: `utilities`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that provides Hashids encoding and decoding to convert integers to and from short string IDs.
- **カタログ紹介文（JA）**: 整数値を短い文字列 ID に相互変換（エンコード・デコード）するための Hashids 機能を提供する PostgreSQL 拡張機能です。
- **収録告知の短文（EN）**: `pg_hashids` has been added to the pgextwin Windows x64 catalog to provide Hashids encoding and decoding between integers and short string IDs. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and SHA-256 checksums are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: 整数値と短い文字列 ID の相互変換（Hashids）を提供する `pg_hashids` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）や SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1759, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 組み込み Hashids C の MIT 通知・採用タグ/コミット確定（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-3. `icu_ext`（B1・新規正式収録候補 / category: `text-search`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that exposes additional ICU (International Components for Unicode) functions such as collation, normalization, and text transformation.
- **カタログ紹介文（JA）**: ICU（International Components for Unicode）の照合順序・正規化・文字変換などの機能を PostgreSQL から利用できるようにする拡張機能です。
- **収録告知の短文（EN）**: `icu_ext` has been added to the pgextwin Windows x64 catalog, exposing additional ICU collation, normalization, and text transformation functions in PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and Windows notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: ICU の照合順序・正規化・文字変換関数を提供する `icu_ext` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、SHA-256 チェックサム、および Windows 環境での注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1757, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - Windows 上で使用する ICU ライブラリ・データ互換性およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-4. `pgauditlogtofile`（B1・新規正式収録候補 / category: `security`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that redirects pgAudit audit log entries to a dedicated log file separate from PostgreSQL's main server log.
- **カタログ紹介文（JA）**: pgAudit の監査ログを、PostgreSQL の標準ログとは別の独立したファイルへ出力するための拡張機能です。
- **収録告知の短文（EN）**: `pgauditlogtofile` has been added to the pgextwin Windows x64 catalog to route pgAudit audit logs to a dedicated file separate from PostgreSQL's main server log. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and prerequisites are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: pgAudit の監査ログを独立したファイルへ出力する `pgauditlogtofile` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、前提条件、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1761, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - pgAudit 連携前提および Windows ログ出力パス・権限制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-5. `pgextwlist`（B1・新規正式収録候補 / category: `security`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that allows non-superuser roles to install only explicitly allowlisted extensions.
- **カタログ紹介文（JA）**: スーパーユーザー権限を持たないユーザーに対しても、事前に許可した拡張機能のみインストールを許可するための PostgreSQL 拡張機能です。
- **収録告知の短文（EN）**: `pgextwlist` has been added to the pgextwin Windows x64 catalog, allowing non-superuser roles to install only explicitly allowlisted extensions. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and configuration notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: 非スーパーユーザーに対し許可済み拡張機能のみのインストールを認める `pgextwlist` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、設定前提、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1753, staging PR #1795, staging PR #1796, staging PR #1797, staging PR #1800, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - shared_preload_libraries 設定前提および拡張ホワイトリスト運用注記（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-6. `sqlite_fdw`（B1・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL foreign data wrapper (FDW) extension for querying and working with tables stored in SQLite databases.
- **カタログ紹介文（JA）**: 外部データラッパー（FDW）として SQLite データベース上のテーブルを PostgreSQL から参照・操作できるようにする拡張機能です。
- **収録告知の短文（EN）**: `sqlite_fdw` has been added to the pgextwin Windows x64 catalog as a foreign data wrapper for querying and working with SQLite database tables from PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and dependency notices are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: SQLite データベースのテーブルを PostgreSQL から参照・操作できる FDW 拡張機能 `sqlite_fdw` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、同梱依存通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1756, staging PR #1754, staging PR #1799, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 同梱 SQLite 依存の来歴・ライセンス通知および PG メジャー別対応枠（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-7. `mongo_fdw`（B2・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL foreign data wrapper (FDW) extension for querying and modifying MongoDB collections from PostgreSQL.
- **カタログ紹介文（JA）**: 外部データラッパー（FDW）として MongoDB のコレクションを PostgreSQL から参照・操作できるようにする拡張機能です。
- **収録告知の短文（EN）**: `mongo_fdw` has been added to the pgextwin Windows x64 catalog as a foreign data wrapper for querying and modifying MongoDB collections from PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and Windows dependency notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: MongoDB コレクションを PostgreSQL から参照・操作できる FDW 拡張機能 `mongo_fdw` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、依存通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1760, staging PR #1766, staging PR #1814, staging PR #1819, staging PR #1826, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MongoDB C Driver / Schannel 等の静的リンク・依存通知および機能制限（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-8. `mysql_fdw`（B2・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL foreign data wrapper (FDW) extension for querying and modifying tables in MySQL and MariaDB databases from PostgreSQL.
- **カタログ紹介文（JA）**: 外部データラッパー（FDW）として MySQL や MariaDB のテーブルを PostgreSQL から参照・操作できるようにする拡張機能です。
- **収録告知の短文（EN）**: `mysql_fdw` has been added to the pgextwin Windows x64 catalog as a foreign data wrapper for querying and modifying MySQL and MariaDB tables from PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and dependency notices are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: MySQL・MariaDB のテーブルを PostgreSQL から参照・操作できる FDW 拡張機能 `mysql_fdw` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、依存通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1760, staging PR #1767, staging PR #1815, staging PR #1818, staging PR #1820, staging PR #1827, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - MySQL / MariaDB クライアント依存およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-9. `redis_fdw`（B2・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL foreign data wrapper (FDW) extension for accessing and working with Redis data from PostgreSQL.
- **カタログ紹介文（JA）**: 外部データラッパー（FDW）として Redis のデータを PostgreSQL から参照・操作できるようにする拡張機能です。
- **収録告知の短文（EN）**: `redis_fdw` has been added to the pgextwin Windows x64 catalog as a foreign data wrapper for accessing Redis data from PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and bundled dependency notices are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: Redis のデータを PostgreSQL から参照・操作できる FDW 拡張機能 `redis_fdw` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、同梱依存通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1760, staging PR #1773, staging PR #1808, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク hiredis のバージョン・ライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-10. `tds_fdw`（B2・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL foreign data wrapper (FDW) extension for querying SQL Server and Sybase databases via the TDS protocol.
- **カタログ紹介文（JA）**: 外部データラッパー（FDW）として TDS プロトコル経由で SQL Server や Sybase のテーブルを PostgreSQL から参照できるようにする拡張機能です。
- **収録告知の短文（EN）**: `tds_fdw` has been added to the pgextwin Windows x64 catalog as a foreign data wrapper for querying SQL Server and Sybase databases over the TDS protocol. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and license/connection notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: TDS プロトコル経由で SQL Server・Sybase を参照できる FDW 拡張機能 `tds_fdw` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、依存ライセンス通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1760, staging PR #1765, staging PR #1811, staging PR #1823, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - FreeTDS 静的リンク構成・LGPL/ライセンス通知および接続制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-11. `pg_clickhouse`（B2・新規正式収録候補 / category: `fdw`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension for connecting to and querying data stored in ClickHouse from PostgreSQL.
- **カタログ紹介文（JA）**: PostgreSQL から ClickHouse 上のデータへ接続・クエリを実行できるようにする拡張機能です。
- **収録告知の短文（EN）**: `pg_clickhouse` has been added to the pgextwin Windows x64 catalog to connect to and query ClickHouse data from PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and dependency notices are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: PostgreSQL から ClickHouse 上のデータへ接続・クエリできる `pg_clickhouse` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、依存通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1760, staging PR #1774, staging PR #1813, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - libcurl (Schannel) 静的リンク依存およびライセンス通知（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-12. `pljava`（B5・新規正式収録候補 / category: `procedural-languages`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A procedural language extension that allows functions, stored procedures, and triggers written in Java to run inside PostgreSQL.
- **カタログ紹介文（JA）**: Java で記述した関数やストアドプロシージャ、トリガーなどを PostgreSQL 上で実行できるようにする手続き言語拡張機能です。
- **収録告知の短文（EN）**: `pljava` has been added to the pgextwin Windows x64 catalog, enabling Java functions, stored procedures, and triggers inside PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and JVM runtime prerequisites are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: Java で記述した関数やトリガーを PostgreSQL 上で実行できる手続き言語拡張機能 `pljava` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、JVM ランタイム要件、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1768, staging PR #1769, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - JVM ランタイム要件・環境変数設定手順および Windows 固有制約（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-13. `plv8`（B5・新規正式収録候補 / category: `procedural-languages`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A procedural language extension powered by the V8 JavaScript engine for writing and running functions and triggers in JavaScript inside PostgreSQL.
- **カタログ紹介文（JA）**: V8 JavaScript エンジンを組み込み、JavaScript で関数やトリガーを記述・実行できるようにする PostgreSQL 手続き言語拡張機能です。
- **収録告知の短文（EN）**: `plv8` has been added to the pgextwin Windows x64 catalog, bringing the V8 JavaScript engine to PostgreSQL for writing functions and triggers in JavaScript. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and bundled V8 notices are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: V8 エンジンにより JavaScript で関数・トリガーを記述できる手続き言語拡張機能 `plv8` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、同梱 V8 ライセンス通知、および SHA-256 チェックサムはカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1768, staging PR #1770, staging PR #1789, staging PR #1793, staging PR #1805, staging PR #1825, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク V8 の版・第三者ライセンス通知および PG メジャー別対応枠（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

### 1-14. `pgsodium`（B6・新規正式収録候補 / category: `security`）
- **区分**: 新規正式収録（`registry/current.json` 未収録を確認済み）
- **カタログ紹介文（EN）**: A PostgreSQL extension that exposes libsodium cryptographic functions such as encryption, decryption, hashing, and signing.
- **カタログ紹介文（JA）**: libsodium を用いた暗号化・復号・ハッシュ計算・署名などの暗号機能を PostgreSQL で利用できるようにする拡張機能です。
- **収録告知の短文（EN）**: `pgsodium` has been added to the pgextwin Windows x64 catalog to expose libsodium cryptographic functions in PostgreSQL. Signed packages, supported PostgreSQL major versions (`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`), and upstream maintenance notes are listed on the catalog page (`https://pgextwin.github.io/catalog/en/`).
- **収録告知の短文（JA）**: libsodium による暗号化・復号・ハッシュ・署名機能を提供する `pgsodium` を pgextwin Windows x64 カタログへ新たに収録しました。対応する PostgreSQL メジャーバージョン（`[要確認・真正値へ差し替え: 確定 PG メジャー範囲]`）、同梱依存通知、および上流保守状況の注記はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。
- **確認済み根拠**: staging PR #1772, staging PR #1783, staging PR #1785, staging PR #1786, staging PR #1787, staging PR #1788, catalog PR #32
- **未確認事項（要確認・真正値へ差し替え）**:
  - 正式収録版バージョン／タグ・コミット（要確認・真正値へ差し替え）
  - 確定対応 PostgreSQL メジャーバージョン範囲（要確認・真正値へ差し替え）
  - 静的リンク libsodium の版・通知、および上流非推奨化に関する補足注記（要確認）
  - 正式パッケージ公開日・アセット URL・SHA-256（要確認・真正値へ差し替え）

## 2. 14 件まとめ告知用短文（GitHub Discussions 一括投稿用テンプレート・各 4 文）

> **注意**: 以下は正式公開が完了したタイミングで、`[要確認・真正値へ差し替え: ...]` を実測の真正値に置換してから投稿するためのテンプレートです（現時点で正式収録済みではありません）。

### English (4 sentences)
We have updated the pgextwin Windows x64 catalog with 14 newly included extensions from our dependency-packaging track (`hll`, `pg_hashids`, `icu_ext`, `pgauditlogtofile`, `pgextwlist`, `sqlite_fdw`, `mongo_fdw`, `mysql_fdw`, `redis_fdw`, `tds_fdw`, `pg_clickhouse`, `pljava`, `plv8`, and `pgsodium`) (`[要確認・真正値へ差し替え: release date]`). Supported PostgreSQL major versions and exact release versions vary by extension (`[要確認・真正値へ差し替え: confirmed PG major versions and exact versions per extension]`). Each package is distributed through the signed catalog feed with provenance metadata, bundled dependency notices, and third-party license files, and can be verified and installed with `pgextwin` (`install` runs in dry-run mode by default; add `--apply` to write). Per-extension versions, SHA-256 checksums, and any Windows-specific notes or prerequisites are published on the catalog page (`https://pgextwin.github.io/catalog/en/`).

### 日本語 (4文)
Windows x64 向け pgextwin カタログを更新し、依存構成を整備した 14 拡張機能（`hll`・`pg_hashids`・`icu_ext`・`pgauditlogtofile`・`pgextwlist`・`sqlite_fdw`・`mongo_fdw`・`mysql_fdw`・`redis_fdw`・`tds_fdw`・`pg_clickhouse`・`pljava`・`plv8`・`pgsodium`）を新たに収録しました（`[要確認・真正値へ差し替え: 公開日]`）。各拡張の確定収録バージョンおよび対応 PostgreSQL メジャーバージョン範囲は拡張ごとに異なります（`[要確認・真正値へ差し替え: 各拡張の確定バージョンおよび対応 PG メジャー範囲]`）。各パッケージは来歴情報および同梱依存物の第三者ライセンス表記を添えて署名付きカタログフィードから配布しており、`pgextwin` CLI（`install` は既定ドライラン、`--apply` 指定時に配置）で確認・導入できます。拡張ごとの収録バージョン、SHA-256 チェックサム、および Windows 環境での前提条件・注意点はカタログページ（`https://pgextwin.github.io/catalog/ja/`）に掲載しています。

## 3. 公開直前チェックリスト（正式公開時に差し替える真正値の一覧）

- [ ] 対象 14 拡張それぞれの正式採用バージョン・packagingRevision・上流タグ／コミット SHA を真正値へ差し替え
- [ ] 対象 14 拡張それぞれの確定対応 PostgreSQL メジャーバージョン範囲を真正値へ差し替え
- [ ] 各スロットのダウンロード URL・アセット名・SHA-256 ハッシュおよび署名付き install grant の一致確認
- [ ] 同梱依存ライブラリ（SQLite / MongoDB C Driver / MySQL / hiredis / FreeTDS / libcurl / V8 / libsodium / ICU / Hashids 等）の LICENSE・THIRD-PARTY-NOTICES.md 整合
- [ ] site/data/package-meta.json（hasPatches・officialUrl・upstreamUpdatedOn・packagePublishedOn）および package-limitations.json の更新確認
- [ ] site/data/not-included.json から除外される項目がある場合、非収録件数・分類件数・tools/site/build_site.py --check の整合確認
- [ ] 告知文の [要確認・真正値へ差し替え: ...] をすべて実測値へ置換し、オーナーの最終承認を得てから公開・投稿すること
