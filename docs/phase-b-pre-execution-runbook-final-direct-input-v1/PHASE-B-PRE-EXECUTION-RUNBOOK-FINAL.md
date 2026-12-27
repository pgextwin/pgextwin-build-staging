# clean切替 Phase B 実行直前 Runbook（最終版）

- **位置づけ**: Phase B 実行直前 runbook 最終版 直接入力 **`0/1 → 1/1`件 ready**（Phase B 実切替は **`0/2` リポ維持**）
- **基準・非重複参照**:
  - `#1417`（Phase B 実行直接入力パック v2、`475ae9f9`）の `B-1`〜`B-7` / `C-1`〜`C-8` / `BR-1`〜`BR-5` / `CR-1`〜`CR-6` を作り直さず参照統合
  - `#1495`（切替前点検 人間向け統合チェックリスト＋`null`台帳）、`#1497`（G1 exact target 最終確認 提示パック最終更新版）、`#1493`（68文書・84配置統合束）、`#1494`（公開直後外部検証 直接入力束）、`#1496`（正式公開後の告知文案 直接入力束）
- **ガバナンス・非追加宣言**: 新しい正式ゲート・分母・条件は追加していません。placeholder判断12種（2026-12-27 20:58 JST 決定済み）は再質問しません。未実測のID・HEAD・URL・日付・GA測定ID等は確定値として書かず、すべて `null` 維持とします。

---

## 0. G1承認後・実行直前の共通前提（着手中止ガード）

1. **G1オーナー最終確認（`#1497`）** および **切替前点検5内訳（`#1495`、管理者5項目 read-only 含む）** がすべて PASS していること。
2. **アーカイブ27件** が改名・非公開化・公開化・削除の対象外として保護されていること（実行直前に一覧再確認）。
3. **未実測のID・HEAD・visibility・設定値** は過去スナップショットをそのまま確定値扱いせず、必ずオーナー権限で**実行直前に再実測**して記録すること。

---

## 1. build 系統 実行直前 Runbook（`BUILD_LINE`）

### 1-1. 実行直前 再実測（exact target）
- 旧 `pgextwin/build` および clean候補 `pgextwin/build-clean-candidate` の最新 `repository_id`・`HEAD` SHA・`visibility`・`branch protection`・Actions権限を再実測記録する。

### 1-2. 改名・非公開化・Public化・設定確認の順序（`B-1`〜`B-7`）
1. **B-1**: 切替直前スナップショット（両リポID・HEAD・保護・Actions権限）を非公開ログへ記録。
2. **B-2**: 旧 `pgextwin/build` の不要Actions実行停止を確認のうえ、`pgextwin/build-dev` へ改名し **private化**。
3. **B-3**: `pgextwin/build-clean-candidate` を `pgextwin/build` へ改名し、**public状態** を確認。
4. **B-4**: `pgextwin/build` の `main` branch protection・required checks・Actions 最小権限を設定・確認（Pages未使用 `hasPages=false` 維持）。
5. **B-5**: 決定済み方針に従い **GitHub Private Vulnerability Reporting** を有効化（個人メール非公開、`{{SECURITY_ADVISORY_URL}}` 実URL確認）。
6. **B-6**: 確定した公開URL・切替日等を記録し、W2 68文書統合束（`#1493`）の最終確認へ連携。
7. **B-7**: 下記「実行後 readback」を全件確認し、PASS 後に catalog 系統へ進む。

### 1-3. 失敗時停止条件・切り戻し（`BR-1`〜`BR-5`）
- **即時停止条件**: 実行直前再実測での予期しない HEAD 変更・ID不一致・機密/個人メール混入、または改名・非公開化・Public化・保護設定のエラー発生時。
- **切り戻し**:
  - `BR-1`: 異常時刻・影響範囲を記録し、catalog系統および後続工程を即時凍結。
  - `BR-2`: 新 `pgextwin/build` を private 化または `pgextwin/build-clean-candidate` へ名称復元。
  - `BR-3`: 旧 `pgextwin/build-dev` をオーナー指示に従い復元または非公開維持。
  - `BR-4`: ドキュメント適用済みの場合は `#1493` の `git apply -R` で原状復帰。
  - `BR-5`: 切り戻し後の両リポID・HEAD・visibility およびアーカイブ27件無傷を readback 確認。

### 1-4. 実行後 readback（build 系統）
- 匿名（未ログイン）で `https://github.com/pgextwin/build` が HTTP 200、旧 `pgextwin/build-dev` が匿名 404（private）。
- `main` branch protection=true、Actions最小権限、Private Vulnerability Reporting 有効。

---

## 2. catalog 系統 実行直前 Runbook（`CATALOG_LINE`）

### 2-1. 実行直前 再実測（exact target）
- 旧 `pgextwin/catalog` および clean候補 `pgextwin/catalog-clean-candidate` の最新 `repository_id`・`HEAD` SHA・`visibility`・Pages配信ソース・branch protection・Actions権限を再実測記録する。

### 2-2. 改名・非公開化・Public化・設定確認の順序（`C-1`〜`C-8`）
1. **C-1**: 切替直前スナップショット（両リポID・HEAD・Pages・Actions・保護設定）を記録。
2. **C-2**: 旧 `pgextwin/catalog` の GitHub Pages 配信を停止し、`pgextwin/catalog-dev` へ改名して **private化**。
3. **C-3**: `pgextwin/catalog-clean-candidate` を `pgextwin/catalog` へ改名し、**public化**。
4. **C-4**: `pgextwin/catalog` の **GitHub Pages** 配信ソースを設定し、`https://pgextwin.github.io/catalog/` の配信開始を確認。
5. **C-5**: `pgextwin/catalog` の `main` **branch protection**・required checks・**Actions** 最小権限を設定・確認。
6. **C-6**: 決定済み方針に従い **GitHub Discussions** および **Private Vulnerability Reporting** を有効化（`{{DISCUSSIONS_URL}}`・`{{SECURITY_ADVISORY_URL}}` 実URL確認）。
7. **C-7**: 非収録29件ページ（`#1468` / `#1474`）および公開ドキュメント68文書（`#1493` / `#1466`）の反映状態を確認。
8. **C-8**: 下記「実行後 readback」を完了し、**公開直後外部検証（`#1494`）** へ引き継ぐ。

### 2-3. 失敗時停止条件・切り戻し（`CR-1`〜`CR-6`）
- **即時停止条件**: Pages 配信衝突・404継続・機密/個人メール/未置換 `{{...}}` トークン露出・branch protection 適用失敗が1件でも発生した場合、後続（`#1494` 外部検証、`#1419` SEO、`#1496` 告知、上流連絡）を全面凍結。
- **切り戻し**:
  - `CR-1`: 異常時刻・影響範囲を記録し後続全面凍結。
  - `CR-2`: 新 `pgextwin/catalog` の GitHub Pages を停止し、private 化または `pgextwin/catalog-clean-candidate` へ名称復元。
  - `CR-3`: 旧 `pgextwin/catalog-dev` をオーナー判断に従い復元または非公開維持。
  - `CR-4`: ドキュメントパッチ適用済みの場合は `#1493` の `git apply -R` で原状復帰。
  - `CR-5`: 有効化した Discussions / Private Vulnerability Reporting 等の設定状態を記録・必要に応じ戻す。
  - `CR-6`: 切り戻し後の両リポID・HEAD・visibility・Pages状態およびアーカイブ27件無傷を readback 確認。

### 2-4. 実行後 readback（catalog 系統）
- 匿名（未ログイン）で `https://github.com/pgextwin/catalog` および `https://pgextwin.github.io/catalog/` が HTTP 200、旧 `pgextwin/catalog-dev` が匿名 404（private）。
- Pages / Actions / branch protection / Discussions / Private Vulnerability Reporting がすべて意図通り有効であり、`#1494` 公開直後外部検証へ進める状態であること。

---

## 3. 維持 `null` トークン一覧（捏造なし・すべて `UNINJECTED_NULL`）

- **文書トークン（18種、`#1493`・`#1495`・`#1497` 完全一致）**:
  `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_VERSION}}`, `{{DISCUSSIONS_URL}}`, `{{EFFECTIVE_DATE}}`, `{{EXIT_CODE_SPEC_URL}}`, `{{GA_ID}}`, `{{JSON_SCHEMA_URL}}`, `{{PUBLISHED_COMBINATION_COUNT}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{REVIEW_DATE}}`, `{{SECURITY_ADVISORY_URL}}`, `{{SIGNED_CATALOG_SHA256}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`
- **管理者 read-only 実測待ち項目（5項目、`#1472`・`#1495` 由来）**:
  `liveSecretPresenceOrNames`, `liveVariablePresenceOrNames`, `liveWebhookOrEnvironmentSettingReadback`, `liveOrgAppAssignmentMembership`, `currentRuleBypassActors`
