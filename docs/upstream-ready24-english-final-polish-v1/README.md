# 上流連絡 ready 24件 英文最終清書・点検パック

**ステータス: 英文最終清書・点検完了（上流連絡 ready 24件 英文最終清書 `0/24 → 24/24`・上流承認 `0/79`・実送信 `0/79` 維持）**
※正本照合先: `#1418`（79件オーナー承認提示）・`#1092`（79件統一パック）・`pgextwin/catalog-clean-candidate` `cb69dec7`（`registry/current.pending.json`）。正式収録・公開・署名・マージ・リポ操作・上流への実送信・外部登録は一切行っていません。分母・ゲート・未完了項目の新規追加もありません。

## 1. 点検結果サマリー（対象 24/24件：`CONTRIBUTION-01..03`・`CONTRIBUTION-05..25`）

1. **PostgreSQL 対応範囲の過大記載修正（3件）**:
   - 旧ドラフト（`#1092` / `#832`）では全件一律で `PostgreSQL 15-19` と記載されていたが、`cb69dec7` の `registry/current.pending.json` 実測スロットでは以下3件が **`PostgreSQL 15-18`** のみ収録であることを検出し、件名・本文とも **`PostgreSQL 15-18`** へ修正しました。
     - `CONTRIBUTION-09`（`EnterpriseDB/pg_failover_slots`）
     - `CONTRIBUTION-13`（`ossc-db/pg_store_plans`）
     - `CONTRIBUTION-18`（`postgrespro/pg_variables`）
   - 残り21件は `cb69dec7` にて `PostgreSQL 15-19` 全5版収録であることを確認済みです。
2. **リポジトリ名と SQL 拡張名の明確化（4件）**:
   - リポジトリ名と PostgreSQL 拡張名（`CREATE EXTENSION` 名）が異なる4件について、件名・本文に SQL 拡張名を併記しました。
     - `CONTRIBUTION-05`（`ChenHuajun/pg_roaringbitmap` → `roaringbitmap`）
     - `CONTRIBUTION-21`（`powa-team/powa-archivist` → `powa`）
     - `CONTRIBUTION-22`（`pramsey/pgsql-http` → `http`）
     - `CONTRIBUTION-25`（`dalibo/postgresql_anonymizer` → `anon`）
3. **英文トーン・表現統一・プレースホルダ点検（全24件）**:
   - 全24件の宛先 URL・チャネル種別（GitHub Issues 21件・GitHub Discussions 2件・GitLab Work Items 1件）が `#1418` / `#1092` と完全一致することを確認しました。
   - 23件に残っていた `wording/attribution` 表記を `wording or attribution` へ統一し、簡潔かつ丁寧な情報共有文面（対応不要・掲載辞退は即時尊重）へ清書しました。
   - 未置換プレースホルダ（`{{...}}` / `TBD` / `TODO`）や非公開リポ参照（`staging` / `clean-candidate`）は全24件で **0件** です。
   - `CONTRIBUTION-04`（`CartoDB/odbc_fdw`、archived read-only、`#845`）は `#1418` の `defer`（送信対象外）どおり本24件に含めていません。

## 2. 収録ファイル一覧

- `docs/upstream-ready24-english-final-polish-v1/README.md`（本サマリー）
- `docs/upstream-ready24-english-final-polish-v1/upstream-ready24-english-final.jsonl`（24件の機械可読・最終英文清書レコード）
- `docs/upstream-ready24-english-final-polish-v1/UPSTREAM-READY24-ENGLISH-FINAL-COPY.md`（24件のオーナー確認・そのまま転記できる最終英文一覧）
- `docs/upstream-ready24-english-final-polish-v1/test_upstream_ready24_english_final.py`（件数・PG対応範囲・SQL拡張名・プレースホルダ0件・未送信維持を検証する unittest）
