# clean切替 Phase B リポ別実行チェックリスト・切り戻し手順・`phase_b_endpoints` 確定対応表

実測日: `2026-12-27`（すべて読み取り専用APIで実測。secret/variable は**名前のみ**取得し、値は一切取得・記載していない）。

## 1. 4リポジトリ実測スナップショット（2026-12-27）

| リポジトリ | ID | 可視性 | 既定ブランチ / HEAD | Pages | Actions | ブランチ保護 / Rulesets | Secret名（値なし） | Variable名（値なし） | Webhooks / Environments |
|---|---:|---|---|---|---|---|---|---|---|
| `pgextwin/build`（旧） | `1405931353` | `public` | `main` / `854efcd52d2b` | なし（404） | 有効（`all`, SHAピン必須） | 保護あり（`resolver`, `enforce_admins=true`, PR必須）／Rulesets 2件（`issue311-state-actor`, `issue311-state-integrity`） | `CENTRAL_PUBLISHER_ISSUER_READ_TOKEN` | `CENTRAL_PUBLISHER_K3_ISSUANCE_POLICY`, `PGEXTWIN_FLEET_CANDIDATE_APP_CLIENT_ID` | Webhooks 0件／Env 5件（`external-direct-provider-publisher`, `fleet-candidate-writer`, `issue311-prepare-coordinator`, `issue311-state-writer`, `publisher`） |
| `pgextwin/catalog`（旧） | `1405939279` | `public` | `main` / `69cebbe314d2` | **有効**（`https://pgextwin.github.io/catalog/`, `workflow`, HTTPS強制） | 有効（`all`, SHAピン必須） | 保護あり（`validate`, `enforce_admins=true`, PR必須）／Rulesets 0件 | `PGEXTWIN_CATALOG_PROPOSER_APP_PRIVATE_KEY` | `PGEXTWIN_CATALOG_AUTOMERGE_ENABLED`, `PGEXTWIN_CATALOG_PROPOSER_APP_CLIENT_ID`, `PGEXTWIN_CATALOG_PROPOSER_ENABLED` | Webhooks 0件／Env 2件（`cli-external-get-publisher`, `github-pages`） |
| `pgextwin/build-clean-candidate`（新） | `1512723678` | `public` | `main` / `7c0402135dfc` | なし（404） | 有効（`all`, SHAピン必須） | **未設定（404）**／Rulesets 0件 | `Q3C_FRAME_BASE64`, `Q3C_FRAME_SHA256`, `Q3C_LOCK_BASE64`, `Q3C_LOCK_SHA256` | なし（0件） | Webhooks 0件／Env 0件 |
| `pgextwin/catalog-clean-candidate`（新） | `1512723737` | `private` | `main` / `0d3ccb8b4a25` | **未設定（404）** | **無効（`enabled=false`, SHAピン未設定）** | **未設定（private 403）**／Rulesets 403 | なし（0件） | なし（0件） | Webhooks 0件／Env 0件 |

- **改名衝突確認**: `pgextwin/build-dev`（未存在 404）・`pgextwin/catalog-dev`（未存在 404）で衝突なし。
- **Org GitHub Apps 連携（10件・すべて `repository_selection: "selected"`）**: `chatgpt-codex-connector`, `pgextwin-catalog-proposer`, `pgextwin-classic-protection-audit`, `pgextwin-publisher`, `pgextwin-state-writer`, `pgextwin-issue311-prepare-coord`, `pgextwin-external-direct-publisher`, `meta-muse-ai`, `pgextwin-fleet-candidate`, `google-ai-studio`。App連携はリポジトリID単位のため、改名後に自動移行されない点に注意。

## 2. Build リポジトリ切替チェックリスト（`1405931353` → `build-dev` / `1512723678` → `build`）

### 実行手順（G1オーナー最終確認後に順守）
- [ ] **`B-1` 事前確認**: G1オーナー最終承認、4リポID・HEAD一致、実行中ワークフローなし、`pgextwin/build-dev` が HTTP 404 であることを確認。
- [ ] **`B-2` 旧リポ改名**: `pgextwin/build`（ID `1405931353`）を `pgextwin/build-dev` へ改名。事後確認: `repos/pgextwin/build-dev` が ID `1405931353` を返す。
- [ ] **`B-3` 旧リポ非公開化**: `pgextwin/build-dev`（ID `1405931353`）を `public` → `private` に変更（旧リポへの公開リダイレクトを遮断）。事後確認: `visibility=private`、未認証で `pgextwin/build` が `build-dev` へ転送されないこと。
- [ ] **`B-4` clean候補改名**: `pgextwin/build-clean-candidate`（ID `1512723678`、`public` 維持）を `pgextwin/build` へ改名。事後確認: `repos/pgextwin/build` が ID `1512723678`・`public`・`main` を返す。
- [ ] **`B-5` 保護・Actions引き継ぎ**: 新 `pgextwin/build`（ID `1512723678`）に `main` ブランチ保護（必須チェック、`enforce_admins=true`、PRレビュー必須）を設定し、Actions `enabled=true`・`sha_pinning_required=true` を確認。
- [ ] **`B-6` Secret名・App連携の棚卸し**: 新 `pgextwin/build` の一時シークレット名（`Q3C_*` 4件）を棚卸し、オーナー承認済み Secret/Variable/Environment のみ配置。Org App 10件の選択リポジトリを見直し、不要な `build-dev` を外して必要最小限を ID `1512723678` へ付与。
- [ ] **`B-7` 事後確認**: `https://github.com/pgextwin/build` が ID `1512723678`（`public`）、`pgextwin/build-dev` が ID `1405931353`（`private`）であることを最終確認。

### Build 切り戻し手順（障害発生時）
- [ ] **`BR-1`**: 新 `pgextwin/build`（ID `1512723678`）を `pgextwin/build-clean-candidate` へ戻す。
- [ ] **`BR-2`**: `pgextwin/build-dev`（ID `1405931353`）を `private` → `public` に戻す。
- [ ] **`BR-3`**: `pgextwin/build-dev`（ID `1405931353`）を `pgextwin/build` へ改名復帰。
- [ ] **`BR-4`**: ID `1405931353` の `main` ブランチ保護（`resolver`, `enforce_admins=true`）、Rulesets 2件、Actions、Org App 連携の健全性を確認。
- [ ] **`BR-5`**: `https://github.com/pgextwin/build` が ID `1405931353`（HEAD `854efcd52d2b`）を返すことを確認。

## 3. Catalog リポジトリ切替チェックリスト（`1405939279` → `catalog-dev` / `1512723737` → `catalog`）

### 実行手順（G1オーナー最終確認後に順守）
- [ ] **`C-1` 事前確認**: G1オーナー最終承認、旧 `catalog`（ID `1405939279`、Pages `workflow`/HTTPS）と新 `catalog-clean-candidate`（ID `1512723737`）のHEAD確認、`pgextwin/catalog-dev` が HTTP 404 であることを確認。
- [ ] **`C-2` 旧リポ Pages停止・改名・非公開化**: 旧 `pgextwin/catalog`（ID `1405939279`）の GitHub Pages を無効化し、`pgextwin/catalog-dev` へ改名、`public` → `private` へ変更。事後確認: `catalog-dev` が `private`・Pages無効、`pgextwin/catalog` 名が空いていること。
- [ ] **`C-3` clean候補 Public化・改名**: `pgextwin/catalog-clean-candidate`（ID `1512723737`）を `private` → `public` へ変更し、`pgextwin/catalog` へ改名。事後確認: `repos/pgextwin/catalog` が ID `1512723737`・`public`・`main` を返す。
- [ ] **`C-4` Actions有効化・ブランチ保護設定**: 新 `pgextwin/catalog`（ID `1512723737`）で Actions を有効化（`enabled=true`, `sha_pinning_required=true`）し、Public化で解放された `main` ブランチ保護（必須チェック、`enforce_admins=true`、PRレビュー必須）を設定。
- [ ] **`C-5` GitHub Pages設定・App連携引き継ぎ**: 新 `pgextwin/catalog` に GitHub Pages（`build_type=workflow`, `https_enforced=true`）と `github-pages` Environment を設定し、Org App 選択リポジトリを見直す（Webhooks は承認なき限り0件維持）。
- [ ] **`C-6` 初回 Pages・署名済み Feed v1 デプロイ**: オーナー承認済みの Pages デプロイを実行し、clean サイト・署名済み feed v1・JSON Schema・CLI終了コード仕様を公開。
- [ ] **`C-7` エンドポイント・リダイレクト検証**: `https://pgextwin.github.io/catalog/` および `https://pgextwin.github.io/` からのリダイレクト、各公開エンドポイントの HTTPS HTTP 200 を実測確認し、確定した実測URLを `phase_b_endpoints` へ記録。
- [ ] **`C-8` 事後確認**: Build（`1512723678`）・Catalog（`1512723737`）双方で Phase B 2/2 完了を最終確認。

### Catalog 切り戻し手順（障害発生時）
- [ ] **`CR-1`**: 新 `pgextwin/catalog`（ID `1512723737`）の GitHub Pages を無効化。
- [ ] **`CR-2`**: 新 `pgextwin/catalog`（ID `1512723737`）を `pgextwin/catalog-clean-candidate` へ戻し、`private` へ復帰。
- [ ] **`CR-3`**: `pgextwin/catalog-dev`（ID `1405939279`）を `private` → `public` へ戻し、`pgextwin/catalog` へ改名復帰。
- [ ] **`CR-4`**: 旧 `pgextwin/catalog`（ID `1405939279`）の GitHub Pages（`build_type=workflow`, `https_enforced=true`）を再有効化し、`https://pgextwin.github.io/catalog/` の配信を復旧。
- [ ] **`CR-5`**: ID `1405939279` の `main` ブランチ保護（`validate`, `enforce_admins=true`）、Actions、`github-pages` Environment、Org App 連携を確認。
- [ ] **`CR-6`**: `https://github.com/pgextwin/catalog`（ID `1405939279`, HEAD `69cebbe314d2`）と `https://pgextwin.github.io/catalog/` の HTTP 200 を確認。

## 4. `#1416` `phase_b_endpoints` 3トークン 確定条件対応表（推測確定なし）

現在値はすべて **`null`（未確定）** を維持する。以下の Phase B 手順完了・実測 HTTP 200 確認をもって初めて値を確定する。

| トークン | 現在値（JSON） | 確定完了ステップ | 対象文書（`#1416` 準拠） | 確定条件・確定後の値ルール（推測禁止） |
|---|---|---|---|---|
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null` | `C-6`, `C-7` | `reference-catalog-feed-en`, `reference-catalog-feed-ja` | `C-6` で新 `pgextwin/catalog`（ID `1512723737`）Pages 上に署名済み `pgextwin.catalog.feed/v1` を公開し、`C-7` で実測 HTTPS HTTP 200＋署名検証に合格した正規URLを確定値とする。 |
| `{{JSON_SCHEMA_URL}}` | `null` | `C-3`, `C-6`, `C-7` | `api-json-automation-en`, `api-json-automation-ja` | `C-3` で ID `1512723737` を `pgextwin/catalog` としてPublic化し、`C-6`/`C-7` でオーナー選定の正規URL（公開Pagesまたは公開リポ `tools/registry-v1/schema/` 配下）の HTTPS HTTP 200 を実測確認した値を確定値とする。 |
| `{{EXIT_CODE_SPEC_URL}}` | `null` | `C-6`, `C-7` | `api-json-automation-en`, `api-json-automation-ja` | `C-6` で新 `pgextwin/catalog` Pages 上に CLI 1.0 終了コード仕様ページを公開し、`C-7` で実測 HTTPS HTTP 200 を確認した正規URLを確定値とする。 |
