# G1 一括判断16件 統合オーナー提示パック（1枚・日本語）

**ステータス: オーナー提示パック作成のみ（G1一括判断16件提示パック `0/1 → 1/1`・実G1 `0/1` 維持・矛盾修正累計 `8件` 維持）**
※既存PR `#1623`（`9ad13873`: 未供給17項目の切り分けガイド）および `#1626`（`33f5c5a1`: プランナー結合コード）には、16件それぞれの**「選択肢・推奨・影響」**および **2026-12-28 10:14 JST 正本順・矛盾修正第1〜8件反映後の最新状態**を1枚で一括承認できる判断シートが含まれていなかったため、本PRで統合提示パックとして作成しました。正式収録・公開・署名・マージ・リポジトリ操作・上流送信・SEO実施・外部登録・課金は一切行っていません。

---

## 1. 2026-12-28 10:14 JST 正本順と未供給17件の内訳

- **承認前の残工程（1工程のみ）**: **G1 exact target 最終確認 `0/1`**（未供給入力 `17件` = **一括判断 `16件`** ＋ **実行時観測 `1件`** ＋ **事前実測可能 `0件`**）
- **一括承認後の実行順（正本順・実分子はすべて維持）**:
  1. `Phase B 実切替 0/2`（`#1574`/`#1639`）
  2. `registry/current.json 真正生成 0/1`（`#1632`）
  3. `真正署名feed・実asset 0/1`（`#1633`）
  4. `CLI本番動作 0/6`（`#1634`）
  5. `公開ドキュメント候補適用 60/68文書・74/84配置` → `clean本適用 0/68文書・0/84配置`（`#1636`/`#1641`・`#1614`）
  6. `非収録実表示 8/29・実切替 0/21`（`#1637`/`#1648`・`#1625`）
  7. `公開直後 外部検証 0/1`（`#1629`/`#1642`）
  8. `SEO外部施策 0/6`（`#1627`/`#1645`）＋ Wave B `privacy` EN/JA 反映（`68/68・84/84`）
  9. `上流連絡 承認 0/79` → `上流実送信 0/79`（`#1418`/`#1643`）

---

## 2. 一括判断16件（内容・選択肢・推奨・影響）

### A-1. 新 `pgextwin/build`（`build-clean-candidate` 切替後）の目標設定（7件）

| # | 項目キー | 内容 | 選択肢 | 推奨 | 影響 |
|---:|---|---|---|---|---|
| 1 | `clean_build.homepage` | リポジトリAbout欄のホームページURL | (A) `https://pgextwin.github.io/catalog/`（現行踏襲） / (B) 空欄（`null`） | **(A)** | 利用者・検索流入を公式カタログPagesへ直接誘導できる |
| 2 | `clean_build.topics` | 検索・分類用GitHubトピック | (A) 現行6件（`msvc`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64`） / (B) 空（`[]`） | **(A)** | GitHub検索の発見性を維持し、切替前後の可視性低下を防ぐ |
| 3 | `clean_build.has_wiki` | GitHub Wiki機能の有効／無効 | (A) `false`（無効・clean候補維持） / (B) `true`（現行踏襲） | **(A)** | 公式ドキュメントをリポジトリ内Markdownへ一本化し、古いWiki分散を防ぐ |
| 4 | `clean_build.has_discussions` | GitHub Discussionsの有効／無効 | (A) `false`（現行どおり無効） / (B) `true`（有効化） | **(A)** | 問い合わせ窓口をIssues/SUPPORT導線へ集約し、運用負荷増を防ぐ |
| 5 | `clean_build.actions_policy` | Actions有効化とSHAピン留め方針 | (A) `enabled=true`, `allowedActions=all`, `shaPinningRequired=true`（現行踏襲） / (B) 独自制限 | **(A)** | ビルド・検証ワークフローの継続稼働とサプライチェーン安全性を両立 |
| 6 | `clean_build.workflow_permissions` | `GITHUB_TOKEN` デフォルト権限 | (A) 最小権限（`read` デフォルト・必要ジョブのみ明示） / (B) `write` デフォルト | **(A)** | 誤書き込み・権限昇格リスクを最小化（OIDC/Releaseのみジョブ単位明示） |
| 7 | `clean_build.main_protection` | `main` ブランチ保護ルール | (A) 保護有効化（必須チェック・フォースプッシュ禁止・現行踏襲） / (B) 未保護維持 | **(A)** | 切替直後の誤push・履歴破壊を防止し、公開ビルド基盤の整合性を担保 |

### A-2. 新 `pgextwin/catalog`（`catalog-clean-candidate` 切替後）の目標設定（7件）

| # | 項目キー | 内容 | 選択肢 | 推奨 | 影響 |
|---:|---|---|---|---|---|
| 8 | `clean_catalog.homepage` | リポジトリAbout欄のホームページURL | (A) `https://pgextwin.github.io/catalog/`（現行踏襲） / (B) 空欄（`null`） | **(A)** | カタログリポジトリ訪問者を公開Webサイトへ迷わず誘導できる |
| 9 | `clean_catalog.topics` | 検索・分類用GitHubトピック | (A) 現行6件（`cli`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64`） / (B) 空（`[]`） | **(A)** | `cli` を含む検索発見性を維持し、SEO・利用者の到達性を保つ |
| 10 | `clean_catalog.has_wiki` | GitHub Wiki機能の有効／無効 | (A) `false`（無効・clean候補維持） / (B) `true`（現行踏襲） | **(A)** | 公開ドキュメント68文書・84配置と二重管理になるのを防ぐ |
| 11 | `clean_catalog.pages` | GitHub Pagesの有効化タイミング | (A) 手順 `C-4` で有効化（旧Pages停止観測後） / (B) 無効維持 | **(A)** | `https://pgextwin.github.io/catalog/` の重複衝突を避けつつ公開サイトを切り替える |
| 12 | `clean_catalog.actions_policy` | Actions有効化とSHAピン留め方針 | (A) `enabled=true`, `allowedActions=all`, `shaPinningRequired=true`（現行踏襲） / (B) 独自制限 | **(A)** | Pages配備・Sigstore署名feedワークフローの安全な本番稼働を維持 |
| 13 | `clean_catalog.workflow_permissions` | `GITHUB_TOKEN` デフォルト権限 | (A) 最小権限（`read` デフォルト・必要ジョブのみ明示） / (B) `write` デフォルト | **(A)** | 署名feed生成・Pages配備以外の不要な書き込み権限を遮断 |
| 14 | `clean_catalog.main_protection` | `main` ブランチ保護ルール | (A) 保護有効化（必須チェック・フォースプッシュ禁止・現行踏襲） / (B) 未保護維持 | **(A)** | `registry/current.json`・公開ドキュメント・署名feed基盤の破壊を防止 |

### A-3. 旧リポジトリ退避後（`pgextwin/build-dev`・`pgextwin/catalog-dev`）の目標設定（2件）

| # | 項目キー | 内容 | 選択肢 | 推奨 | 影響 |
|---:|---|---|---|---|---|
| 15 | `legacy_build.actions_policy` | 退避先 `build-dev`（Private）のActions稼働方針 | (A) `enabled=false`（Actions無効化） / (B) `enabled=true`（有効維持） | **(A)** | 退避済み旧リポジトリからの誤トリガ・不要課金・旧アセット誤公開を完全防止 |
| 16 | `legacy_catalog.actions_policy` | 退避先 `catalog-dev`（Private）のActions稼働方針 | (A) `enabled=false`（Actions無効化） / (B) `enabled=true`（有効維持） | **(A)** | 退避済み旧カタログからの誤Pages配備・誤署名ワークフロー発火を完全防止 |

---

## 3. 一括判断に含めない項目（実行時観測1件・事前実測可能0件）

- **実行時観測 `1件`（一括判断の対象外）**: `#17` **`legacy_catalog.existing_pages_stop_observed`**
  - 現行 `pgextwin/catalog` の Pages は現在公開稼働中（`observedEnabled=true`）であり、承認前に停止することは禁止されています。Phase B 実行手順 **`C-2`** で旧 Pages を停止した直後のリードバック観測でのみ確定します。
- **事前実測可能 `0件`**: 現行4リポジトリの実測は `#1620`（admin 4/4）・`#1622`（Actions 4/4・Pages 2/2・移行先名空き 2/2）ですべて完了済みです。

---

## 4. オーナー一括判断チェック（このまま承認可能）

- [ ] **推奨案で16件を一括承認する**: 上記 `#1`〜`#16` をすべて推奨 **(A)** で確定し、`#17`（`C-2` 実行時観測）は Phase B 実行時に自動観測することを確認する。
- [ ] **一部項目のみ個別変更して承認する**: 変更したい番号（`#1`〜`#16`）と選択値（例: `#3=(B)`）のみ記入する。

---

## 5. 根拠・参照PR（重複なし）

- **G1最終統合・未供給17件切り分け・結合**: `#1630`/`#1647`（G1最終統合）、`#1616`（exact target 31件）、`#1620`（admin 4/4）、`#1622`（Actions/Pages/空き確認）、`#1623`（17件切り分けガイド）、`#1626`（プランナー結合）
- **矛盾修正済み全提示パック鎖（第1〜8件反映済み）**: `#1574`/`#1639`、`#1632`、`#1633`、`#1634`/`#1649`、`#1636`/`#1641`、`#1637`/`#1648`、`#1629`/`#1642`、`#1627`/`#1645`、`#1418`/`#1643`
