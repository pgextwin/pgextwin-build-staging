# Phase B 切替失敗時 切り戻し手順（候補文書）

> **位置づけ**: 本書は Phase B 公開切替（`pgextwin/build-clean-candidate` → `pgextwin/build`、`pgextwin/catalog-clean-candidate` → `pgextwin/catalog`）の途中または直後に異常が判明した場合の**切り戻し手順候補**です。オーナー明示承認なしにリネーム・公開設定変更・削除・workflow dispatch を実行しないでください。

## 1. 対象リポジトリと退避名（現行方針との対応）

| 役割 | 現行公開名 | 切替時の退避名（例） | 新規 clean 候補名 |
| --- | --- | --- | --- |
| Build | `pgextwin/build` | `pgextwin/build-legacy-archive` | `pgextwin/build-clean-candidate` |
| Catalog / Website / CLI | `pgextwin/catalog` | `pgextwin/catalog-legacy-archive` | `pgextwin/catalog-clean-candidate` |

- **削除禁止**: 退避リポジトリ（`pgextwin/build-legacy-archive`・`pgextwin/catalog-legacy-archive`）は切替安定確認まで絶対に削除しない。
- **参照整合**: 切替前後の公開状態比較には、既存の読み取り専用スナップショット比較器（PR #1583 / PR #1587）を併用する。

## 2. 切り戻し発動条件

以下のいずれかを満たした場合、Phase B 切替を中止し即座に第3節の逆順手順へ移行する。

1. リネーム途中で `pgextwin/build` または `pgextwin/catalog` の名前衝突・権限エラーが発生した。
2. `https://pgextwin.github.io/catalog/` の GitHub Pages（`workflow` ソース）が復旧不能な 404／破損状態となった。
3. `main` ブランチ保護ルール・Actions 権限・署名検証前提のいずれかに致命的不整合が見つかった。
4. オーナーが Phase B 切替の中止・差し戻しを指示した。

## 3. 切り戻し実行順序（厳守：切替の完全逆順）

1. **Step 1 — 新規候補の凍結（誤書き込み防止）**
   - `pgextwin/catalog`（切替済みの場合）および `pgextwin/build`（切替済みの場合）への新規マージ・リリース作成・workflow 実行を停止する。
2. **Step 2 — `pgextwin/catalog` 側の逆順復元（先にサイト・カタログ面を戻す）**
   - 切替済みの `pgextwin/catalog` を `pgextwin/catalog-clean-candidate` へリネームして戻す。
   - 退避していた `pgextwin/catalog-legacy-archive` を `pgextwin/catalog` へリネームして戻す。
   - `pgextwin/catalog` の設定を実測スナップショット値と照合する：
     - GitHub Pages：`build_type=workflow`, `source=main:/`, `html_url=https://pgextwin.github.io/catalog/`
     - `main` ブランチ保護：`enforce_admins=true`, `required_pull_request_reviews=true`, `required_status_checks=["validate"]`, `allow_force_pushes=false`, `allow_deletions=false`
     - `description`・`homepage`（`https://pgextwin.github.io/catalog/`）・`topics`（`cli`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64`）
3. **Step 3 — `pgextwin/build` 側の逆順復元**
   - 切替済みの `pgextwin/build` を `pgextwin/build-clean-candidate` へリネームして戻す。
   - 退避していた `pgextwin/build-legacy-archive` を `pgextwin/build` へリネームして戻す。
   - `pgextwin/build` の設定を実測スナップショット値と照合する：
     - `main` ブランチ保護：`enforce_admins=true`, `required_pull_request_reviews=true`, `required_status_checks=["resolver"]`, `allow_force_pushes=false`, `allow_deletions=false`
     - Active rulesets：`issue311-state-actor`, `issue311-state-integrity`
     - `description`・`homepage`（`https://pgextwin.github.io/catalog/`）・`topics`（`msvc`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64`）
4. **Step 4 — Org 外観・公開到達性の読み取り専用検証**
   - `orgs/pgextwin` の `name`・`description`・`blog`（`https://pgextwin.github.io/catalog/`）に変化がないことを `gh api` で確認する。
   - `https://pgextwin.github.io/catalog/` の HTTP 200 到達と、既存 `pgextwin/build`・`pgextwin/catalog` の既知 Release URL が維持されていることを確認する。
   - 秘密情報の値はログ・PR・報告へ一切転記しない。
