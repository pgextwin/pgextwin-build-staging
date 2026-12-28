# 上流連絡 defer 1件＋watch 6件 英文最終清書・点検パック（0/7 → 7/7）

**ステータス: 英文最終清書・点検完了（上流連絡 defer 1件＋watch 6件 英文最終清書 `0/7 → 7/7`・上流承認 `0/79`・実送信 `0/79` 維持）**
※正本照合先: `#1418`（79件オーナー承認提示）・`#1092`（79件統一パック）・`#845`（`CONTRIBUTION-04` archived 処分）・`pgextwin/catalog-clean-candidate` `cb69dec7`（`registry/current.pending.json`・`site/data/not-included.json`）。`#1666`（ready 24件）とは一切重複しません。上流への実送信、正式収録・公開・署名・マージ・リポ操作・外部登録は一切行っていません。分母・ゲート・未完了項目の新規追加もありません。

## 1. 対象内訳（合計 7/7件・すべてデフォルト未送信／条件成立時専用）

| 区分 | 件数 | 正本ID / 対象 | 正本ステータス（`#1418`） | `cb69dec7` 実測照合 |
|---|---:|---|---|---|
| **defer** | **1件** | `CONTRIBUTION-04`（`CartoDB/odbc_fdw`） | `DO_NOT_SEND_ARCHIVED_READ_ONLY`（`#845`） | `odbc_fdw` 収録済み（`PostgreSQL 15-19`） |
| **watch（公開4件プール）** | **4件** | `EnterpriseDB/sslutils#25` / `adunstan/file_text_array_fdw#6` / `pgroonga/pgroonga#1078` / `theory/pg-semver#82`<br>（※`#1418` 正本プール `PERMISSION-05/34/43/45` との 1対1 紐付けはオーナー私的マスタでのみ確定・推測禁止） | `WATCH_ONLY_NO_NEW_THREAD` | `sslutils` / `pgroonga` / `semver` は `not-included.json`（保留中）、`file_textarray_fdw` はルート `LICENSE` 待ち |
| **watch（非公開2件）** | **2件** | `PERMISSION-20` / `PERMISSION-24`（`PRIVATE_MASTER_MASKED`） | `WATCH_ONLY_NO_NEW_CONTACT` | 私的マスタ未開示のため実名推測を禁止し明示プレースホルダ化 |

## 2. 点検で検出・解消した主な矛盾と清書内容

1. **`CONTRIBUTION-04`（defer 1件）の空欄補完＆条件ガード明記**: `#1092` では件名・本文とも空欄だったため、アーカイブ解除または公式後継リポジトリ指定時にのみ使える条件付き英文清書（`odbc_fdw` / `PostgreSQL 15-19` 実測一致・`{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}` 明示）を整備しました。
2. **watch 公開4件の前提矛盾・季節表現・旧プレースホルダ解消**:
   - `EnterpriseDB/sslutils#25`: 季節依存の `"after the holiday break"` を除去し、任意のタイミングで使える丁寧な既存スレッド確認文へ清書（`sslutils` 保留ガード維持）。
   - `adunstan/file_text_array_fdw#6`: リポジトリ名 `adunstan/file_text_array_fdw` と SQL 拡張名 `file_textarray_fdw` を正確に区別し、日付固定表現を排した既存スレッド返信文へ清書。
   - `pgroonga/pgroonga#1078`: `<NEXT_VERSION>` を明示プレースホルダ `{{PGROONGA_NEXT_VERSION}}` へ統一し、「次版リリース＋3項目検証完了後のみ使用」の条件ガードを明記。
   - `theory/pg-semver#82`: SQL 拡張名 `semver` が `cb69dec7` 時点で非収録（保留）である事実と整合させ、既存 PR `#82` 向け確認コメントとして清書。
3. **watch 非公開2件（`PERMISSION-20`・`PERMISSION-24`）の `#1092` 矛盾解消**: `#1092` 側の未検証行は新規 Issue 起票ドラフトかつ日本語見出し（`- **想定件名**` 等）が混在しており、`#1418` の `WATCH_ONLY_NO_NEW_CONTACT`・`PRIVATE_MASTER_MASKED` 方針と矛盾していました。新規スレッド禁止・私的マスタ照合前提の既存スレッド返信専用英文テンプレート（明示プレースホルダ付き・実名推測ゼロ）へ清書しました。

## 3. 収録ファイル一覧

- `docs/upstream-defer1-watch6-english-final-polish-v1/README.md`（本サマリー）
- `docs/upstream-defer1-watch6-english-final-polish-v1/UPSTREAM-DEFER1-WATCH6-ENGLISH-FINAL-COPY.md`（全7件の最終英文＋日本語確認ガイド）
- `docs/upstream-defer1-watch6-english-final-polish-v1/upstream-defer1-watch6-english-final.jsonl`（全7件の機械可読レコード）
- `docs/upstream-defer1-watch6-english-final-polish-v1/test_upstream_defer1_watch6_english_final.py`（件数・非重複・矛盾解消・プレースホルダ明示・`0/79` 維持の検証 unittest）
