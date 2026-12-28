# pgextwin 上流連絡 79件 オーナー承認用サマリー（日本語・平易版）

> **位置付け**: オーナーが 79 件の送信可否を判断するための日本語一覧サマリーです（承認提示サマリー `0/1 → 1/1`）。現時点で **上流承認 `0/79件`・実送信 `0/79件`** を維持しており、英文本文の再清書・実送信は行っていません。

## 1. 承認判断の前に確認する注意点（必読）

1. **既投稿・返信監視中（`watch` 6件）と重複投稿しない**: すでにスレッドが存在するため、新規 Issue / Discussion は一切立てません。必要時のみ既存スレッド内で確認します。
2. **許可取得型 `hold` 48件は公開側に出さず、許可取得まで送らない**: `hold` 48件の宛先詳細・英文本文は非公開リポジトリ（`pgextwin/private-prep` ドラフト PR `#1`）のみで管理します。オーナーが私的マスタと 1 件ずつ照合し、個別承認・許可取得条件を確認するまで送信しません。
3. **`defer` 1件（`CartoDB/odbc_fdw`）は送信不可**: リポジトリがアーカイブ済み（読み取り専用）のため送りません。アーカイブ解除または公式後継リポジトリが示された場合のみ再検討します。
4. **送信前の全体前提とペース上限**: 正式カタログ公開・外部検証・SEO 6/6 完了後、個別承認済みの案件のみ送信します。全チャネル合算で **24 時間あたり最大 3 件・送信間隔 60 分以上・バッチ間隔 24 時間以上** を守り、拒否・エラー・重複の疑いが出た時点で即停止します。
5. **英文本文の参照先（再清書なし）**: `ready` 24件は PR `#1666`、`defer` 1件＋`watch` 6件は PR `#1667`、`hold` 48件は `pgextwin/private-prep` PR `#1` に最終清書済み（計 79/79 件）です。技術的照合台帳は PR `#1418`（および `#1643`）を参照してください。

## 2. 区分別サマリー（合計 79 件）

| 区分 | 件数 | 現時点の扱い | 清書済み英文の参照先 |
| --- | ---: | --- | --- |
| 貢献・報告型 `ready` | 24件 | 公開・SEO 完了後、個別承認で送信候補 | 公開側ドラフト PR `#1666` |
| 貢献・報告型 `defer` | 1件 | **送信停止**（アーカイブ読み取り専用） | 公開側ドラフト PR `#1667` |
| 許可取得型 `watch` | 6件 | **監視専用・新規投稿禁止**（公開 4件＋非公開 2件） | 公開側ドラフト PR `#1667` |
| 許可取得型 `hold` | 48件 | **保留・非公開厳守**（私的マスタ照合・許可取得待ち） | 非公開 `pgextwin/private-prep` PR `#1` |
| **合計** | **79件** | **承認 `0/79件` / 実送信 `0/79件`** | **英文清書済み `79/79件`** |

## 3. 貢献・報告型 `ready` 24件（PR `#1666`）

| # | ID | 宛先 | 件名（清書済み EN） | 要旨（1行） | 送信方法 | 停止条件 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `CONTRIBUTION-01` | `2ndQuadrant/pglogical` (https://github.com/2ndQuadrant/pglogical/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pglogical (PostgreSQL 15-19)` | 2ndQuadrant/pglogical（SQL拡張 `pglogical`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 2 | `CONTRIBUTION-02` | `alitrack/duckdb_fdw` (https://github.com/alitrack/duckdb_fdw/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for duckdb_fdw (PostgreSQL 15-19)` | alitrack/duckdb_fdw（SQL拡張 `duckdb_fdw`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 3 | `CONTRIBUTION-03` | `aws/pg_tle` (https://github.com/aws/pg_tle/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_tle (PostgreSQL 15-19)` | aws/pg_tle（SQL拡張 `pg_tle`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 4 | `CONTRIBUTION-05` | `ChenHuajun/pg_roaringbitmap` (https://github.com/ChenHuajun/pg_roaringbitmap/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_roaringbitmap (roaringbitmap) (PostgreSQL 15-19)` | ChenHuajun/pg_roaringbitmap（SQL拡張 `roaringbitmap`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 5 | `CONTRIBUTION-06` | `CrunchyData/pg_incremental` (https://github.com/CrunchyData/pg_incremental/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_incremental (PostgreSQL 15-19)` | CrunchyData/pg_incremental（SQL拡張 `pg_incremental`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 6 | `CONTRIBUTION-07` | `cybertec-postgresql/pg_show_plans` (https://github.com/cybertec-postgresql/pg_show_plans/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_show_plans (PostgreSQL 15-19)` | cybertec-postgresql/pg_show_plans（SQL拡張 `pg_show_plans`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 7 | `CONTRIBUTION-08` | `cybertec-postgresql/pg_squeeze` (https://github.com/cybertec-postgresql/pg_squeeze/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_squeeze (PostgreSQL 15-19)` | cybertec-postgresql/pg_squeeze（SQL拡張 `pg_squeeze`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 8 | `CONTRIBUTION-09` | `EnterpriseDB/pg_failover_slots` (https://github.com/EnterpriseDB/pg_failover_slots/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_failover_slots (PostgreSQL 15-18)` | EnterpriseDB/pg_failover_slots（SQL拡張 `pg_failover_slots`）の Windows x64 非公式ビルド（PostgreSQL 15-18）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 9 | `CONTRIBUTION-10` | `EnterpriseDB/system_stats` (https://github.com/EnterpriseDB/system_stats/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for system_stats (PostgreSQL 15-19)` | EnterpriseDB/system_stats（SQL拡張 `system_stats`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 10 | `CONTRIBUTION-11` | `HexaCluster/credcheck` (https://github.com/HexaCluster/credcheck/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for credcheck (PostgreSQL 15-19)` | HexaCluster/credcheck（SQL拡張 `credcheck`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 11 | `CONTRIBUTION-12` | `okbob/plpgsql_check` (https://github.com/okbob/plpgsql_check/discussions) | `Unofficial Windows x64 builds & compatibility notes for plpgsql_check (PostgreSQL 15-19)` | okbob/plpgsql_check（SQL拡張 `plpgsql_check`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Discussions（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 12 | `CONTRIBUTION-13` | `ossc-db/pg_store_plans` (https://github.com/ossc-db/pg_store_plans/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_store_plans (PostgreSQL 15-18)` | ossc-db/pg_store_plans（SQL拡張 `pg_store_plans`）の Windows x64 非公式ビルド（PostgreSQL 15-18）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 13 | `CONTRIBUTION-14` | `percona/pg_stat_monitor` (https://github.com/percona/pg_stat_monitor/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_stat_monitor (PostgreSQL 15-19)` | percona/pg_stat_monitor（SQL拡張 `pg_stat_monitor`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 14 | `CONTRIBUTION-15` | `petere/pguint` (https://github.com/petere/pguint/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pguint (PostgreSQL 15-19)` | petere/pguint（SQL拡張 `pguint`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 15 | `CONTRIBUTION-16` | `pgaudit/set_user` (https://github.com/pgaudit/set_user/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for set_user (PostgreSQL 15-19)` | pgaudit/set_user（SQL拡張 `set_user`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 16 | `CONTRIBUTION-17` | `pgq/pgq` (https://github.com/pgq/pgq/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pgq (PostgreSQL 15-19)` | pgq/pgq（SQL拡張 `pgq`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 17 | `CONTRIBUTION-18` | `postgrespro/pg_variables` (https://github.com/postgrespro/pg_variables/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_variables (PostgreSQL 15-18)` | postgrespro/pg_variables（SQL拡張 `pg_variables`）の Windows x64 非公式ビルド（PostgreSQL 15-18）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 18 | `CONTRIBUTION-19` | `postgrespro/rum` (https://github.com/postgrespro/rum/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for rum (PostgreSQL 15-19)` | postgrespro/rum（SQL拡張 `rum`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 19 | `CONTRIBUTION-20` | `powa-team/pg_qualstats` (https://github.com/powa-team/pg_qualstats/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_qualstats (PostgreSQL 15-19)` | powa-team/pg_qualstats（SQL拡張 `pg_qualstats`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 20 | `CONTRIBUTION-21` | `powa-team/powa-archivist` (https://github.com/powa-team/powa-archivist/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for powa-archivist (powa) (PostgreSQL 15-19)` | powa-team/powa-archivist（SQL拡張 `powa`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 21 | `CONTRIBUTION-22` | `pramsey/pgsql-http` (https://github.com/pramsey/pgsql-http/discussions) | `Unofficial Windows x64 builds & compatibility notes for pgsql-http (http) (PostgreSQL 15-19)` | pramsey/pgsql-http（SQL拡張 `http`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Discussions（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 22 | `CONTRIBUTION-23` | `reorg/pg_repack` (https://github.com/reorg/pg_repack/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for pg_repack (PostgreSQL 15-19)` | reorg/pg_repack（SQL拡張 `pg_repack`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 23 | `CONTRIBUTION-24` | `RhodiumToad/ip4r` (https://github.com/RhodiumToad/ip4r/issues) | `[Info] Unofficial Windows x64 builds & compatibility notes for ip4r (PostgreSQL 15-19)` | RhodiumToad/ip4r（SQL拡張 `ip4r`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitHub Issues（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |
| 24 | `CONTRIBUTION-25` | `dalibo/postgresql_anonymizer` (https://gitlab.com/dalibo/postgresql_anonymizer/-/work_items) | `[Info] Unofficial Windows x64 builds & compatibility notes for postgresql_anonymizer (anon) (PostgreSQL 15-19)` | dalibo/postgresql_anonymizer（SQL拡張 `anon`）の Windows x64 非公式ビルド（PostgreSQL 15-19）と互換性メモを事前共有し、表記や窓口の希望を確認。 | GitLab Work Items（新規投稿） | 既存重複スレッド検出・公開/SEO未完了・未承認・拒否/エラー発生時は即停止（24h上限3件・間隔60分以上）。 |

## 4. 貢献・報告型 `defer` 1件（PR `#1667`）

| # | ID | 宛先 | 件名（条件成立時用 EN） | 要旨（1行） | 送信方法 | 停止条件 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `CONTRIBUTION-04` | `CartoDB/odbc_fdw`（`{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`） | `[Info] Unofficial Windows x64 builds & compatibility notes for odbc_fdw (PostgreSQL 15-19)` | `odbc_fdw`（PostgreSQL 15-19）の Windows x64 ビルド情報共有案だが、アーカイブ済みのため通常は送信しない。 | 条件成立時のみ（現行送信なし） | **デフォルト送信禁止**。アーカイブ解除または公式後継リポジトリ確定までは送らない。 |

## 5. 許可取得型 `watch` 6件（PR `#1667`・新規投稿禁止）

※公開 4 件と `#1418` の watch プール（`PERMISSION-05` / `34` / `43` / `45`）の 1 対 1 紐付け、および非公開 2 件（`PERMISSION-20` / `24`）の実名は私的マスタ側のみで管理します。

| # | 区分 / ID | 宛先 | 件名（条件成立時用 EN） | 要旨（1行） | 送信方法 | 停止条件 |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | 公開 watch #1 | `EnterpriseDB/sslutils` (https://github.com/EnterpriseDB/sslutils/issues/25) | `Follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header)` | 既存 Issue #25 で、`sslutils.c` とルート LICENSE の差異・Windows バイナリ再配布可否の回答状況を確認。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。上流回答前・保留解除前・オーナー個別承認前は送らない。 |
| 2 | 公開 watch #2 | `adunstan/file_text_array_fdw` (https://github.com/adunstan/file_text_array_fdw/issues/6) | `Follow-up on Issue #6: Adding a root PostgreSQL License LICENSE file for file_textarray_fdw (PR offer)` | 既存 Issue #6 で、ルート `LICENSE` ファイル追加 PR の要否について上流の意向を丁寧に確認。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。上流回答済み・重複コメント疑い・未承認時は送らない。 |
| 3 | 公開 watch #3 | `pgroonga/pgroonga` (https://github.com/pgroonga/pgroonga/issues/1078) | `Post-release verification on Issue #1078: PGroonga {{PGROONGA_NEXT_VERSION}} Windows zip third-party licenses & bundled Groonga version` | 既存 Issue #1078 で、次版 Windows ZIP の第三者ライセンス同梱と Groonga 版確定の検証完了を報告。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。PGroonga 次版公開と 3 項目検証完了（`{{PGROONGA_NEXT_VERSION}}` 確定）前は送らない。 |
| 4 | 公開 watch #4 | `theory/pg-semver` (https://github.com/theory/pg-semver/pull/82) | `Packaging watch check-in on PR #82: semver2 on-disk format direction vs. v0.43.0 baseline` | 既存 PR #82 で、`semver2` 形式の今後の方向性と v0.43.0 基準の維持可否を確認。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。PR #82 の方向性が既に確定済み・未承認時は送らない。 |
| 5 | 非公開 watch（`PERMISSION-20`） | 私的マスタ照合（`{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`） | `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})` | 非公開の既存スレッド上で、対象拡張の Windows x64 パッケージ準備状況を丁寧に確認（実名は私的マスタ照合）。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。私的マスタで既存スレッド URL と対象名を確認・個別承認する前は送らない。 |
| 6 | 非公開 watch（`PERMISSION-24`） | 私的マスタ照合（`{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`） | `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})` | 非公開の既存スレッド上で、対象拡張の Windows x64 パッケージ準備状況を丁寧に確認（実名は私的マスタ照合）。 | 既存スレッド返信のみ（新規投稿禁止） | 新規スレッド禁止。私的マスタで既存スレッド URL と対象名を確認・個別承認する前は送らない。 |

## 6. 許可取得型 `hold` 48件（非公開区分サマリーのみ）

- **件数**: **48件**（上流連絡 79 件のうち許可取得型 `hold` の全件。公開側へ個別宛先・対象名・英文本文は一切記載しません）
- **清書済み英文の保管先**: 非公開リポジトリ `pgextwin/private-prep` ドラフト PR `#1`（48/48 件清書済み・試験 4/4 PASS）
- **送信方法**: オーナーが `pgextwin/private-prep` と私的マスタを 1 件ずつ照合し、宛先チャネル（GitHub Issues / Discussions / 既存スレッド等）と許可要件を確認したうえで個別判断
- **停止条件**: 私的マスタ照合・許可取得条件の確認・オーナー個別承認（1件ずつ）が完了するまで **一切送信しない**（現時点 `approved: 0/48`・`sent: 0/48`）

## 7. 承認単位の選択肢と、承認後に起きること（オーナー判断用・直接入力）

オーナーは以下の 4 つの承認単位ごとに「承認／保留」を個別に選べます（**1 単位のみの承認・全件保留のいずれも可能**。現時点はすべて未承認 `0/79件`・実送信 `0/79件` を維持）。

### 7.1 承認単位の選択肢（チェック欄）

- [ ] **単位 A：`ready` 24件（PR `#1666`）** — 貢献・報告型。公開・外部検証・SEO 6/6 完了後に順次新規投稿する対象として承認する（個別除外の指定も可）
- [ ] **単位 B：`defer` 1件（PR `#1667`、`CONTRIBUTION-04`）** — デフォルト送信停止を維持する（アーカイブ解除または公式後継リポジトリ確定時のみ再提示）
- [ ] **単位 C：`watch` 6件（PR `#1667`、公開 4件＋非公開マスク 2件）** — 新規投稿禁止・既存スレッド監視専用を維持する（返信が必要な場合のみ 1 件ずつ個別承認）
- [ ] **単位 D：`hold` 48件（非公開 `pgextwin/private-prep` PR `#1`）** — 非公開・保留を維持する（公開側では承認せず、私的マスタ照合と許可条件確認のうえ個別判断）
- [ ] **全件保留（現状維持）** — 79 件すべて `承認 0/79`・`実送信 0/79` のまま維持する

### 7.2 各単位で承認後に起きること（送信順序・間隔・返信監視・停止条件）

| 承認単位 | 承認後に起きること（送信順序） | 送信間隔・ペース上限 | 返信監視の進め方 | 即時停止条件 |
| --- | --- | --- | --- | --- |
| **`ready` 24件**（`#1666`） | 公開・外部検証・SEO 6/6 の完了を確認後、`CONTRIBUTION-01` → `CONTRIBUTION-25`（`04` 除く）の順に GitHub Issues（21件）・GitHub Discussions（2件）・GitLab Work Items（1件）へ 1 件ずつ新規投稿。 | **全チャネル合算で 24 時間あたり最大 3 件**、**送信間隔 60 分以上**、**バッチ間隔 24 時間以上**（最短でも 8 日以上に分散）。 | 投稿後は対象スレッドの通知・返信を監視し、表記希望・掲載辞退・注意点があれば速やかに反映（辞退時は即時掲載停止）。 | 既存重複スレッドの検出、送信エラー／レート制限、上流からの拒否・停止要請、公開面不具合の再発時は **即座に残り送信を停止**。 |
| **`defer` 1件**（`#1667`） | 承認しても **自動送信は起きない**（アーカイブ済み読み取り専用のため送信不可）。アーカイブ解除または公式後継リポジトリが確定した場合のみ、改めて送信案を再提示。 | 該当なし（送信 0 件）。 | 定期的なアーカイブ解除・後継告知の有無のみ受動確認。 | アーカイブ状態が続く限り **送信禁止を維持**。 |
| **`watch` 6件**（`#1667`） | **新規 Issue / Discussion の投稿は一切起きない**。既存の公開スレッド 4 件・非公開スレッド 2 件（私的マスタ照合）の返信状況のみを監視し、フォローアップ返信が必要な場合だけ 1 件ずつ個別承認を経て既存スレッドへ返信。 | 返信が必要となった場合も、全チャネル合算の上限（24 時間最大 3 件・間隔 60 分以上）に計上。 | 既存スレッド（例：Issue #25 / #6 / #1078 / PR #82 および非公開 2 件）の上流回答・次版リリースを継続監視。 | 上流回答済み、重複コメントの疑い、前提未達（例：次版未公開）、私的マスタ未照合時は **返信しない**。 |
| **`hold` 48件**（`private-prep` `#1`） | 公開側パックからの送信は **一切起きない**。非公開 `pgextwin/private-prep` PR `#1` と私的マスタをオーナーが 1 件ずつ照合し、許可取得条件を満たした案件のみ個別承認へ進める。 | 個別承認後に送信する場合も、全チャネル合算の上限（24 時間最大 3 件・間隔 60 分以上・バッチ間隔 24 時間以上）を厳守。 | 許可依頼の返信・ライセンス確認の書面回答を非公開側台帳で 1 件ずつ追跡。 | 許可条件未確認、私的マスタ未照合、非公開情報露出リスク、上流拒否・回答保留時は **一切送信しない**。 |
