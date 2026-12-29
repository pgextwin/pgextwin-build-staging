# 第 6 手 直接入力統合パック：『対応中一覧の公開・Website 反映』＋『非収録ページ分類』（EN / JA・最新化ドラフト）

- **対象**: 第 6 手の公開文面直接入力 2 件（① 非収録ページ 4 分類 30 件 `9/7/5/9`、② 対応中一覧ページ 9 件 Website 反映 — `pgagent` 対象外移動確定後）
- **ステータス**: ドラフト（**未公開・未正式収録・未マージ・未署名・上流未送信**）
- **公開可能項目限定**: 各エントリは公開可能な 5 項目（`id`・表示名・理由・最終確認日・公式リンク）のみを記載し、私的マスタの転記や非公開情報は一切含めていません。
- **照合元**: `pgextwin/catalog` PR `#32`（HEAD `cbfd729ddde26f28519a395092b076c4dea29903`）・PR `#33`（HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`）、`staging` `#1853`・`#1855`・`#1889`（HEAD `8f8ded772ae8f0aaf30c29e12b25c02afbedde15`）
- **最新確定状態の反映**: C1 機能保証 `3/3` 完了・B4 対象 4 機能保証 `4/4` 完了・B3 `pg_parquet` 中央接続 Run `52419530924` PASS（Artifact `18104311785` 検収済・B3機能保証 `2/3`・B3中央接続ready `2/3`）・据え置き 5 件（`citus` は `ineligible-by-terms`、`zombodb`・`pg_mooncake`・`documentdb`・`pg_net` は `out-of-scope` で不変）・**`pgagent` は廃止告知による正式収録見送り確定のため `in-progress` → `out-of-scope` へ分類確定**。

## Part 0. 正式収録判断連動の件数差替表（判断確定後に数値を差し替えるだけで即適用）

- **確定ベースライン（`pgagent` 対象外移動確定・正式収録判断前）**: 対応中 **`9`** / 対応予定 **`7`** / 条件により収録不可 **`5`** / 対象外 **`9`**（非収録合計 **`30`**・対応中一覧 **`9`**）
- **差替公式**: 対応中 9 件のうち正式収録確定となった件数を $k$（$0 \le k \le 9$）とすると、**対応中 = $9 - k$**、**対応予定 = $7$**、**条件により収録不可 = $5$**、**対象外 = $9$**、**非収録合計 = $30 - k$**、**対応中一覧 = $9 - k$**。

### 0-1. 対応中 9 件のグループ別スイッチ（収録なら削除／据え置きなら維持）

| 正式収録判断グループ | `not-included.json` 内対象（計 9 件） | 収録確定時の増減 | 据え置き時の増減 |
|---|---|---:|---:|
| グループA（3件中 2件が30件内） | `pg_uuidv7`, `pg_similarity`（2件） | 対応中 `-2` / 合計 `-2` | `0` |
| グループB 既完了14件（14件中 5件が30件内） | `hll`, `sqlite_fdw`, `icu_ext`, `pg_hashids`, `pgsodium`（5件） | 対応中 `-5` / 合計 `-5` | `0` |
| グループB4 対象4（機能保証4/4完了・4件中 1件が30件内） | `pg_jsonschema`（1件） | 対応中 `-1` / 合計 `-1` | `0` |
| 第5手-1 `pg_statsinfo`（Catalog/CLI `#1857`・判断待ち） | `pg_statsinfo`（1件） | 対応中 `-1` / 合計 `-1` | `0` |

### 0-2. 代表シナリオ別の件数差替表

| シナリオ | 収録確定数 $k$ | 対応中 | 対応予定 | 条件により収録不可 | 対象外 | 非収録合計 | 対応中一覧 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **S0**: 判断前ベースライン（pgagent対象外移動確定・k=0） | 0 | **9** | 7 | 5 | 9 | **30** | **9** |
| **S1**: pg_statsinfo以外8件を正式収録・pg_statsinfoのみ据え置き（k=8） | 8 | **1** | 7 | 5 | 9 | **22** | **1** |
| **S2**: 対応中9件すべて正式収録確定（k=9） | 9 | **0** | 7 | 5 | 9 | **21** | **0** |

- **30 件ベースライン外の項目（自動加算しない）**: C1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`）、B4 残り3件（`vectorscale`・`pg_graphql`・`wrappers`）、B3 `pg_parquet`（中央接続 Run `52419530924` PASS・Artifact `18104311785` 検収済）、B3 据え置き退避（`parquet_fdw`・`parquet_s3_fdw`）、グループA 残り1件（`pg_stat_kcache`）、`odbc_fdw` は現行 `not-included.json`（30件）に未登録のため、正式収録確定時は上記件数へ影響しません（据え置き時に新規で非収録へ載せる場合のみオーナー指定で個別追加）。

## Part A. 非収録ページ 4 分類（30 件: 9 / 7 / 5 / 9、`pgagent` 対象外移動確定後）公開文面（EN / JA）

- **EN Title / Heading**: `Not Included Extensions` — This page lists 30 PostgreSQL extensions and related items that are not currently included in the pgextwin Windows x64 catalog, grouped into four categories by current status and eligibility.
- **JA タイトル / 見出し**: `非収録の拡張機能` — 現在 pgextwin の Windows x64 カタログに収録していない 30 件の拡張機能・関連項目について、現在の対応状況および収録可否の観点から 4 つの分類に整理して掲載しています。

| 順序 | category ID | 見出し（JA） | Heading（EN） | 件数 |
|---:|---|---|---|---:|
| 1 | `in-progress` | 対応中 | In progress | 9 |
| 2 | `planned` | 対応予定（返事・リリース待ち） | Planned (awaiting upstream response or release) | 7 |
| 3 | `ineligible-by-terms` | 条件により収録不可 | Not eligible under current terms | 5 |
| 4 | `out-of-scope` | 対象外 | Out of scope | 9 |

### A-1. 対応中 / In progress（9 件）
- **分類説明（JA）**: Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **Category Description (EN)**: Extensions currently under active investigation, Windows build verification, or packaging work.

- **`pg_uuidv7`** — pg_uuidv7 / pg_uuidv7
  - **JA**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
  - **EN**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/fboulnois/pg_uuidv7
- **`hll`** — postgresql-hll / postgresql-hll
  - **JA**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
  - **EN**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/citusdata/postgresql-hll
- **`pg_jsonschema`** — pg_jsonschema / pg_jsonschema
  - **JA**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
  - **EN**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/supabase/pg_jsonschema
- **`sqlite_fdw`** — sqlite_fdw / sqlite_fdw
  - **JA**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
  - **EN**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/pgspider/sqlite_fdw
- **`icu_ext`** — icu_ext / icu_ext
  - **JA**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
  - **EN**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/dverite/icu_ext
- **`pg_hashids`** — pg_hashids / pg_hashids
  - **JA**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
  - **EN**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/iCyberon/pg_hashids
- **`pg_statsinfo`** — pg_statsinfo（NTT） / pg_statsinfo
  - **JA**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
  - **EN**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/ossc-db/pg_statsinfo
- **`pg_similarity`** — pg_similarity / pg_similarity
  - **JA**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
  - **EN**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/eulerto/pg_similarity
- **`pgsodium`** — pgsodium / pgsodium
  - **JA**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
  - **EN**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/michelp/pgsodium

### A-2. 対応予定（返事・リリース待ち） / Planned (awaiting upstream response or release)（7 件）
- **分類説明（JA）**: ライセンス確認の回答待ちや、上流での Windows 修正・次期リリースを待ってから対応を進める予定の拡張機能です。
- **Category Description (EN)**: Extensions awaiting upstream responses on licensing, Windows fixes, or upcoming releases before packaging can proceed.

- **`pgroonga`** — PGroonga / PGroonga
  - **JA**: 対象Windows ZIPの同梱依存物について、正確なソース版とライセンス通知の結び付けを確認できていません。次のリリースでの上流対応を待っています。
  - **EN**: The exact bundled source versions and license notices for the reviewed Windows ZIPs have not been fully established. Upstream plans to address them in a future release.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://pgroonga.github.io/
- **`pg_lockout`** — pg_lockout / pg_lockout
  - **JA**: CYBERTECのPG17向け公式ZIPは確認済みです。対象バイナリのライセンスと通知について供給元の書面回答を待っています。
  - **EN**: CYBERTEC lists the reviewed PostgreSQL 17 Windows ZIP. Written confirmation of its binary license and notices is pending.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.cybertec-postgresql.com/
- **`pg_prohibit_commands`** — pg_prohibit_commands / pg_prohibit_commands
  - **JA**: CYBERTECのPG17向け公式ZIPは確認済みです。対象バイナリのライセンスと通知について供給元の書面回答を待っています。
  - **EN**: CYBERTEC lists the reviewed PostgreSQL 17 Windows ZIP. Written confirmation of its binary license and notices is pending.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.cybertec-postgresql.com/
- **`semver`** — semver / semver
  - **JA**: Windows/MSVCでの宣言と整数境界の上流修正待ちです。
  - **EN**: A Windows/MSVC declaration fix and integer-range handling remain unresolved upstream.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/theory/pg-semver
- **`sslutils`** — sslutils / sslutils
  - **JA**: ルートのライセンスとCソースの表記が一致しないため、この版のWindowsバイナリは次の構成に収録しません。再配布条件は権利者に確認中です。
  - **EN**: This Windows build is not included in the next catalog while the rights holder clarifies the difference between the root license and the C source notice.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/EnterpriseDB/sslutils
- **`file_textarray_fdw`** — file_textarray_fdw / file_textarray_fdw
  - **JA**: PG15～19向けソースのMETA.jsonにはPostgreSQL Licenseとありますが、対象版のライセンス本文が確認できず、上流の回答を待っています。Windows配布物も未検証です。
  - **EN**: The PostgreSQL 15–19 source branches declare the PostgreSQL License in META.json, but the full terms for the reviewed versions are not established. An upstream reply is pending and Windows packages remain unverified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/adunstan/file_text_array_fdw
- **`pldotnet`** — PL/.NET / PL/.NET
  - **JA**: 公開RCの上流配布はLinux向けで、Windowsパッケージは未提供と明記されています。
  - **EN**: The published RC documents Linux packaging and explicitly says it is not packaged for Windows.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/Brick-Abode/pldotnet

### A-3. 条件により収録不可 / Not eligible under current terms（5 件）
- **分類説明（JA）**: 現在のライセンス条件や再配布条件のもとではカタログへ収録できない項目です。
- **Category Description (EN)**: Items that cannot be redistributed in the catalog under their current license or distribution terms.

- **`edb_language_pack`** — EDB Language Pack / EDB Language Pack
  - **JA**: Windows向けの公式一覧ではPG15は3.13-2、PG16は4.12-2です。各配布物の条件・通知は未確認です。PG17～19向けWindows一括版は一覧にありません。
  - **EN**: The official Windows list shows 3.13-2 for PostgreSQL 15 and 4.12-2 for PostgreSQL 16. The terms and notices for those installers remain unverified. No combined Windows package for PostgreSQL 17–19 appears on that list.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.enterprisedb.com/docs/language_pack/latest/
- **`asp_bluefin`** — ASP Bluefin / ASP Bluefin
  - **JA**: 審査した1.7.0-1同梱のEnterpriseDB Limited Use License 2.10は利用を内部の非商用評価に限り、配布を禁止します。他の版や配布形態には一般化しません。
  - **EN**: The EnterpriseDB Limited Use License 2.10 found in the evaluated 1.7.0-1 build limits use to internal evaluation for non-commercial purposes and bars distribution. This is not a conclusion about other builds.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.enterprisedb.com/docs/pg_extensions/advanced_storage_pack/
- **`timescaledb_toolkit`** — TimescaleDB Toolkit / TimescaleDB Toolkit
  - **JA**: ToolkitのTimescale Licenseは未改変の単体配布と派生物を区別します。想定する独自Windowsビルド・変更・梱包に適用できる条件は確認できていません。
  - **EN**: The Toolkit uses the Timescale License, which distinguishes unmodified standalone distribution and derivative works. The planned Windows build and packaging have not been cleared.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/timescale/timescaledb-toolkit
- **`plpgsql_sec`** — plpgsql_sec / plpgsql_sec
  - **JA**: CYBERTECのPG15–18向け公式Windows ZIPは実取得済みですが、対象バイナリの適用条件とCommunity PostgreSQL互換性を確認できていません。
  - **EN**: The four CYBERTEC Windows ZIPs for PG15–18 were retrieved. Terms covering those binaries and compatibility with Community PostgreSQL have not been established.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/
- **`citus`** — Citus（Microsoft） / Citus
  - **JA**: 分散 PostgreSQL 拡張機能ですが、最新リリース v15.0.0 は AGPL-3.0 ライセンスで提供されており、pgextwin の現在の収録方針とは異なるため、収録していません。ライセンス条件が変わるなど、方針に合うようになれば、収録をあらためて検討します。
  - **EN**: This distributed PostgreSQL extension is provided under the AGPL-3.0 license (latest release v15.0.0), which differs from pgextwin's current inclusion policy, so pgextwin does not include it. If the licensing terms change to align with the policy, pgextwin will reconsider including it.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://github.com/citusdata/citus

### A-4. 対象外 / Out of scope（9 件）
- **分類説明（JA）**: 拡張機能以外の製品、アーカイブ済みリポジトリ、Linux 専用構成など、pgextwin の Windows 拡張機能カタログの対象外としている項目です。
- **Category Description (EN)**: Items outside the scope of the pgextwin Windows extension catalog, such as non-extension products, archived repositories, or Linux-only architectures.

- **`postgresql_minor_updates`** — PostgreSQL 本体・マイナー更新用インストーラー / PostgreSQL server installers and minor updates
  - **JA**: PostgreSQLサーバー本体とその更新は拡張機能カタログの対象外です。
  - **EN**: The PostgreSQL server and its updates are outside the extension catalog's scope.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://www.postgresql.org/support/versioning/
- **`edb_commercial_tools`** — EDB 商用ツール / EDB commercial tools
  - **JA**: PEM や Migration Toolkit などは PostgreSQL の拡張機能ではなく、利用に提供元への登録やアクセス手続きなどを前提とする商用ツール群です。pgextwin では配布・収録せず、公式の製品ページやサポート窓口への案内のみを行います。
  - **EN**: EDB offerings such as PEM and Migration Toolkit are commercial tools rather than PostgreSQL extensions, and their use presupposes registration with the provider, access procedures, or similar steps. pgextwin does not distribute or include them and only directs users to the official product pages and support channels.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://www.enterprisedb.com/docs/pem/latest/
- **`periods`** — periods / periods
  - **JA**: 上流のソースタグv1.2.3にはPG18向けLinux検証の記載がありますが、Windowsでの動作とbtree_gist依存、PG19対応は未確認です。
  - **EN**: Upstream source tag v1.2.3 lists PostgreSQL 18 in its Linux test matrix. Windows compatibility, the btree_gist dependency and PostgreSQL 19 support are not yet verified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/xocolatl/periods
- **`documentdb`** — DocumentDB / DocumentDB
  - **JA**: MongoDB 互換のドキュメントデータベースですが、最新リリース v1.3-0 は pg_documentdb_core、pg_documentdb、pg_documentdb_gw（ゲートウェイ）という3つのコンポーネントで構成されており、単一の拡張機能として収録できる形ではないため、収録していません。今後、単一の拡張機能として利用できる形になれば、収録をあらためて検討します。
  - **EN**: This MongoDB-compatible document database (latest release v1.3-0) is a multi-component stack consisting of pg_documentdb_core, pg_documentdb, and pg_documentdb_gw (the gateway), rather than a single extension that can be included, so pgextwin does not include it. If it becomes available as a single extension in the future, pgextwin will reconsider including it.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://github.com/documentdb/documentdb
- **`pg_mooncake`** — pg_mooncake / pg_mooncake
  - **JA**: 公式v0.3はPG18のLinuxコンテナ経路です。Moonlink、pg_duckdbおよびDuckDB用拡張が標準Windows上で連携する原本・ABIを確認できません。
  - **EN**: The reference for v0.3 uses a Linux PG18 container. Native standard Windows binaries and ABI for Moonlink, pg_duckdb and the DuckDB-side extension are not verified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/Mooncake-Labs/pg_mooncake
- **`vectors`** — pgvecto.rs（vectors） / pgvecto.rs (vectors)
  - **JA**: 最新版の v0.4.0（2024年11月公開）は Windows にネイティブ対応していません。Linux・macOS・FreeBSD 以外の環境ではビルドを停止する仕様になっており、プロセス間通信にも Unix ドメインソケットを使用しているため、Windows 環境では利用できません。Windows 対応が進み、標準的な PostgreSQL 環境で利用できるようになった場合に、収録を再検討します。
  - **EN**: The latest release, v0.4.0 (November 2024), does not support native Windows. It is designed to block compilation on platforms other than Linux, macOS, and FreeBSD, and it uses Unix domain sockets for inter-process communication, so it cannot be used on Windows. Inclusion will be reconsidered if Windows support progresses and it becomes usable in a standard PostgreSQL environment.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://github.com/tensorchord/pgvecto.rs
- **`pg_net`** — pg_net / pg_net
  - **JA**: 非同期 HTTP/HTTPS リクエスト用の拡張機能ですが、最新リリース v0.20.5 では、イベントの待機に Linux の epoll（macOS・BSD 系では kqueue）を使用しており、ネイティブ Windows には対応していません。そのため収録していません。今後 Windows 対応が追加されれば、収録をあらためて検討します。
  - **EN**: This extension provides asynchronous HTTP/HTTPS requests, but its latest release (v0.20.5) relies on Linux epoll for event waiting (kqueue on macOS and BSD) and does not support native Windows, so pgextwin does not include it. If Windows support is added in the future, pgextwin will reconsider including it.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://github.com/supabase/pg_net
- **`zombodb`** — ZomboDB / ZomboDB
  - **JA**: 公式リポジトリはアーカイブ済み（最新リリース v3000.2.8、2025-03-01）です。上流は PostgreSQL 12〜15（PostgreSQL 15 を含む）に対応していますが、pgextwin では PostgreSQL 15 限定での収録を行っていないため、現時点では収録していません。開発の再開や PostgreSQL 16 以降への対応が加わった場合は、収録を再検討します。
  - **EN**: The official repository is archived (latest release v3000.2.8, 2025-03-01). Upstream supports PostgreSQL 12–15 (including PostgreSQL 15), but because pgextwin does not include extensions solely for PostgreSQL 15, it is not included at this time. Inclusion will be reconsidered if development resumes or support for PostgreSQL 16 and later is added.
  - **最終確認日**: `2026-12-28` / **公式リンク**: https://github.com/zombodb/zombodb
- **`pgagent`** — pgAgent / pgAgent
  - **JA**: 上流はpgAgentの廃止方針を公表しています。審査したWindowsインストーラー全体と同梱の補助EXE 3本についても、適用条件と通知を確定できていません。
  - **EN**: Upstream has announced the discontinuation of pgAgent. Terms and notices for the reviewed Windows installer and its three helper executables remain unverified.
  - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/pgadmin-org/pgagent

## Part B. 対応中一覧ページ（9 件、`pgagent` 除外確定後）Website 反映用 掲載文（EN / JA）

### B-1. ページ見出し・導入文・分類説明・注記（EN / JA）
- **EN Title**: `Extensions in Progress — pgextwin`
- **EN Heading**: `Extensions in progress`
- **EN Intro**: PostgreSQL extensions currently under active investigation or Windows packaging work, sourced from the reviewed non-included catalog records.
- **EN Category Description**: Extensions currently under active investigation, Windows build verification, or packaging work.
- **EN Disclaimer**: Listing here indicates active investigation or Windows packaging work only; it does not guarantee formal catalog inclusion or a release schedule.
- **JA タイトル**: `対応中の拡張機能一覧 — pgextwin`
- **JA 見出し**: `対応中の拡張機能`
- **JA 導入文**: 審査済みの非収録項目データをもとに、Windows 向けパッケージ化や調査を進めている拡張機能をまとめた一覧です。
- **JA 分類説明**: Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **JA 注記**: 本一覧への掲載は調査・Windows 向けパッケージ化作業中であることを示すものであり、正式収録や公開時期を保証するものではありません。

### B-2. 対応中 9 件 掲載一覧（EN / JA・`inProgressIds` 順）

1. **`pg_uuidv7`** — pg_uuidv7 / pg_uuidv7
   - **JA**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
   - **EN**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/fboulnois/pg_uuidv7
2. **`hll`** — postgresql-hll / postgresql-hll
   - **JA**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
   - **EN**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/citusdata/postgresql-hll
3. **`pg_jsonschema`** — pg_jsonschema / pg_jsonschema
   - **JA**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
   - **EN**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/supabase/pg_jsonschema
4. **`sqlite_fdw`** — sqlite_fdw / sqlite_fdw
   - **JA**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
   - **EN**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/pgspider/sqlite_fdw
5. **`icu_ext`** — icu_ext / icu_ext
   - **JA**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
   - **EN**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/dverite/icu_ext
6. **`pg_hashids`** — pg_hashids / pg_hashids
   - **JA**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
   - **EN**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/iCyberon/pg_hashids
7. **`pg_statsinfo`** — pg_statsinfo（NTT） / pg_statsinfo
   - **JA**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
   - **EN**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/ossc-db/pg_statsinfo
8. **`pg_similarity`** — pg_similarity / pg_similarity
   - **JA**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
   - **EN**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/eulerto/pg_similarity
9. **`pgsodium`** — pgsodium / pgsodium
   - **JA**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
   - **EN**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
   - **最終確認日**: `2026-12-21` / **公式リンク**: https://github.com/michelp/pgsodium

## Part C. 未検証事項一覧（推測・捏造禁止）

1. 対応中一覧ページの本番 Website 配置パスおよびナビゲーション導線（catalog PR #33 では候補出力先が docs/website/in-progress-candidate/{en,ja}/in-progress.html であり、本番配置先 site/{en,ja}/in-progress.html への昇格と相互リンク配線は未確定）
2. 正式収録一括判断の結果確定（対応中 9 件のうち正式収録確定件数 k に応じて decisionSyncMatrix の数値へ差し替えて適用する）
3. B3 pg_parquet 中央接続 Run 52419530924（#1886）の完走結果（2026-12-29 10:15 JST 時点で実行中・not-included.json 30 件外）
4. 各エントリの最終確認日（30 件中 24 件が 2026-12-21、6 件が 2026-12-28。公開直前に最新確認日へ更新するか未確定）
5. 全 30 件の公式リンク（officialUrl）に対する公開直前時点の HTTP 疎通・リダイレクト先確認（本ドラフト作成時点では未検証）
6. 公開日時および catalog PR #32 → PR #33（＋#1853 パッチ更新・#1855 適用順）の本番反映承認タイミング（オーナー承認待ち・未確定）
