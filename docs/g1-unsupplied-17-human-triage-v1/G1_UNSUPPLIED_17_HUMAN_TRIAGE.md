# G1 未供給 17 項目 人間向け切り分けガイド（dot #1622 基準）

**作成**: Muse / **基準ソース**: `pgextwin/pgextwin-build-staging` PR `#1622`（HEAD `a621eb5104155576a31f54663d178e148ca78b0b`、JSON SHA-256 `cde442445448406a06e43199fe8205c7ea7bde8be707bb0966617d6d476a985a`）
**前提**: 公開ドキュメント残 8 文書・10 配置の最終照合・直接入力は既存ドラフト PR（`#1602` / `#1610` / `#1614`）で完了済み（増分 `+0` 文書・`+0` 配置、60/68 文書・74/84 配置維持）のため重複 PR は作らず、G1 未供給 17 項目の人間向け切り分けをまとめました。

---

## 結論（1 行サマリー）

**承認前に実測で埋めるべき残件は `0` 件です。** 残り 17 件の内訳は **① オーナー一括承認で確定する切替後目標設定が `16` 件**、**② Phase B 実行手順 `C-2` の実行時にのみ観測確定する項目が `1` 件** です。

| 区分 | 件数 | 意味・オーナーの行動 |
| --- | --- | --- |
| **A. オーナー一括承認で確定する項目** | **16 件** | 現行 4 リポジトリの実測は `#1620`（admin 4/4）・`#1622`（Actions 4/4・Pages 2/2・移行先名 2/2）で完了済み。「現行方針どおりの切替後目標値でよいか」を一括承認するだけで 16 件すべて確定します |
| **B. 承認前に実測で埋められる項目** | **0 件** | 事前実測はすべて完了済み（追加の事前読取不要） |
| **C. Phase B 実行時に確定（観測）される項目** | **1 件** | `legacy_catalog.existing_pages_stop_observed`（現行公開中の旧 Catalog Pages を手順 `C-2` で停止した直後に観測確定） |
| **合計** | **17 件** | 新規ゲート・分母・未完了項目の追加なし（すべて既存プランナー内の 17 ラベル） |

---

## A. オーナー一括承認で確定する項目（16 件）

※ いずれも現時点の確定値は `null`（未承認）。下表の「推奨目標案」で一括承認するか、個別変更したい項目だけ番号でご指定ください。

### A-1. 新 `pgextwin/build`（`build-clean-candidate` 切替後）の目標設定（7 件）

| # | 項目キー | 現行 `pgextwin/build` 実測値 | 現行 clean 候補 | 推奨目標案（一括承認時） |
| --- | --- | --- | --- | --- |
| 1 | `clean_build.homepage` | `https://pgextwin.github.io/catalog/` | `null` | 現行踏襲（`https://pgextwin.github.io/catalog/`） |
| 2 | `clean_build.topics` | `msvc`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64` | `[]` | 現行踏襲（6 トピック） |
| 3 | `clean_build.has_wiki` | `true` | `false` | `false`（Wiki 不要なら現行 clean 維持）または現行踏襲 |
| 4 | `clean_build.has_discussions` | `false` | `false` | `false`（現行どおり無効） |
| 5 | `clean_build.actions_policy` | `enabled=true`, `allowedActions=all`, `shaPinningRequired=true` | 09:02 実測済み | 現行踏襲（有効・SHA pin 必須） |
| 6 | `clean_build.workflow_permissions` | 09:02 実測済み | 09:02 実測済み | 最小権限（read デフォルト・必要ジョブのみ明示） |
| 7 | `clean_build.main_protection` | 保護あり（`strict`, `resolver/validate`, review 0） | 未保護（404） | `main` 保護を有効化（必須チェック・フォースプッシュ禁止） |

### A-2. 新 `pgextwin/catalog`（`catalog-clean-candidate` 切替後）の目標設定（7 件）

| # | 項目キー | 現行 `pgextwin/catalog` 実測値 | 現行 clean 候補 | 推奨目標案（一括承認時） |
| --- | --- | --- | --- | --- |
| 8 | `clean_catalog.homepage` | `https://pgextwin.github.io/catalog/` | `null` | 現行踏襲（`https://pgextwin.github.io/catalog/`） |
| 9 | `clean_catalog.topics` | `cli`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64` | `[]` | 現行踏襲（6 トピック） |
| 10 | `clean_catalog.has_wiki` | `true` | `false` | `false`（Wiki 不要なら現行 clean 維持）または現行踏襲 |
| 11 | `clean_catalog.pages` | `enabled=true` | `false` | 手順 `C-4` で GitHub Pages 有効化（旧 Pages 停止後） |
| 12 | `clean_catalog.actions_policy` | `enabled=true`, `allowedActions=all`, `shaPinningRequired=true` | 09:02 実測済み | 現行踏襲（有効・SHA pin 必須） |
| 13 | `clean_catalog.workflow_permissions` | 09:02 実測済み | 09:02 実測済み | 最小権限（read デフォルト・必要ジョブのみ明示） |
| 14 | `clean_catalog.main_protection` | 保護あり | 未保護（404） | `main` 保護を有効化（必須チェック・フォースプッシュ禁止） |

### A-3. 旧リポジトリ退避後（`pgextwin/build-dev`・`pgextwin/catalog-dev`）の Actions 目標設定（2 件）

| # | 項目キー | 現行実測値 | 推奨目標案（一括承認時） |
| --- | --- | --- | --- |
| 15 | `legacy_build.actions_policy` | `enabled=true`（現行 `pgextwin/build`） | 退避先 `build-dev`（Private）では誤実行防止のため **Actions 無効化**（`enabled=false`） |
| 16 | `legacy_catalog.actions_policy` | `enabled=true`（現行 `pgextwin/catalog`） | 退避先 `catalog-dev`（Private）では誤実行防止のため **Actions 無効化**（`enabled=false`） |

---

## B. 承認前に実測で埋められる項目（0 件）

- **該当なし（0 件）**。
- 現行 4 リポジトリの事前実測は以下ですべて完了済みです：
  - 現行 admin / branch protection（`4/4`）：PR `#1620`（`95c6f2d1a6f05b414409369c2c8f7f5eef453939`）
  - 現行 Actions ポリシー・Workflow 権限（`4/4`）、Pages（`2/2`）、移行先名空き確認 `pgextwin/build-dev`・`pgextwin/catalog-dev`（`404` 空き確認 `2/2`）：PR `#1622`（`a621eb5104155576a31f54663d178e148ca78b0b`）

---

## C. Phase B 切替実行時にのみ確定（観測）される項目（1 件）

| # | 項目キー | 現行実測値 | 確定タイミング・理由 |
| --- | --- | --- | --- |
| 17 | `legacy_catalog.existing_pages_stop_observed` | `observedEnabled=true`（公開稼働中） | 承認前に旧 Pages を停止することは禁止。Phase B 実行手順 **`C-2`** で旧 `pgextwin/catalog` の Pages を停止した直後にリードバック観測して確定します。 |
