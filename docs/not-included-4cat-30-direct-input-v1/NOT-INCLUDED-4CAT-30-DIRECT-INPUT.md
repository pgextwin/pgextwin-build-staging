# 非収録ページ 4 分類（30 件）公開用文面 直接入力パック（ドラフト）

- **対象**: 非収録 30 件の 4 分類公開文面（EN / JA）— 第 6 手「非収録ページ分類」直接入力
- **ステータス**: ドラフト（**未公開・未マージ・未署名・正式収録なし・上流未送信・workflow_dispatch なし**）
- **進捗管理**: ドラフト内部件数整合 `0/1 → 1/1`（親分子「非収録ページ分類 `0/1`」「対応中一覧 `0/1`」は正式収録確定後の公開適用まで不変）
- **照合元（実データ検証結果）**:
  - `pgextwin/catalog` `main` `site/data/not-included.json`: 計 30 件（カテゴリ未付与）
  - `pgextwin/catalog` ドラフト PR `#33`（`feat/in-progress-list-page-candidate-v1`, HEAD `5343284d8fe2379ce7a172a24da6fd3e92e2069f`, `site/data/not-included.json`）: 旧ベースライン `10 / 7 / 5 / 8`（計 30 件）。同 PR `site/data/in-progress-candidate.json` の `reviewNotes.pgagent` に `2026-12-29 00:11 JST` 正式収録見送り確定に伴う再確認注記あり。
  - **最新件数整合差分**: `pgagent` を `in-progress` → `out-of-scope` へ移行し、最新件数 **`9 / 7 / 5 / 9`（合計 30 件）** へ整合（`catalog#33` 現 HEAD 自体は未変更のため、公開適用時に同期反映が必要）。

## 1. ページ導入文・件数表示（EN / JA）

- **EN Title**: `Not Included Extensions`
- **EN Lead**: This page lists 30 PostgreSQL extensions and related items that are not currently included in the pgextwin Windows x64 catalog, grouped into four categories by current status and eligibility.
- **EN Count Summary**: Total: 30 items (In progress: 9 / Planned: 7 / Not eligible under current terms: 5 / Out of scope: 9).
- **JA タイトル**: `非収録の拡張機能`
- **JA リード文**: 現在 pgextwin の Windows x64 カタログに収録していない 30 件の拡張機能・関連項目について、現在の対応状況および収録可否の観点から 4 つの分類に整理して掲載しています。
- **JA 件数サマリー**: 合計 30 件（対応中 9 件／対応予定 7 件／条件により収録不可 5 件／対象外 9 件）。

## 2. 4 分類サマリー（表示順・実数固定）

| 順序 | category ID | 見出し（JA） | Heading（EN） | 件数（旧→新） | JA 件数表示 | EN Count Display |
|---:|---|---|---|---:|---|---|
| 1 | `in-progress` | 対応中 | In progress | 10 → **9** | 対応中（9件） | In progress (9) |
| 2 | `planned` | 対応予定（返事・リリース待ち） | Planned (awaiting upstream response or release) | 7 | 対応予定（返事・リリース待ち）（7件） | Planned (awaiting upstream response or release) (7) |
| 3 | `ineligible-by-terms` | 条件により収録不可 | Not eligible under current terms | 5 | 条件により収録不可（5件） | Not eligible under current terms (5) |
| 4 | `out-of-scope` | 対象外 | Out of scope | 8 → **9** | 対象外（9件） | Out of scope (9) |
| — | **合計 / Total** | **全 4 分類合計** | **All 4 categories total** | **30** | **合計 30 件** | **Total: 30** |

## 3. 分類別 公開文面一覧（EN / JA・全 30 件）

### 1. 対応中（9件） / In progress (9)

- **分類説明（JA）**: Windows 向けのビルド検証やパッケージ化、動作調査を現在進めている拡張機能です。
- **Category Description (EN)**: Extensions currently under active investigation, Windows build verification, or packaging work.

- **`pg_uuidv7`** — pg_uuidv7 / pg_uuidv7
  - **JA**: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。
  - **EN**: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension.
  - **Official URL**: https://github.com/fboulnois/pg_uuidv7 / **Last Reviewed**: `2026-12-21`
- **`hll`** — postgresql-hll / postgresql-hll
  - **JA**: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。
  - **EN**: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified.
  - **Official URL**: https://github.com/citusdata/postgresql-hll / **Last Reviewed**: `2026-12-21`
- **`pg_jsonschema`** — pg_jsonschema / pg_jsonschema
  - **JA**: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。
  - **EN**: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established.
  - **Official URL**: https://github.com/supabase/pg_jsonschema / **Last Reviewed**: `2026-12-21`
- **`sqlite_fdw`** — sqlite_fdw / sqlite_fdw
  - **JA**: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。
  - **EN**: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified.
  - **Official URL**: https://github.com/pgspider/sqlite_fdw / **Last Reviewed**: `2026-12-21`
- **`icu_ext`** — icu_ext / icu_ext
  - **JA**: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。
  - **EN**: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified.
  - **Official URL**: https://github.com/dverite/icu_ext / **Last Reviewed**: `2026-12-21`
- **`pg_hashids`** — pg_hashids / pg_hashids
  - **JA**: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。
  - **EN**: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified.
  - **Official URL**: https://github.com/iCyberon/pg_hashids / **Last Reviewed**: `2026-12-21`
- **`pg_statsinfo`** — pg_statsinfo（NTT） / pg_statsinfo
  - **JA**: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。
  - **EN**: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows.
  - **Official URL**: https://github.com/ossc-db/pg_statsinfo / **Last Reviewed**: `2026-12-21`
- **`pg_similarity`** — pg_similarity / pg_similarity
  - **JA**: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。
  - **EN**: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions.
  - **Official URL**: https://github.com/eulerto/pg_similarity / **Last Reviewed**: `2026-12-21`
- **`pgsodium`** — pgsodium / pgsodium
  - **JA**: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。
  - **EN**: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform.
  - **Official URL**: https://github.com/michelp/pgsodium / **Last Reviewed**: `2026-12-21`

### 2. 対応予定（返事・リリース待ち）（7件） / Planned (awaiting upstream response or release) (7)

- **分類説明（JA）**: ライセンス確認の回答待ちや、上流での Windows 修正・次期リリースを待ってから対応を進める予定の拡張機能です。
- **Category Description (EN)**: Extensions awaiting upstream responses on licensing, Windows fixes, or upcoming releases before packaging can proceed.

- **`pgroonga`** — PGroonga / PGroonga
  - **JA**: 対象Windows ZIPの同梱依存物について、正確なソース版とライセンス通知の結び付けを確認できていません。次のリリースでの上流対応を待っています。
  - **EN**: The exact bundled source versions and license notices for the reviewed Windows ZIPs have not been fully established. Upstream plans to address them in a future release.
  - **Official URL**: https://pgroonga.github.io/ / **Last Reviewed**: `2026-12-21`
- **`pg_lockout`** — pg_lockout / pg_lockout
  - **JA**: CYBERTECのPG17向け公式ZIPは確認済みです。対象バイナリのライセンスと通知について供給元の書面回答を待っています。
  - **EN**: CYBERTEC lists the reviewed PostgreSQL 17 Windows ZIP. Written confirmation of its binary license and notices is pending.
  - **Official URL**: https://www.cybertec-postgresql.com/ / **Last Reviewed**: `2026-12-21`
- **`pg_prohibit_commands`** — pg_prohibit_commands / pg_prohibit_commands
  - **JA**: CYBERTECのPG17向け公式ZIPは確認済みです。対象バイナリのライセンスと通知について供給元の書面回答を待っています。
  - **EN**: CYBERTEC lists the reviewed PostgreSQL 17 Windows ZIP. Written confirmation of its binary license and notices is pending.
  - **Official URL**: https://www.cybertec-postgresql.com/ / **Last Reviewed**: `2026-12-21`
- **`semver`** — semver / semver
  - **JA**: Windows/MSVCでの宣言と整数境界の上流修正待ちです。
  - **EN**: A Windows/MSVC declaration fix and integer-range handling remain unresolved upstream.
  - **Official URL**: https://github.com/theory/pg-semver / **Last Reviewed**: `2026-12-21`
- **`sslutils`** — sslutils / sslutils
  - **JA**: ルートのライセンスとCソースの表記が一致しないため、この版のWindowsバイナリは次の構成に収録しません。再配布条件は権利者に確認中です。
  - **EN**: This Windows build is not included in the next catalog while the rights holder clarifies the difference between the root license and the C source notice.
  - **Official URL**: https://github.com/EnterpriseDB/sslutils / **Last Reviewed**: `2026-12-21`
- **`file_textarray_fdw`** — file_textarray_fdw / file_textarray_fdw
  - **JA**: PG15～19向けソースのMETA.jsonにはPostgreSQL Licenseとありますが、対象版のライセンス本文が確認できず、上流の回答を待っています。Windows配布物も未検証です。
  - **EN**: The PostgreSQL 15–19 source branches declare the PostgreSQL License in META.json, but the full terms for the reviewed versions are not established. An upstream reply is pending and Windows packages remain unverified.
  - **Official URL**: https://github.com/adunstan/file_text_array_fdw / **Last Reviewed**: `2026-12-21`
- **`pldotnet`** — PL/.NET / PL/.NET
  - **JA**: 公開RCの上流配布はLinux向けで、Windowsパッケージは未提供と明記されています。
  - **EN**: The published RC documents Linux packaging and explicitly says it is not packaged for Windows.
  - **Official URL**: https://github.com/Brick-Abode/pldotnet / **Last Reviewed**: `2026-12-21`

### 3. 条件により収録不可（5件） / Not eligible under current terms (5)

- **分類説明（JA）**: 現在のライセンス条件や再配布条件のもとではカタログへ収録できない項目です。
- **Category Description (EN)**: Items that cannot be redistributed in the catalog under their current license or distribution terms.

- **`edb_language_pack`** — EDB Language Pack / EDB Language Pack
  - **JA**: Windows向けの公式一覧ではPG15は3.13-2、PG16は4.12-2です。各配布物の条件・通知は未確認です。PG17～19向けWindows一括版は一覧にありません。
  - **EN**: The official Windows list shows 3.13-2 for PostgreSQL 15 and 4.12-2 for PostgreSQL 16. The terms and notices for those installers remain unverified. No combined Windows package for PostgreSQL 17–19 appears on that list.
  - **Official URL**: https://www.enterprisedb.com/docs/language_pack/latest/ / **Last Reviewed**: `2026-12-21`
- **`asp_bluefin`** — ASP Bluefin / ASP Bluefin
  - **JA**: 審査した1.7.0-1同梱のEnterpriseDB Limited Use License 2.10は利用を内部の非商用評価に限り、配布を禁止します。他の版や配布形態には一般化しません。
  - **EN**: The EnterpriseDB Limited Use License 2.10 found in the evaluated 1.7.0-1 build limits use to internal evaluation for non-commercial purposes and bars distribution. This is not a conclusion about other builds.
  - **Official URL**: https://www.enterprisedb.com/docs/pg_extensions/advanced_storage_pack/ / **Last Reviewed**: `2026-12-21`
- **`timescaledb_toolkit`** — TimescaleDB Toolkit / TimescaleDB Toolkit
  - **JA**: ToolkitのTimescale Licenseは未改変の単体配布と派生物を区別します。想定する独自Windowsビルド・変更・梱包に適用できる条件は確認できていません。
  - **EN**: The Toolkit uses the Timescale License, which distinguishes unmodified standalone distribution and derivative works. The planned Windows build and packaging have not been cleared.
  - **Official URL**: https://github.com/timescale/timescaledb-toolkit / **Last Reviewed**: `2026-12-21`
- **`plpgsql_sec`** — plpgsql_sec / plpgsql_sec
  - **JA**: CYBERTECのPG15–18向け公式Windows ZIPは実取得済みですが、対象バイナリの適用条件とCommunity PostgreSQL互換性を確認できていません。
  - **EN**: The four CYBERTEC Windows ZIPs for PG15–18 were retrieved. Terms covering those binaries and compatibility with Community PostgreSQL have not been established.
  - **Official URL**: https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/ / **Last Reviewed**: `2026-12-21`
- **`citus`** — Citus（Microsoft） / Citus
  - **JA**: 分散 PostgreSQL 拡張機能ですが、最新リリース v15.0.0 は AGPL-3.0 ライセンスで提供されており、pgextwin の現在の収録方針とは異なるため、収録していません。ライセンス条件が変わるなど、方針に合うようになれば、収録をあらためて検討します。
  - **EN**: This distributed PostgreSQL extension is provided under the AGPL-3.0 license (latest release v15.0.0), which differs from pgextwin's current inclusion policy, so pgextwin does not include it. If the licensing terms change to align with the policy, pgextwin will reconsider including it.
  - **Official URL**: https://github.com/citusdata/citus / **Last Reviewed**: `2026-12-28`

### 4. 対象外（9件） / Out of scope (9)

- **分類説明（JA）**: 拡張機能以外の製品、アーカイブ済みリポジトリ、Linux 専用構成など、pgextwin の Windows 拡張機能カタログの対象外としている項目です。
- **Category Description (EN)**: Items outside the scope of the pgextwin Windows extension catalog, such as non-extension products, archived repositories, or Linux-only architectures.

- **`postgresql_minor_updates`** — PostgreSQL 本体・マイナー更新用インストーラー / PostgreSQL server installers and minor updates
  - **JA**: PostgreSQLサーバー本体とその更新は拡張機能カタログの対象外です。
  - **EN**: The PostgreSQL server and its updates are outside the extension catalog's scope.
  - **Official URL**: https://www.postgresql.org/support/versioning/ / **Last Reviewed**: `2026-12-21`
- **`edb_commercial_tools`** — EDB 商用ツール / EDB commercial tools
  - **JA**: PEM や Migration Toolkit などは PostgreSQL の拡張機能ではなく、利用に提供元への登録やアクセス手続きなどを前提とする商用ツール群です。pgextwin では配布・収録せず、公式の製品ページやサポート窓口への案内のみを行います。
  - **EN**: EDB offerings such as PEM and Migration Toolkit are commercial tools rather than PostgreSQL extensions, and their use presupposes registration with the provider, access procedures, or similar steps. pgextwin does not distribute or include them and only directs users to the official product pages and support channels.
  - **Official URL**: https://www.enterprisedb.com/docs/pem/latest/ / **Last Reviewed**: `2026-12-28`
- **`periods`** — periods / periods
  - **JA**: 上流のソースタグv1.2.3にはPG18向けLinux検証の記載がありますが、Windowsでの動作とbtree_gist依存、PG19対応は未確認です。
  - **EN**: Upstream source tag v1.2.3 lists PostgreSQL 18 in its Linux test matrix. Windows compatibility, the btree_gist dependency and PostgreSQL 19 support are not yet verified.
  - **Official URL**: https://github.com/xocolatl/periods / **Last Reviewed**: `2026-12-21`
- **`documentdb`** — DocumentDB / DocumentDB
  - **JA**: MongoDB 互換のドキュメントデータベースですが、最新リリース v1.3-0 は pg_documentdb_core、pg_documentdb、pg_documentdb_gw（ゲートウェイ）という3つのコンポーネントで構成されており、単一の拡張機能として収録できる形ではないため、収録していません。今後、単一の拡張機能として利用できる形になれば、収録をあらためて検討します。
  - **EN**: This MongoDB-compatible document database (latest release v1.3-0) is a multi-component stack consisting of pg_documentdb_core, pg_documentdb, and pg_documentdb_gw (the gateway), rather than a single extension that can be included, so pgextwin does not include it. If it becomes available as a single extension in the future, pgextwin will reconsider including it.
  - **Official URL**: https://github.com/documentdb/documentdb / **Last Reviewed**: `2026-12-28`
- **`pg_mooncake`** — pg_mooncake / pg_mooncake
  - **JA**: 公式v0.3はPG18のLinuxコンテナ経路です。Moonlink、pg_duckdbおよびDuckDB用拡張が標準Windows上で連携する原本・ABIを確認できません。
  - **EN**: The reference for v0.3 uses a Linux PG18 container. Native standard Windows binaries and ABI for Moonlink, pg_duckdb and the DuckDB-side extension are not verified.
  - **Official URL**: https://github.com/Mooncake-Labs/pg_mooncake / **Last Reviewed**: `2026-12-21`
- **`vectors`** — pgvecto.rs（vectors） / pgvecto.rs (vectors)
  - **JA**: 最新版の v0.4.0（2024年11月公開）は Windows にネイティブ対応していません。Linux・macOS・FreeBSD 以外の環境ではビルドを停止する仕様になっており、プロセス間通信にも Unix ドメインソケットを使用しているため、Windows 環境では利用できません。Windows 対応が進み、標準的な PostgreSQL 環境で利用できるようになった場合に、収録を再検討します。
  - **EN**: The latest release, v0.4.0 (November 2024), does not support native Windows. It is designed to block compilation on platforms other than Linux, macOS, and FreeBSD, and it uses Unix domain sockets for inter-process communication, so it cannot be used on Windows. Inclusion will be reconsidered if Windows support progresses and it becomes usable in a standard PostgreSQL environment.
  - **Official URL**: https://github.com/tensorchord/pgvecto.rs / **Last Reviewed**: `2026-12-28`
- **`pg_net`** — pg_net / pg_net
  - **JA**: 非同期 HTTP/HTTPS リクエスト用の拡張機能ですが、最新リリース v0.20.5 では、イベントの待機に Linux の epoll（macOS・BSD 系では kqueue）を使用しており、ネイティブ Windows には対応していません。そのため収録していません。今後 Windows 対応が追加されれば、収録をあらためて検討します。
  - **EN**: This extension provides asynchronous HTTP/HTTPS requests, but its latest release (v0.20.5) relies on Linux epoll for event waiting (kqueue on macOS and BSD) and does not support native Windows, so pgextwin does not include it. If Windows support is added in the future, pgextwin will reconsider including it.
  - **Official URL**: https://github.com/supabase/pg_net / **Last Reviewed**: `2026-12-28`
- **`zombodb`** — ZomboDB / ZomboDB
  - **JA**: 公式リポジトリはアーカイブ済み（最新リリース v3000.2.8、2025-03-01）です。上流は PostgreSQL 12〜15（PostgreSQL 15 を含む）に対応していますが、pgextwin では PostgreSQL 15 限定での収録を行っていないため、現時点では収録していません。開発の再開や PostgreSQL 16 以降への対応が加わった場合は、収録を再検討します。
  - **EN**: The official repository is archived (latest release v3000.2.8, 2025-03-01). Upstream supports PostgreSQL 12–15 (including PostgreSQL 15), but because pgextwin does not include extensions solely for PostgreSQL 15, it is not included at this time. Inclusion will be reconsidered if development resumes or support for PostgreSQL 16 and later is added.
  - **Official URL**: https://github.com/zombodb/zombodb / **Last Reviewed**: `2026-12-28`
- **`pgagent`** — pgAgent / pgAgent
  - **JA**: 上流はpgAgentの廃止方針を公表しています。審査したWindowsインストーラー全体と同梱の補助EXE 3本についても、適用条件と通知を確定できていません。
  - **EN**: Upstream has announced the discontinuation of pgAgent. Terms and notices for the reviewed Windows installer and its three helper executables remain unverified.
  - **Official URL**: https://github.com/pgadmin-org/pgagent / **Last Reviewed**: `2026-12-21`

## 4. 未確認項目（推測禁止・公開前要確認）

1. 未確認: pgextwin/catalog PR #33（HEAD 5343284d8fe2379ce7a172a24da6fd3e92e2069f）実ファイルへの 9/7/5/9 同期反映（現 HEAD の site/data/not-included.json は 10/7/5/8 のまま。正式公開適用時に pgagent の category を out-of-scope へ更新し、in-progress-candidate.json を 9 件へ同期する必要あり）
2. 未確認: pgagent の最終分類に関するオーナー最終承認（2026-12-29 00:11 JST 正式収録見送り確定および上流廃止方針に基づき out-of-scope へ整合済みだが、補助 EXE 3 本の条件未確定を理由に ineligible-by-terms とするか out-of-scope を維持するかの最終確認が必要。公開ページ本文には内部注記を出力しない）
3. 未確認: pg_lockout および pg_prohibit_commands の上流書面回答結果（現時点は planned だが、回答内容により ineligible-by-terms へ移行する可能性あり）
4. 未確認: periods の Windows 動作・btree_gist 依存・PostgreSQL 19 対応実測（未確認のため out-of-scope を維持）
5. 未確認: 各エントリの lastReviewedOn 日付（30 件中 24 件が 2026-12-21、6 件が 2026-12-28。正式公開直前に上流状況と確認日を最新化するか要確認）
6. 未確認: 正式収録移行に伴う除外件数と公開タイミング（in-progress 9 件のうち正式収録確定分を非収録ページから除外する最終件数、および catalog PR #32 → PR #33 の本番反映日時はオーナー承認待ち）
7. 未確認: 全 30 件の officialUrl に対する公開直前時点の HTTP 疎通・リダイレクト先確認（本ドラフト更新時点では未検証）

## 5. 公開直前チェックリスト

- [ ] 4 分類の順序（in-progress → planned → ineligible-by-terms → out-of-scope）および最新件数（9 / 7 / 5 / 9、計 30 件）が site/data/not-included.json と完全一致していることを確認する（catalog PR #33 の旧 10 / 7 / 5 / 8 から pgagent を out-of-scope へ同期反映済みであること）
- [ ] pgagent の out-of-scope 分類についてオーナー最終確認を完了する（公開本文へ内部注記を出さない）
- [ ] 公開時点で正式収録へ移行済みの拡張がある場合は site/data/not-included.json から除外し、分類件数と対応中一覧ページ（in-progress-candidate.json）を再生成・整合確認する
- [ ] 全 30 件の officialUrl について公開直前のリンク疎通・リダイレクト先を確認する
- [ ] catalog PR #32（カタログ紹介文 119 件）→ PR #33（非収録 4 分類 9/7/5/9＋対応中 9 件）の推奨順序で反映し、tools/site/build_site.py --check および既存テストの全件 PASS を確認する
- [ ] オーナーの最終承認を得てから公開・マージを行う
