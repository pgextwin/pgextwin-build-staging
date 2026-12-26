# 非収録実表示 公開可能切り出し補完 18/29 → 29/29（+11件: 残11件全件補完）

- **進捗増分**: **非収録実表示 `18/29 → 29/29`（`+11件`、残 `0/29`）**
- **公開可能フィールドのみ切り出し**: `id`, `displayName`（en/ja）, `reason`（en/ja）, `lastReviewed`（`2026-12-27`）, `officialUrl`, `officialLabel`（en/ja）のみを公開一次資料から作成。私的マスタの転記・捏造・個人メールアドレスの混入はなし。
- **重複確認**:
  - 現行 `pgextwin/catalog` `site/data/not-included.json`（`cli-unsupported` 8件）: 重複 0 件
  - 既存 open PR `#1016`（`8/29 → 12/29`: `pg_jsonschema`, `sqlite_fdw`, `icu_ext`, `pg_hashids`）: 重複 0 件
  - 既存 open PR `#1065`（`12/29 → 18/29`: `pldotnet`, `timescaledb_toolkit`, `pg_statsinfo`, `citus`, `pg_mooncake`, `pg_net`）: 重複 0 件
  - 正本 29 件プロジェクション `#907` と照合し、残余 11 件すべて（新規未着手 6 件: `sslutils`, `file_textarray_fdw`, `plpgsql_sec`, `pg_similarity`, `pgsodium`, `vectors` ＋ 旧 `#907` 以前フォーマット `#681`/`#813` 記載の 5 件: `semver`, `pg_uuidv7`, `hll`, `periods`, `documentdb` を `2026-12-27` 公開一次資料で統一再検証）を補完。
- **非実施事項**: 正式収録・公開・署名・マージ・dispatch・上流への実送信・NOTICE束縛readyバッチ再開・bridge統合接触はいずれも行わない。

## 1. 追加11件の公開表示サマリー（公開一次資料ベース）

| id | 表示名 | 宣言ライセンス | 最新公開タグ / リリース | 最終確認日 | 公式リンク | 非収録理由（要約） |
| --- | --- | --- | --- | --- | --- | --- |
| `semver` | semver | `NOASSERTION (LICENSE included)` | v0.43.0（`2026-11-09`） | `2026-12-27` | `https://github.com/theory/pg-semver/releases/tag/v0.43.0` | 公開リリース v0.43.0（2026-11-09）はソースアーカイブ（semver-0.43.0.zip）と Makefile ベースの PGXS 構成のみで公式 Windows バイナリ資産がなく、Windows x64 MSVC ビルドおよび PG15–19 回帰マトリクスは未確立です。 |
| `pg_uuidv7` | pg_uuidv7 | `MPL-2.0` | v1.8.0（`2026-11-24`） | `2026-12-27` | `https://github.com/fboulnois/pg_uuidv7/releases/tag/v1.8.0` | 公開リリース v1.8.0（2026-11-24・MPL-2.0）はソースアーカイブ pg_uuidv7.tar.gz と SHA256SUMS のみで公式 Windows バイナリ資産がなく、Windows x64 MSVC ビルドおよび PG15–19 検証は未確立です。 |
| `hll` | postgresql-hll | `Apache-2.0` | v2.21（`2026-08-03`） | `2026-12-27` | `https://github.com/citusdata/postgresql-hll/releases/tag/v2.21` | 公開リリース v2.21（2026-08-03・Apache-2.0）は公式 Windows バイナリ資産がなく Makefile ベースのソース構成のみで、Windows x64 MSVC ビルド・集計動作検証および同梱サードパーティ通知確認が未完了です。 |
| `periods` | periods | `PostgreSQL` | v1.2.3 (latest release v1.2.2)（`2022-10-24`） | `2026-12-27` | `https://github.com/xocolatl/periods/releases/tag/v1.2.2` | 上流最新タグ v1.2.3（最新 GitHub リリース v1.2.2・2022-10-24・PostgreSQL License）はソース配布のみで公式 Windows バイナリ資産がなく、PG15–19 を含む Windows x64 MSVC 互換性は未検証です。 |
| `sslutils` | sslutils | `PostgreSQL (root LICENSE) vs EnterpriseDB Limited Use License (sslutils.c)` | v1.4.2 (latest release v1.4)（`2024-08-12`） | `2026-12-27` | `https://github.com/EnterpriseDB/sslutils/releases/tag/v1.4` | リポジトリ直下の LICENSE は PostgreSQL License を記載する一方、sslutils.c 冒頭には EnterpriseDB Limited Use License かつ再配布厳禁（Redistribution is strictly prohibited）と記載されており、権利者の明確化が確認できるまで非収録です。 |
| `file_textarray_fdw` | file_textarray_fdw | `None (META.json declares postgresql; no LICENSE file)` | None (branches REL15_STABLE..REL19_STABLE) | `2026-12-27` | `https://github.com/adunstan/file_text_array_fdw` | META.json に PostgreSQL ライセンス表記があり REL15_STABLE〜REL19_STABLE ブランチが存在するものの、リポジトリに LICENSE 本文ファイル・GitHub リリース・Windows バイナリ資産がなく、ライセンス本文確認と Windows ビルド検証が未完了です。 |
| `plpgsql_sec` | plpgsql_sec | `Unpublished / vendor commercial product` | vendor product page | `2026-12-27` | `https://www.cybertec-postgresql.com/en/products/plpgsql_sec-encrypt-source-code/` | CYBERTEC 公式製品ページではソースコード暗号化向けベンダー製品として案内されており、オープンソース再配布ライセンスや Community PostgreSQL 向け Windows 再配布条件が公開されていないため非収録です。 |
| `documentdb` | DocumentDB | `MIT` | v1.3-0（`2026-12-21`） | `2026-12-27` | `https://github.com/documentdb/documentdb/releases/tag/v1.3-0` | 公開リリース v1.3-0（2026-12-21・MIT）の配布資産 25 件はいずれも Linux RPM（EL9 / PG17–18）のみで Windows バイナリ資産はなく、ネイティブ Windows x64 DLL ビルドおよび Community PostgreSQL 依存閉包は未確立です。 |
| `pg_similarity` | pg_similarity | `BSD-3-Clause` | pg_similarity_1_0（`2018-03-27`） | `2026-12-27` | `https://github.com/eulerto/pg_similarity/releases/tag/pg_similarity_1_0` | 最新タグリリース pg_similarity_1_0（2018-03-27・BSD-3-Clause）は Makefile ベースのソース配布のみで公式 Windows バイナリ資産がなく、現行 PostgreSQL 15–19 ヘッダーおよび Windows MSVC ビルド互換性は未確立です。 |
| `pgsodium` | pgsodium | `NOASSERTION (LICENSE included)` | v3.1.11（`2026-06-10`） | `2026-12-27` | `https://github.com/michelp/pgsodium/releases/tag/v3.1.11` | 公開リリース v3.1.11（2026-06-10）はソースアーカイブ pgsodium-3.1.11.zip のみで公式 Windows バイナリ資産がなく、Community PostgreSQL 15–19 向け Windows x64 ビルドおよび libsodium 依存パッケージングは未検証です。 |
| `vectors` | pgvecto.rs（vectors） | `Apache-2.0` | v0.4.0（`2024-11-21`） | `2026-12-27` | `https://github.com/tensorchord/pgvecto.rs/releases/tag/v0.4.0` | 公開リリース v0.4.0（2024-11-21・Apache-2.0）の配布資産 25 件は Linux 向け（.deb / unknown-linux-gnu）のみで Windows バイナリ資産はなく、上流 README でも後継の VectorChord への移行が案内されています。 |

## 2. オフライン検証テスト

```bash
PYTHONDONTWRITEBYTECODE=1 python3 docs/not-included-18-to-29-public-safe-batch-v1/test_not_included_18_to_29.py
```
