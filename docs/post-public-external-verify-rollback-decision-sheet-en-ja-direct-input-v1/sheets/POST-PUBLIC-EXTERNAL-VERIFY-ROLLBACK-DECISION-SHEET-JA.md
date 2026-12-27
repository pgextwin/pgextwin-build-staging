# 公開直後外部検証 切り戻し判断シート（JA）

- **位置づけ**: `#1507`（公開直後外部検証チェックリスト）で異常が検出された際の**切り戻し判断基準（`RB-1`〜`RB-4`）・判断者・実行手順（`RS-1`〜`RS-5`）・連絡文案（`RC-1`〜`RC-3`）**を整備した人間向け文案（JA版）。
- **非重複参照PR**: `#1507`（`c2173a5a`、公開直後外部検証チェックリスト）、`#1517`（`387fbee4`、切替日オーナー判断シート）、`#1518`（`e227148f`、上流送信日チェックリスト）、`#1499`（`a03a6acb`、`BR-1..BR-5` / `CR-1..CR-6`）、`#1493`（`5b112a0f`、`git apply -R`）。
- **進捗分子**: 切り戻し判断シート直接入力 **`0/1 → 1/1`件 ready**（実検証 **`0/1`**・Phase B **`0/2`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）。
- **セッション情報（未確定値はすべて `null` 維持）**:
  - 正式切替日: `{{CUTOVER_RELEASE_DATE}}`（`null`） ｜ GA4測定ID（SEO工程）: `{{GA_ID}}`（`null`）
  - 検証対象URL: `{{PUBLIC_CATALOG_SITE_URL}}`・`{{PUBLIC_BUILD_REPO_URL}}`・`{{PUBLIC_CATALOG_REPO_URL}}`（`null`）
  - 不合格 `#1507` 項目ID: `{{FAILING_CHECK_ID_OR_NONE}}`（`null`） ｜ 重大度判定: `{{SELECTED_SEVERITY_LEVEL}}`（`null`）

## 1. 判断者・承認権限
- **最終判断者（オーナー）**: `{{ROLLBACK_DECISION_OWNER_HANDLE}}` — リポジトリ切り戻し（`BR-1..BR-5` / `CR-1..CR-6`）発動および対外案内公開の最終承認権者。
- **外部検証担当者**: `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}` — `#1507` 異常検知時に後続を即時凍結し、判断者へエスカレーションする。

## 2. 切り戻し判断基準（`RB-1`〜`RB-4`）

### RB-1: 重大異常（即時切り戻し）（`SEV-1`）
- **発動条件**: 秘密情報・トークン・個人メール（`mailto:` 1件以上）露出、CLI `pgextwin.exe` SHA-256 不一致、署名フィード信頼検証失敗、Windows `install` E2E 破損、誤リポジトリ／誤HEAD公開。
- **必須対応**: SEO（`#1508`）・告知（`#1496`）・上流送信（`#1518`）を即時凍結し、`RS-1`〜`RS-5`（`BR-1..BR-5` / `CR-1..CR-6` / `#1493` `git apply -R`）を直ちに実行する。

### RB-2: 高影響異常（全面凍結・切り戻し／修正判断）（`SEV-2`）
- **発動条件**: GitHub Pages 404 またはビルド破損、未置換 `{{...}}` トークン露出、EN/JA・クロスリポリンク切れ、公開 build/catalog/Release 資産の匿名 HTTP 404。
- **必須対応**: 後続工程を全面凍結し、オーナーが即時切り戻し（`RS-3`）か限定修正＋`#1507` 再検証かを判断する。

### RB-3: 中影響異常（告知・SEO保留での限定修正）（`SEV-3`）
- **発動条件**: セキュリティ・署名整合・ダウンロード可否に影響しない軽微な表示崩れ等。
- **必須対応**: `#1508` SEO・`#1496` 告知・`#1518` 上流送信を保留したまま修正・再確認を行う。

### RB-4: 異常なし（切り戻し不要・後続許可）（`NONE`）
- **発動条件**: `#1507` 外部検証（サイト／README、Release／フィード、Windows 新規 install E2E）が全項目 PASS。
- **必須対応**: `{{FAILING_CHECK_ID_OR_NONE}}`・`{{SELECTED_SEVERITY_LEVEL}}` へ `NONE` を記録し、`{{ROLLBACK_SIGN_OFF}}` 完了後に W5 SEO（`#1508`）へ進む。

## 3. 切り戻し実行・確認手順（`RS-1`〜`RS-5`）

### RS-1: 後続工程（SEO・告知・上流送信）の全面凍結
- `#1508` SEO 提出、`#1496` 告知投稿、`#1518` 上流送信が一切実行されないことを即座に確認・凍結する。

### RS-2: 外部検証異常の証跡保全（機密値除外）
- 不合格となった `#1507` 項目ID（`{{FAILING_CHECK_ID_OR_NONE}}`）、匿名 HTTP ステータス、CLI 終了コードを記録する（秘密値・PAT は非保存）。

### RS-3: 承認済み切り戻し実行（`BR-1..BR-5` / `CR-1..CR-6` / `git apply -R`）
- `{{ROLLBACK_DECISION_OWNER_HANDLE}}` の承認のもと、`#1499` 手順（build 系統 `BR-1..BR-5`、catalog 系統 `CR-1..CR-6`）および文書適用済みの場合は `#1493` の `git apply -R` を実行する。

### RS-4: 匿名 readback・アーカイブ27件無傷確認
- 匿名ブラウザで可視性・Pages 停止／復元結果を確認し、アーカイブ27件が一切変更されていないことを readback 確認する。

### RS-5: 判断結果記録・オーナー最終サインオフ
- 最終判断・完了時刻・`{{ROLLBACK_SIGN_OFF}}` を記録し、原因是正完了まで再切替を行わない。

## 4. 異常・切り戻し時の連絡文案（`RC-1`〜`RC-3`）

### RC-1: 利用者向け 一時保留・メンテナンス案内
> お知らせ（`{{CUTOVER_RELEASE_DATE}}`）: `{{PUBLIC_CATALOG_SITE_URL}}` の公開直後検証にて確認事項（`{{FAILING_CHECK_ID_OR_NONE}}`）が見つかったため、整合性確認が完了するまで告知および後続更新を一時保留しています。お問い合わせは GitHub Discussions へお願いいたします（個人メールアドレスは非公開です）。

### RC-2: 利用者向け 切り戻し完了・再公開予定案内
> ご報告（`{{CUTOVER_RELEASE_DATE}}`）: パッケージおよびドキュメントの整合性保護のため、直前の公開更新を切り戻しました（判定: `{{SELECTED_SEVERITY_LEVEL}}`）。利用者側での作業は不要です。全検証の合格後、改めて GitHub Discussions にてご案内いたします。

### RC-3: 内部 オーナー緊急エスカレーション報告
> `{{ROLLBACK_DECISION_OWNER_HANDLE}}` 宛（報告者: `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}`）: 公開直後外部検証（`#1507`）にて `{{FAILING_CHECK_ID_OR_NONE}}`（仮判定: `{{SELECTED_SEVERITY_LEVEL}}`）を検知しました（対象: `{{PUBLIC_CATALOG_SITE_URL}}` / `{{PUBLIC_BUILD_REPO_URL}}` / `{{PUBLIC_CATALOG_REPO_URL}}`）。後続の SEO・告知・上流送信は凍結済みのため、切り戻し要否（`RS-3`）のご判断をお願いいたします。

## 5. 本シート内の未確定 `null` トークン一覧（10件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{CUTOVER_RELEASE_DATE}}` | `null` | 確定した正式切替日（YYYY-MM-DD）。 |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | 検証対象の公開カタログWebサイト実URL。 |
| `{{PUBLIC_BUILD_REPO_URL}}` | `null` | 検証対象の公開 build リポジトリ実URL。 |
| `{{PUBLIC_CATALOG_REPO_URL}}` | `null` | 検証対象の公開 catalog リポジトリ実URL。 |
| `{{GA_ID}}` | `null` | W5 SEO 工程で発行する GA4 測定ID（SEOまで null 維持）。 |
| `{{FAILING_CHECK_ID_OR_NONE}}` | `null` | #1507 外部検証で不合格となった項目ID（正常時は NONE）。 |
| `{{SELECTED_SEVERITY_LEVEL}}` | `null` | オーナー判定の重大度区分（SEV-1 / SEV-2 / SEV-3 / NONE）。 |
| `{{ROLLBACK_DECISION_OWNER_HANDLE}}` | `null` | 切り戻し発動・案内公開の承認権限を持つオーナーハンドル。 |
| `{{EXTERNAL_VERIFY_OPERATOR_HANDLE}}` | `null` | #1507 外部検証を実行した担当者ハンドル。 |
| `{{ROLLBACK_SIGN_OFF}}` | `null` | RS-1〜RS-5 完了後のオーナー最終サインオフと UTC 時刻。 |
