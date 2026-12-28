# 上流連絡 79件 オーナー承認提示 統合1枚物（日本語・平易版）

- **状態**: 承認提示統合完了（**上流連絡承認提示統合 0/1 → 1/1 件** / **上流承認 0/79 件・実送信 0/79 件維持**）
- **参照正本**: ready 24件 = staging draft PR **#1722**（`28070c64ca8513de1f577f808271da1c3a73b641`）、defer 1件＋watch 6件 = staging draft PR **#1723**（`a2dab7af21c972494ac0481ec25f2d6c2497976f`）
- **厳守事項**: 本書は承認判断用の統合サマリーであり、実送信・実投稿・マージ・公開範囲変更は一切行っていません。保留（hold）48件は件数のみ記載し、対象名・内容は公開側へ出しません。

## 1. 全体区分と承認判断の要点（合計 79 件 = 24 + 1 + 6 + 48）

| 区分 | 件数 | 送信先種別 | 目的 | 送信方法・間隔 | 停止条件 | 既定の扱い |
| --- | ---: | --- | --- | --- | --- | --- |
| **ready**（貢献・報告型） | **24 件** | GitHub Issues 21件 / GitHub Discussions 2件 / GitLab Work Items 1件 | 公開済み Windows x64 ビルド・署名カタログの丁寧な情報共有（作業・サポート要求なし、掲載辞退は速やかに尊重） | Muse が API / ブラウザで1件ずつ手動確認しながら送信。間隔は **3〜5 分以上**（初回 3 件パイロット送信後に小休止して反応確認） | レート制限・403/429・スパム判定兆候・掲載拒否/苦情・宛先アーカイブ化を検知したら即停止 | **今回承認対象（推奨）** |
| **defer**（貢献・報告型） | **1 件** | なし（`CartoDB/odbc_fdw` は `archived: true` 読み取り専用） | アーカイブ解除または公式後継リポジトリ確定時のみ情報共有 | 条件成立＋オーナー再承認後にのみ個別送信（意図的プレースホルダ 2 種を置換） | アーカイブ継続中・後継未確定の間は送信不可 | **既定は送信しない** |
| **watch**（許可取得型） | **6 件**（公開 4件＋非公開 2件） | 既存オープン Issue 3件 / 既存オープン PR 1件 / 私的マスタ既存スレッド 2件 | ライセンス確認・次版検証報告・仕様確認など、既存スレッドでの丁寧な状況確認（**新規スレッド起票禁止**） | オーナーが個別承認した案件のみ、既存スレッドへ1件ずつ返信（間隔 **5 分以上**）。非公開 2件は私的マスタ照合後に 5 種プレースホルダ置換、`pgroonga#1078` は次版リリース＆3項目実測後に `{{PGROONGA_NEXT_VERSION}}` 置換 | 既存スレッドクローズ・上流から返信あり（内容確認優先）・条件未達なら即停止 | **既定は監視継続（必要時のみ個別承認）** |
| **保留（hold）** | **48 件** | 非公開（私的マスタ管理） | 公開側には件数のみ計上（対象名・内容は非公開） | 本提示物の送信対象外（別途オーナー私的環境で判断） | — | **今回は対象外（件数のみ）** |
| **合計** | **79 件** | — | — | **上流承認 0/79・実送信 0/79 維持** | — | — |

## 2. 意図的な承認時プレースホルダ一覧（`#1723` 由来・欠陥ではない）

以下 8 種は、条件成立時または私的マスタ照合時にのみ埋める意図的なプレースホルダです（`#1722` の ready 24件は未解決トークン **0件**）。

- `defer` 1件（`CONTRIBUTION-04`）: `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`、`{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}`
- `watch` 公開 1件（`pgroonga/pgroonga#1078`）: `{{PGROONGA_NEXT_VERSION}}`
- `watch` 非公開 2件（`PERMISSION-20` / `PERMISSION-24`）: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`、`{{PRIVATE_MASTER_SQL_EXTENSION}}`、`{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`、`{{PG_MAJOR_RANGE}}`、`{{UPSTREAM_TOPIC_SUMMARY}}`

## 3. オーナー承認の選択肢と推奨案

- **選択肢 A（推奨：区分別承認）**: **ready 24件のみ承認**し、`defer 1件` は送信見送り維持、`watch 6件` は監視継続（必要時に個別承認）、`保留 48件` は対象外とする。
- **選択肢 B（個別除外付き承認）**: `ready 24件` のうち特定番号（例：`#01` や GitLab `#24` 等）を除外して承認し、残件のみ送信する。
- **選択肢 C（watch 一部同時承認）**: `ready 24件` に加え、`watch 公開` のうち条件が揃っている既存スレッド（例：`sslutils#25` / `file_text_array_fdw#6` / `pg-semver#82`）を選んで既存スレッド返信を同時承認する（`pgroonga#1078` は次版検証後、非公開 2件は私的マスタ照合後）。
- **選択肢 D（全件保留）**: 今は送信せず、承認 0/79 のまま待機する。

## 4. 承認後に Muse が実送信する順序

1. **Step 1（パイロット送信・3件）**: 承認済み `ready` から GitHub Discussions 2件（`plpgsql_check`・`pgsql-http`）＋代表 GitHub Issue 1件（`pglogical`）を 3〜5 分間隔で送信し、表示崩れ・Bot 誤検知・エラーが無いことを確認する。
2. **Step 2（ready GitHub Issues 残 20件）**: 3〜5 分間隔で順次送信する（各送信直前にリポジトリ未アーカイブ・Issues 有効を再確認）。
3. **Step 3（ready GitLab Work Items 1件）**: `dalibo/postgresql_anonymizer`（`anon`）へ送信する。
4. **Step 4（watch 個別承認分のみ・任意）**: オーナーが明示承認した既存スレッドのみ、5 分以上間隔を空けて返信する（新規スレッドは一切立てない）。`defer 1件` はアーカイブ解除／公式後継確定＋再承認まで実行しない。
5. **全ステップ共通の停止ルール**: レート制限（403/429）・アカウント警告・上流からの拒否や懸念・宛先状態変化を 1 件でも検知した時点で即座に後続送信を停止し、オーナーへ報告する。

## 5. ready 24件＋defer 1件＋watch 6件 ＝ 31件一覧表（本文は参照 PR を正本）

| # | 区分 | ID | 対象（公開範囲のみ） | チャネル | 件名要旨 | 意図的プレースホルダ | 入力 PR 参照 |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 01 | `ready` | `CONTRIBUTION-01` | 2ndQuadrant/pglogical (pglogical 2.4.8, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pglogical (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #01 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §01) |
| 02 | `ready` | `CONTRIBUTION-02` | alitrack/duckdb_fdw (duckdb_fdw 2.0.2, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for duckdb_fdw (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #02 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §02) |
| 03 | `ready` | `CONTRIBUTION-03` | aws/pg_tle (pg_tle 1.5.3, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_tle (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #03 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §03) |
| 04 | `ready` | `CONTRIBUTION-05` | ChenHuajun/pg_roaringbitmap (roaringbitmap 1.3.0, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_roaringbitmap / roaringbitmap (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #04 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §04) |
| 05 | `ready` | `CONTRIBUTION-06` | CrunchyData/pg_incremental (pg_incremental 1.6.1, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_incremental (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #05 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §05) |
| 06 | `ready` | `CONTRIBUTION-07` | cybertec-postgresql/pg_show_plans (pg_show_plans 2.1.8, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_show_plans (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #06 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §06) |
| 07 | `ready` | `CONTRIBUTION-08` | cybertec-postgresql/pg_squeeze (pg_squeeze 1.9.6, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_squeeze (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #07 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §07) |
| 08 | `ready` | `CONTRIBUTION-09` | EnterpriseDB/pg_failover_slots (pg_failover_slots 1.2.1, PostgreSQL 15-18) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_failover_slots (PostgreSQL 15-18) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #08 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §08) |
| 09 | `ready` | `CONTRIBUTION-10` | EnterpriseDB/system_stats (system_stats 4.1, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for system_stats (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #09 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §09) |
| 10 | `ready` | `CONTRIBUTION-11` | HexaCluster/credcheck (credcheck 6.0, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for credcheck (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #10 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §10) |
| 11 | `ready` | `CONTRIBUTION-12` | okbob/plpgsql_check (plpgsql_check 2.12.1, PostgreSQL 15-19) | GitHub Discussions | Unofficial Windows x64 builds & compatibility notes for plpgsql_check (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #11 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §11) |
| 12 | `ready` | `CONTRIBUTION-13` | ossc-db/pg_store_plans (pg_store_plans 1.10, PostgreSQL 15-18) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_store_plans (PostgreSQL 15-18) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #12 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §12) |
| 13 | `ready` | `CONTRIBUTION-14` | percona/pg_stat_monitor (pg_stat_monitor 2.4.1, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_stat_monitor (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #13 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §13) |
| 14 | `ready` | `CONTRIBUTION-15` | petere/pguint (pguint 1.20260630, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pguint (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #14 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §14) |
| 15 | `ready` | `CONTRIBUTION-16` | pgaudit/set_user (set_user 4.3.0, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for set_user (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #15 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §15) |
| 16 | `ready` | `CONTRIBUTION-17` | pgq/pgq (pgq 3.5.3, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pgq (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #16 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §16) |
| 17 | `ready` | `CONTRIBUTION-18` | postgrespro/pg_variables (pg_variables 1.2.1, PostgreSQL 15-18) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_variables (PostgreSQL 15-18) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #17 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §17) |
| 18 | `ready` | `CONTRIBUTION-19` | postgrespro/rum (rum 1.3.15, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for rum (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #18 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §18) |
| 19 | `ready` | `CONTRIBUTION-20` | powa-team/pg_qualstats (pg_qualstats 2.1.4, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_qualstats (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #19 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §19) |
| 20 | `ready` | `CONTRIBUTION-21` | powa-team/powa-archivist (powa 5.3.0, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for powa-archivist / powa (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #20 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §20) |
| 21 | `ready` | `CONTRIBUTION-22` | pramsey/pgsql-http (http 1.7.2, PostgreSQL 15-19) | GitHub Discussions | Unofficial Windows x64 builds & compatibility notes for pgsql-http / http (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #21 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §21) |
| 22 | `ready` | `CONTRIBUTION-23` | reorg/pg_repack (pg_repack 1.5.3, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for pg_repack (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #22 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §22) |
| 23 | `ready` | `CONTRIBUTION-24` | RhodiumToad/ip4r (ip4r 2.4.3, PostgreSQL 15-19) | GitHub Issues | [Info] Unofficial Windows x64 builds & compatibility notes for ip4r (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #23 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §23) |
| 24 | `ready` | `CONTRIBUTION-25` | dalibo/postgresql_anonymizer (anon 3.4.0, PostgreSQL 15-19) | GitLab Work Items (Public Issue Tracker) | [Info] Unofficial Windows x64 builds & compatibility notes for postgresql_anonymizer / anon (PostgreSQL 15-19) | なし | PR #1722 (`upstream-ready24-english-final-v2.jsonl` #24 / `UPSTREAM-READY24-ENGLISH-FINAL-COPY-V2.md` §24) |
| 25 | `defer` | `CONTRIBUTION-04` | CartoDB/odbc_fdw (odbc_fdw 0.5.2.3, PG 15-19 / archived) | NONE_ARCHIVED_READ_ONLY | [Info] Unofficial Windows x64 builds & compatibility notes for odbc_fdw (PostgreSQL 15-19) | `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`, `{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}` | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #01 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §01) |
| 26 | `watch_public` | `PUBLIC-WATCH-01` | EnterpriseDB/sslutils (sslutils / 既存スレッド監視) | GitHub Existing Open Issue | Follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header) | なし | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #02 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §02) |
| 27 | `watch_public` | `PUBLIC-WATCH-02` | adunstan/file_text_array_fdw (file_textarray_fdw / 既存スレッド監視) | GitHub Existing Open Issue | Follow-up on Issue #6: Adding a root PostgreSQL License LICENSE file for file_textarray_fdw (PR offer) | なし | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #03 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §03) |
| 28 | `watch_public` | `PUBLIC-WATCH-03` | pgroonga/pgroonga (pgroonga / 既存スレッド監視) | GitHub Existing Open Issue | Post-release verification on Issue #1078: PGroonga {{PGROONGA_NEXT_VERSION}} Windows zip third-party licenses & bundled Groonga version | `{{PGROONGA_NEXT_VERSION}}` | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #04 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §04) |
| 29 | `watch_public` | `PUBLIC-WATCH-04` | theory/pg-semver (semver / 既存スレッド監視) | GitHub Existing Open Pull Request | Packaging watch check-in on PR #82: semver2 on-disk format direction vs. v0.43.0 baseline | なし | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #05 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §05) |
| 30 | `watch_non_public` | `PERMISSION-20` | PERMISSION-20 (PRIVATE_MASTER_MASKED / 既存スレッド専用) | existing_thread_only | Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}}) | `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{UPSTREAM_TOPIC_SUMMARY}}` | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #06 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §06) |
| 31 | `watch_non_public` | `PERMISSION-24` | PERMISSION-24 (PRIVATE_MASTER_MASKED / 既存スレッド専用) | existing_thread_only | Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}}) | `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{UPSTREAM_TOPIC_SUMMARY}}` | PR #1723 (`upstream-defer1-watch6-approval-ready-v2.jsonl` #07 / `UPSTREAM-DEFER1-WATCH6-APPROVAL-PRESENTATION-V2.md` §07) |
