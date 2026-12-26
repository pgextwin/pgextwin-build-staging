# 上流連絡 79 件 承認可能な直接入力パック (`0/79 → 23/79`)

上流連絡 79 件（貢献・報告型 25 件＋許可取得型 54 件）について、公開情報および PR `#610`（`ff42ff7ec262302ba10b31d45927767f41328c79`）の公開安全範囲のみから、**オーナーが一括で承認／却下を判断できる直接入力**を整備したドラフトパックです。

- **分子進捗（ready 化件数）**: **`0/79 → 23/79`（+23 件）**
  - **貢献・報告型（25 件）**: **`23/25` READY** / **`2/25` 要確認（計上外）**
  - **許可取得型（54 件）**: **`0/54` READY** / **`54/54` 要確認（計上外）**
- **ガバナンス厳守**: `approvedCount=0/79`・`sentCount=0/79`・`externalCommunications=0`・`formalBindingCount=0`・私的マスタ転記なし・捏造なし。
- **重複確認**: PR `#610`（マスク済みワークシートのみ、件名・本文・送信前チェックなし）、`#624`（オフライン検証器）、`#612`/`#613`/`#614`（参照数再評価）と重複 **0 件**。

## 1. READY 23 件（貢献・報告型・ライブ窓口確認済み）

| Row ID | 上流リポジトリ | 窓口種別 | 確認済み宛先 URL |
|---|---|---|---|
| `CONTRIBUTION-01` | `2ndQuadrant/pglogical` | GitHub Issues | https://github.com/2ndQuadrant/pglogical/issues |
| `CONTRIBUTION-02` | `alitrack/duckdb_fdw` | GitHub Issues | https://github.com/alitrack/duckdb_fdw/issues |
| `CONTRIBUTION-03` | `aws/pg_tle` | GitHub Issues | https://github.com/aws/pg_tle/issues |
| `CONTRIBUTION-05` | `ChenHuajun/pg_roaringbitmap` | GitHub Issues | https://github.com/ChenHuajun/pg_roaringbitmap/issues |
| `CONTRIBUTION-06` | `CrunchyData/pg_incremental` | GitHub Issues | https://github.com/CrunchyData/pg_incremental/issues |
| `CONTRIBUTION-07` | `cybertec-postgresql/pg_show_plans` | GitHub Issues | https://github.com/cybertec-postgresql/pg_show_plans/issues |
| `CONTRIBUTION-08` | `cybertec-postgresql/pg_squeeze` | GitHub Issues | https://github.com/cybertec-postgresql/pg_squeeze/issues |
| `CONTRIBUTION-09` | `EnterpriseDB/pg_failover_slots` | GitHub Issues | https://github.com/EnterpriseDB/pg_failover_slots/issues |
| `CONTRIBUTION-10` | `EnterpriseDB/system_stats` | GitHub Issues | https://github.com/EnterpriseDB/system_stats/issues |
| `CONTRIBUTION-11` | `HexaCluster/credcheck` | GitHub Issues | https://github.com/HexaCluster/credcheck/issues |
| `CONTRIBUTION-12` | `okbob/plpgsql_check` | GitHub Discussions | https://github.com/okbob/plpgsql_check/discussions |
| `CONTRIBUTION-13` | `ossc-db/pg_store_plans` | GitHub Issues | https://github.com/ossc-db/pg_store_plans/issues |
| `CONTRIBUTION-14` | `percona/pg_stat_monitor` | GitHub Issues | https://github.com/percona/pg_stat_monitor/issues |
| `CONTRIBUTION-15` | `petere/pguint` | GitHub Issues | https://github.com/petere/pguint/issues |
| `CONTRIBUTION-16` | `pgaudit/set_user` | GitHub Issues | https://github.com/pgaudit/set_user/issues |
| `CONTRIBUTION-17` | `pgq/pgq` | GitHub Issues | https://github.com/pgq/pgq/issues |
| `CONTRIBUTION-18` | `postgrespro/pg_variables` | GitHub Issues | https://github.com/postgrespro/pg_variables/issues |
| `CONTRIBUTION-19` | `postgrespro/rum` | GitHub Issues | https://github.com/postgrespro/rum/issues |
| `CONTRIBUTION-20` | `powa-team/pg_qualstats` | GitHub Issues | https://github.com/powa-team/pg_qualstats/issues |
| `CONTRIBUTION-21` | `powa-team/powa-archivist` | GitHub Issues | https://github.com/powa-team/powa-archivist/issues |
| `CONTRIBUTION-22` | `pramsey/pgsql-http` | GitHub Discussions | https://github.com/pramsey/pgsql-http/discussions |
| `CONTRIBUTION-23` | `reorg/pg_repack` | GitHub Issues | https://github.com/reorg/pg_repack/issues |
| `CONTRIBUTION-24` | `RhodiumToad/ip4r` | GitHub Issues | https://github.com/RhodiumToad/ip4r/issues |

全 23 件の英語件名・英語本文・根拠リンク・送信前チェックは `contribution-23-english-drafts.md` および `upstream-outreach-79-direct-inputs.json` / `.csv` に収録しています。

## 2. 要確認 56 件（分子計上外・捏造防止）

### 2.1 貢献・報告型 2 件（ライブ実測で窓口不可／未確認）
- **`CONTRIBUTION-04`（`CartoDB/odbc_fdw`）**: GitHub API 実測で `archived=true`（読取専用・新規 Issue 投稿不可）。代替窓口確認または見送り判断が必要。
- **`CONTRIBUTION-25`（`dalibo/postgresql_anonymizer`）**: GitLab `https://gitlab.com/dalibo/postgresql_anonymizer/-/issues` 実測が `HTTP 404`。公式の受付窓口確認が必要。

### 2.2 許可取得型 54 件（`PERMISSION-01` 〜 `PERMISSION-54`）
- PR `#610` の通り、個別宛先・対象リポジトリ・連絡理由のマッピングはオーナー私的マスタ（`bbcb6e440e...`、`privatePermissionReferenceListPublished=false`）のみに保持されており、公開リポジトリには存在しません。
- 捏造・私的マスタ転記を避けるため全 54 件を **`NEEDS_REVIEW`（要確認）** として分子 `0/54` のままとし、CSV/JSON に全 54 行を揃えた上で、オーナーがローカルで差し込める標準英語許可取得テンプレートを `upstream-outreach-79-direct-inputs.json` の `reusablePermissionRequestTemplateEn` に同梱しています。
- 参考（PR `#610` 公開済み既存 watch スレッド 4 件・新規投稿ではない参照）:
  - `https://github.com/EnterpriseDB/sslutils/issues/25`
  - `https://github.com/adunstan/file_text_array_fdw/issues/6`
  - `https://github.com/pgroonga/pgroonga/issues/1078`
  - `https://github.com/theory/pg-semver/pull/82`

## 3. ファイル一覧（5 件）

1. `docs/upstream-outreach-79-approval-ready-inputs-v1/README.md` — オーナー一括承認用サマリ
2. `docs/upstream-outreach-79-approval-ready-inputs-v1/upstream-outreach-79-direct-inputs.json` — 全 79 件機械可読 JSON
3. `docs/upstream-outreach-79-approval-ready-inputs-v1/upstream-outreach-79-direct-inputs.csv` — 全 79 件機械可読 CSV
4. `docs/upstream-outreach-79-approval-ready-inputs-v1/contribution-23-english-drafts.md` — READY 23 件の英語ドラフト集
5. `docs/upstream-outreach-79-approval-ready-inputs-v1/test_upstream_outreach_79.py` — オフライン整合性テストスイート
