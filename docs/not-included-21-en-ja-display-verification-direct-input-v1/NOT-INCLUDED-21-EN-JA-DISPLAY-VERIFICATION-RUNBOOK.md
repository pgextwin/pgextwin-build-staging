# 非収録未表示21件 EN・JA表示確認 直接入力束 Runbook

- **基準PR**: `#1468`（非収録21件 候補サイト反映直接入力、`dc965eb2a7bc`）、`#1466`（公開ドキュメント68文書 EN・JAリンク／表示確認直接入力、`ad0d6966cb4d`）、`#1433`（切替適用ドラフト、`9e062c8a686b`）、`#1412`（EN/JA正本フラグメント、`62e276921e96`）
- **進捗分子**:
  - 非収録 EN・JA表示確認 直接入力: **`0/1 → 1/1`件 ready**
  - 非収録候補反映 直接入力: **`21/21`件維持**（`#1468`）
  - 非収録 実表示: **`8/29`件維持** ／ 実ページ切替: **`0/21`件維持**（Phase B切替後目標 `29/29`件）
- **公開項目限定ポリシー**: `site/data/not-included.json`・`#1412`・`#1468` にある公開可能5項目（`id`, `displayName.{en,ja}`, `reason.{en,ja}`, `lastReviewedOn`, `officialUrl`）のみを対象とし、私的マスタの転記・捏造は一切禁止。

## 1. 21件 × EN/JA 公開表示確認項目一覧（42項目×言語・84項目×サーフェス）

| # | ID | 表示名 (EN / JA) | 最終確認日 | 公式リンク | EN/JA理由対訳 |
| ---: | --- | --- | --- | --- | --- |
| 1 | `semver` | semver | `2026-12-21` | https://github.com/theory/pg-semver | EN: A Windows/MSVC declaration fix and integer-range handling remain unresolved upstream. / JA: Windows/MSVCでの宣言と整数境界の上流修正待ちです。 |
| 2 | `pg_uuidv7` | pg_uuidv7 | `2026-12-21` | https://github.com/fboulnois/pg_uuidv7 | EN: The reviewed release provides source distributions. Windows deliverables for the target majors have not been verified. PostgreSQL's built-in UUIDv7 function does not necessarily replace the whole extension. / JA: 審査したリリースにはソース配布がありますが、対象PGメジャーのWindows配布物は検証できていません。PG18以降の組み込み関数は拡張機能全体の代替とは限りません。 |
| 3 | `hll` | postgresql-hll | `2026-12-21` | https://github.com/citusdata/postgresql-hll | EN: A source release is available, but Windows builds, aggregation behavior and bundled notices such as MurmurHash have not been verified. / JA: 審査したソース版は対象にできますが、Windowsでのビルド・集計動作とMurmurHash等の同梱通知を照合していません。 |
| 4 | `pg_jsonschema` | pg_jsonschema | `2026-12-21` | https://github.com/supabase/pg_jsonschema | EN: The reviewed pgrx configuration has no PostgreSQL 19 feature, and official Windows coverage has not been established. / JA: 審査した版のpgrx構成にPG19機能がなく、公式成果物のWindows対象範囲も確認できません。 |
| 5 | `periods` | periods | `2026-12-21` | https://github.com/xocolatl/periods | EN: Upstream source tag v1.2.3 lists PostgreSQL 18 in its Linux test matrix. Windows compatibility, the btree_gist dependency and PostgreSQL 19 support are not yet verified. / JA: 上流のソースタグv1.2.3にはPG18向けLinux検証の記載がありますが、Windowsでの動作とbtree_gist依存、PG19対応は未確認です。 |
| 6 | `sqlite_fdw` | sqlite_fdw | `2026-12-21` | https://github.com/pgspider/sqlite_fdw | EN: Upstream PostgreSQL 18/19 support is not established for the reviewed version; Windows builds and SQLite provenance are also unverified. / JA: 審査版でPG18/19の上流対応が確定せず、WindowsビルドとSQLite依存の来歴も未検証です。 |
| 7 | `icu_ext` | icu_ext | `2026-12-21` | https://github.com/dverite/icu_ext | EN: Upstream v1.11.0 documents PostgreSQL 19 compatibility. The Windows ICU library, data, notices and ABI remain unverified. / JA: 上流v1.11.0にはPG19対応が明記されています。Windowsで使用するICUのライブラリ・データ・通知と互換性は未確認です。 |
| 8 | `pg_hashids` | pg_hashids | `2026-12-21` | https://github.com/iCyberon/pg_hashids | EN: The reviewed untagged 1.3 source is distinct from the upstream v1.2.1 tag. Bundled Hashids C carries a separate MIT notice, and Windows builds for the target PostgreSQL majors remain unverified. / JA: 審査した未タグの1.3ソースと上流タグv1.2.1は区別しています。組み込みHashids Cには別のMIT通知があり、対象PGメジャーのWindowsビルドは未確認です。 |
| 9 | `sslutils` | sslutils | `2026-12-21` | https://github.com/EnterpriseDB/sslutils | EN: This Windows build is not included in the next catalog while the rights holder clarifies the difference between the root license and the C source notice. / JA: ルートのライセンスとCソースの表記が一致しないため、この版のWindowsバイナリは次の構成に収録しません。再配布条件は権利者に確認中です。 |
| 10 | `file_textarray_fdw` | file_textarray_fdw | `2026-12-21` | https://github.com/adunstan/file_text_array_fdw | EN: The PostgreSQL 15–19 source branches declare the PostgreSQL License in META.json, but the full terms for the reviewed versions are not established. An upstream reply is pending and Windows packages remain unverified. / JA: PG15～19向けソースのMETA.jsonにはPostgreSQL Licenseとありますが、対象版のライセンス本文が確認できず、上流の回答を待っています。Windows配布物も未検証です。 |
| 11 | `pldotnet` | PL/.NET | `2026-12-21` | https://github.com/Brick-Abode/pldotnet | EN: The published RC documents Linux packaging and explicitly says it is not packaged for Windows. / JA: 公開RCの上流配布はLinux向けで、Windowsパッケージは未提供と明記されています。 |
| 12 | `timescaledb_toolkit` | TimescaleDB Toolkit | `2026-12-21` | https://github.com/timescale/timescaledb-toolkit | EN: The Toolkit uses the Timescale License, which distinguishes unmodified standalone distribution and derivative works. The planned Windows build and packaging have not been cleared. / JA: ToolkitのTimescale Licenseは未改変の単体配布と派生物を区別します。想定する独自Windowsビルド・変更・梱包に適用できる条件は確認できていません。 |
| 13 | `plpgsql_sec` | plpgsql_sec | `2026-12-21` | https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/ | EN: The four CYBERTEC Windows ZIPs for PG15–18 were retrieved. Terms covering those binaries and compatibility with Community PostgreSQL have not been established. / JA: CYBERTECのPG15–18向け公式Windows ZIPは実取得済みですが、対象バイトの適用条件とCommunity PostgreSQL互換性を確認できていません。 |
| 14 | `pg_statsinfo` | pg_statsinfo / pg_statsinfo（NTT） | `2026-12-21` | https://github.com/ossc-db/pg_statsinfo | EN: Upstream 18.0 lists PG18 and RHEL/Rocky Linux. Its agent and OS measurements are unverified on native Windows. / JA: 上流18.0の要件はPG18とRHEL/Rocky Linuxです。Windows向け常駐プロセスとOS統計取得は未検証です。 |
| 15 | `documentdb` | DocumentDB | `2026-12-21` | https://github.com/documentdb/documentdb | EN: Vendor packages target Linux PG17/18; Docker is the Windows evaluation route. A native Community PostgreSQL ABI and dependency set have not been demonstrated. / JA: ベンダー現行パッケージはLinux PG17/18向けで、Windowsでの評価手段はDockerです。標準Windows PostgreSQLに追加する独立DLLの依存とABIは未実証です。 |
| 16 | `citus` | Citus / Citus（Microsoft） | `2026-12-21` | https://github.com/citusdata/citus | EN: The current Citus distribution instructions use PG19 Linux packages or Docker. Native Windows coordinator/worker support has not been demonstrated. / JA: 公式のCitus 15配布手順はPG19のLinuxパッケージまたはDockerであり、標準Windowsの分散構成は実証できていません。 |
| 17 | `pg_similarity` | pg_similarity | `2026-12-21` | https://github.com/eulerto/pg_similarity | EN: Release 1.0 does not compile with PG19 headers. An untagged upstream revision builds but fails one of the five upstream regressions. / JA: 公開タグ1.0はPG19ヘッダーでコンパイルできず、未タグの上流HEADでも公式回帰5件中1件が失敗しました。 |
| 18 | `pg_mooncake` | pg_mooncake | `2026-12-21` | https://github.com/Mooncake-Labs/pg_mooncake | EN: The reference for v0.3 uses a Linux PG18 container. Native standard Windows binaries and ABI for Moonlink, pg_duckdb and the DuckDB-side extension are not verified. / JA: 公式v0.3はPG18のLinuxコンテナ経路です。Moonlink、pg_duckdbおよびDuckDB用拡張が標準Windows上で連携する原本・ABIを確認できません。 |
| 19 | `pgsodium` | pgsodium | `2026-12-21` | https://github.com/michelp/pgsodium/blob/v3.1.11/LICENSE | EN: The v3.1.11 ZIP contains source. A standard Windows module and libsodium ABI are not verified. Supabase flags it for deprecation on its platform. / JA: v3.1.11のZIPはソースで、標準Windows上のlibsodiumとの動作経路は未確認です。Supabaseは同社環境で非推奨化予定と案内しています。 |
| 20 | `vectors` | pgvecto.rs (vectors) / pgvecto.rs（vectors） | `2026-12-21` | https://github.com/tensorchord/pgvecto.rs | EN: Version 0.4.0 explicitly rejects compilation outside Linux, macOS, and FreeBSD and uses Unix sockets for process communication. It does not support native Windows. Upstream points to VectorChord as its successor. / JA: v0.4.0はLinux・macOS・FreeBSD以外でコンパイルを明示的に拒否し、プロセス間通信もUnixソケットに依存するため、ネイティブWindows非対応です。上流は後継のVectorChordを案内しています。 |
| 21 | `pg_net` | pg_net | `2026-12-21` | https://github.com/supabase/pg_net | EN: Version 0.20.5 implements event loops for Linux, macOS, and some BSD systems only. Native Windows compilation stops. / JA: v0.20.5はLinux、macOS、一部BSD向けのイベント処理のみを実装し、ネイティブWindowsではコンパイルが停止します。 |

## 2. 対象5ファイル Preimage照合表（`pgextwin/catalog-clean-candidate` `main` HEAD `b78fbc6174011f611ddfffd77baa3bff1e709b8a`）

| パス | 役割 | bytes | lines | git blob | SHA-256 | 切り戻しコマンド |
| --- | --- | ---: | ---: | --- | --- | --- |
| `site/data/not-included.json` | `canonical_data_seed` | 17,801 | 381 | `a4d0cb83b164` | `9e39d0033bba85bccb5da6ac75f4a769be854312259c1e0b03474a6da5cc0f8c` | `git checkout -- site/data/not-included.json` |
| `site/en/index.html` | `en_public_page_target` | 10,881 | 108 | `0c74bbb33480` | `1b1f03e393563a0519a2dbcd36bb335199bcb4928d294526e28d46c7fb13f038` | `git checkout -- site/en/index.html` |
| `site/ja/index.html` | `ja_public_page_target` | 11,439 | 108 | `f0cd3e6f4999` | `6a15ffa1a1607a3152c90bc7facddd97ac3de87577545d9fa6080c7c8d1607f2` | `git checkout -- site/ja/index.html` |
| `README.md` | `en_repo_readme_target` | 11,644 | 121 | `e27f05c2cefb` | `e3eaa8d8c340de0ffd5a637cc05600f2ea832929c1a977bf46a2b5f6a0634998` | `git checkout -- README.md` |
| `README_ja.md` | `ja_repo_readme_target` | 11,095 | 109 | `c7254db50bec` | `0b8907feb76151db731cc7fa5d6f6bb910868ca775728a6bb96ad7c09f1b386b` | `git checkout -- README_ja.md` |

## 3. EN・JA表示合格基準（4サーフェス共通）
1. **重複0・欠落0**: `site/data/not-included.json` に既存表示8件＋新規21件＝**厳密に29件**が存在し、重複ID 0件・欠落ID 0件であること。
2. **公開可能項目のみ**: 各エントリのキー集合が `{id, displayName, reason, lastReviewedOn, officialUrl}` と完全一致し、私的マスタ由来の内部フィールドやメモが混入していないこと。
3. **4サーフェス EN/JA 整合（84項目×サーフェス）**:
   - EN 2面（`site/en/index.html`, `README.md`）に全21件の `displayName.en`, `reason.en`, `lastReviewedOn`, `officialUrl` が欠落なく表示されること。
   - JA 2面（`site/ja/index.html`, `README_ja.md`）に全21件の `displayName.ja`, `reason.ja`, `lastReviewedOn`, `officialUrl` が欠落なく表示されること。
4. **禁止混入0件**: `pg_stat_kcache`、別枠の公式ウォッチ5件（`timescaledb`, `hypopg`, `pg_qualstats`, `pg_permissions`, `pg_squeeze`）、未解決 `{{...}}` トークン、`mailto:` の混入が0件であること。

## 4. 実行手順（切替前Preimage照合 → 切替後表示確認）

```bash
# 1. 切替前: 5ファイルのPreimage照合（読み取り専用）
python3 verify_not_included_21_en_ja_display.py --catalog-repo "$CATALOG_REPO"

# 2. 切替後: 29件正本JSON + EN/JA 4サーフェス表示確認（21件×EN/JA全件機械検査）
python3 verify_not_included_21_en_ja_display.py --catalog-repo "$CATALOG_REPO" --verify-post-cutover
```

## 5. 切り戻し手順
以下のいずれか（Preimage不一致・重複/欠落・EN/JA不整合・禁止ID/トークン/mailto混入）が1件でも検出された場合は即中止し、以下で5ファイルを一括復元する。

```bash
git -C "$CATALOG_REPO" checkout -- site/data/not-included.json site/en/index.html site/ja/index.html README.md README_ja.md
```

## 6. 非重複・禁止事項
- 本束は Muse 担当の非収録21件 EN・JA表示確認直接入力（`0/1 → 1/1`）に限定し、dot担当の CLI 1.0統合・Windows fixture・切替前点検・非公開プレビュー接続（`#1458`/`#1459`/`#1461`/`#1463`/`#1464`/`#1465`/`#1467` 等）と重複しません。
- 実ページ切替・実適用・マージ・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化・SEO/告知の前倒しは一切実施していません。
