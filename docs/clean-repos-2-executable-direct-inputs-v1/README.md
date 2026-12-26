# clean新リポジトリ2件（最終 `build` / `catalog`）実行可能直接入力パック（ready `0/2 → 2/2`・実ID `0/2` 維持）

オーナー最終確認後に Muse がそのまま実行できるよう、最終クリーン作成対象 2 件（`pgextwin/build`・`pgextwin/catalog`）のリポジトリ設定・保護・Actions権限・Pages・Topics・初期ファイル構成・持込／非持込境界・未実行コマンド列・実行後検証手順を機械可読 JSON（`clean-repos-2-executable-direct-inputs.json`）と要約で確定したパックです。

- **分子**: 実行可能直接入力 ready **`0/2 → 2/2`（+2件）** ／ clean 実ID **`0/2`** 維持（リポジトリ作成・改名・可視性変更・削除は一切未実行）
- **重複確認**: `#605`（`e8909a6a3a`）・`#607`（`9707c4fc6d`）・`#816`（`7df18996fb`）・`#840`（`71b1a8e69b`）を確認済み。既存 PR は概念チェックリスト／オーナー確認票のみであり、実行可能な設定ペイロード・持込境界・未実行 `gh` コマンド列・実行後検証手順は非重複の純差分（+2件）。
- **ライブ確認済み前提（2026-12-26 JST・読取専用API）**:
  - 旧 `pgextwin/build`: ID `1405931353` / `main=a58cd085a5cce82def87c232a51aadd900b5d687`
  - 旧 `pgextwin/catalog`: ID `1405939279` / `main=69cebbe314d2f0ae44406d215c6184c30ded020b`
  - 候補名 4 件（`build-clean-candidate`・`catalog-clean-candidate`・`build-dev`・`catalog-dev`）: 認証済み org API でいずれも `HTTP 404` を確認済み（実行直前に再確認）。

## 1. 2件の確定設定一覧

| 項目 | `CLEAN-REPO-01-BUILD` | `CLEAN-REPO-02-CATALOG` |
|---|---|---|
| 一時 Private 作成名 | `pgextwin/build-clean-candidate` | `pgextwin/catalog-clean-candidate` |
| 最終 Public 名 | `pgextwin/build` | `pgextwin/catalog` |
| 旧系保全名（非公開） | `pgextwin/build-dev`（旧ID `1405931353`） | `pgextwin/catalog-dev`（旧ID `1405939279`） |
| 可視性遷移 | `private` 作成 → 最終確認後 `public` | `private` 作成 → 最終確認後 `public` |
| 初期ブランチ / auto_init | `main` / `false`（空作成・クリーン単一初期コミット） | `main` / `false`（空作成・クリーン単一初期コミット） |
| 必須ステータスチェック | `strict: true` / `["resolver"]` | `strict: true` / `["validate"]` |
| main保護 | `enforce_admins: true`, force-push/delete 禁止, PR review必須（`dismiss_stale: false`） | `enforce_admins: true`, force-push/delete 禁止, PR review必須（`dismiss_stale: true`） |
| Actions権限 | 初期 `enabled: false` → 監査後 `enabled: true`, `sha_pinning_required: true`, `default_workflow_permissions: "read"` | 初期 `enabled: false` → 監査後 `enabled: true`, `sha_pinning_required: true`, `default_workflow_permissions: "read"` |
| GitHub Pages | 無効（`has_pages: false`） | 最終改名・Public化後に有効化（`build_type: "workflow"`, `https_enforced: true`, `https://pgextwin.github.io/catalog/`） |
| Topics | `msvc`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64` | `cli`, `pgextwin`, `postgresql`, `postgresql-extensions`, `windows`, `windows-x64` |
| 必須ルートファイル | `README.md`, `README_ja.md`, `LICENSE`（PostgreSQL License）, `THIRD-PARTY-NOTICES.md`, `.gitattributes` | `README.md`, `README_ja.md`, `LICENSE`（PostgreSQL License）, `THIRD-PARTY-NOTICES.md`, `.gitattributes`, `.gitignore`, `global.json` |

## 2. 移行元からの持込／非持込境界

- **持ち込むもの**: オーナー承認済みスコープ（A/B）の最終クリーンソース・レシピ、`LICENSE`・`THIRD-PARTY-NOTICES.md`・上流帰属情報（Q3C GPL対応ソース契約を含む）、新リポ数値IDへ再結合済みの CLI 1.0／registry-v1／監査済み本番ワークフロー。
- **持ち込まないもの**: `pgextwin-build-staging`（`1504524330`）・`pgextwin-catalog-staging`（`1504524633`）の Git コミット履歴・ドラフトPR・`docs/*-v1/`・`fleet-rehearsal.yml`、旧 `build`/`catalog` の履歴・タグ・旧Release・Issues・PR・`issue311` rulesets、`private-prep` の秘密情報・診断ログ、旧数値IDハードコード参照。

## 3. 未実行コマンド列と実行後検証（要約）

全コマンド列および API JSON ペイロードは `clean-repos-2-executable-direct-inputs.json` の `unexecutedCommands`（`executed: false`）に定義済みです。

1. **Phase 1（空の Private リポ作成）**: `404` 再確認後、`gh repo create pgextwin/{build,catalog}-clean-candidate --private ... --disable-wiki`
2. **Phase 2（Private 初期設定）**: Topics 設定、`actions/permissions` を `enabled=false, sha_pinning_required=true` に固定、`has_wiki=false, has_projects=false, has_discussions=false` 設定
3. **Phase 3（オーナー最終確認後のみ切替）**: `build-dev`/`catalog-dev` `404` 再確認 → 旧 2 件を `-dev` 改名・Private 化 → 新 2 件を正式名改名・Public 化
4. **Phase 4（Public 保護・Actions・Pages）**: Actions 有効化（`sha_pinning_required=true`, `default_workflow_permissions=read`）、`main` branch protection（`resolver` / `validate`）適用、`catalog` のみ Pages（`build_type=workflow`, `https_enforced=true`）設定
5. **Phase 5（実行後検証）**: `gh api` で新数値 ID を取得し、`new_id != old_id && new_id != staging_id`、旧 `-dev` が旧 ID 維持＆Private、新 2 件が Public・`main`・Topics・保護・Actions・Pages 全項目一致であることを照合

## 4. 実行前に残るオーナー判断待ち項目（JSON内 `null` 維持）

- `actualNewRepoId` / `actualNewNodeId` / `actualInitialCleanCommitSha`（実行後のみ確定、`null`）
- `OWNER-CONFIRM-01`: 最終採用範囲（A: 全成立枠一括 / B: 立証済み限定 / C: 延期）
- `OWNER-CONFIRM-02`: 作成・旧2件の `-dev` 改名＆非公開化・新2件の正式名改名＆Public化の実行直前最終承認
- `OWNER-CONFIRM-03`: 切替実施日時（JST）およびロールバック担当者
- `OWNER-CONFIRM-04`（任意確認）: `build` 説明文の拡張件数表記および `can_approve_pull_request_reviews`（既定 `false` vs 旧設定 `true`）
