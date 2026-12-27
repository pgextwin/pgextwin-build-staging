# 公開直後外部検証 直接入力束（運用手順・合否基準・証跡・中止条件）

- **位置づけ**: 公開直後外部検証 直接入力 **`0/1 → 1/1`件 ready**（実検証は **`0/1` 維持**）
- **対象3内訳**:
  1. **未ログインでの site／README 確認**（`UNAUTH_SITE_AND_README`）
  2. **Release／feed 確認**（`RELEASE_AND_SIGNED_FEED`）
  3. **Windows 新規 install E2E 確認**（`WINDOWS_FRESH_INSTALL_E2E`）
- **前提・参照PR**: `#1466`（公開ドキュメント68文書 EN/JA表示確認）、`#1468` / `#1474`（非収録21件 候補反映・EN/JA表示確認）、`#1476`（G1提示パック最新版・Phase B切り戻し手順）、`#1493`（公開ドキュメント68文書パッチ統合束）

> 本束は公開直後外部検証の**直接入力（手順・基準・証跡仕様・中止条件）**であり、実検証・実適用・実切替・マージ・公開・署名・dispatch・リポ操作・上流送信・外部登録・機能有効化は一切実施していません。

---

## 1. 未ログインでの site／README 確認（`UNAUTH_SITE_AND_README`）

### 実施手順
1. GitHub未ログインのシークレットブラウザおよび認証ヘッダ無し `curl` で、公式サイトトップ（`https://pgextwin.github.io/catalog/`・EN/JA）、ドキュメントハブ、主要ガイドの HTTP 200 応答と文字化け無しを確認する。
2. `#1466` のチェックリストに従い、EN/JA相互切替リンクおよび `build` / `catalog` 間クロスリポリンクに 404 や旧リポ名（`-dev` / `-staging` / `-clean-candidate`）参照がないことを確認する。
3. `#1474` に従い、非収録一覧が 29/29 件（既表示8件＋新規21件）で公開可能項目のみ表示され、私的メモや内部情報が露出していないことを確認する。
4. 未ログイン状態で `pgextwin/build` および `pgextwin/catalog` の `README.md` / `README_ja.md` / `SECURITY.md` / `SUPPORT.md` を表示し、描画崩れがないことを確認する。
5. 公開HTMLおよびREADME本文に未置換プレースホルダ（`{{...}}`）0件・個人メール（`mailto:`）0件であることを機械スキャンで確認する。

### 合否基準
- **合格（PASS）**: 全対象URLが匿名 HTTP 200、EN/JA・クロスリポリンク破損 0件、未置換 `{{...}}` 0件、`mailto:` 0件、非収録一覧 29/29件正常表示。
- **不合格（FAIL）**: 主要ページ/READMEの 404/403/5xx またはログイン要求、未置換トークン・個人メール・私的情報・旧内部リポURLの1件以上の露出、導入手順が辿れない致命的リンク切れ。
- **要判断（HOLD）**: GitHub Pages CDN反映遅延のみが疑われる場合は最大10分間隔で再計測し、解消しなければ FAIL 確定。

### 証跡の残し方
- 実行時刻（`{{EXTERNAL_VERIFY_EXECUTED_AT_UTC}}`）、匿名 `curl` ステータス一覧、未ログイン画面スクリーンショット、`{{...}}` / `mailto:` 0件スキャンログを保存（個人情報・ローカル環境変数はマスク）。

### 中止・切り戻し条件
- FAIL 1件以上で後続（Track 2/3、SEO外部6施策 W5、上流連絡 W6/W7）を全面停止。機密露出・構造破損がある場合は `#1476` Phase B 切り戻し手順（`BR-1..BR-5` / `CR-1..CR-6`）に従いオーナー承認下で即時対応する。

---

## 2. Release／feed 確認（`RELEASE_AND_SIGNED_FEED`）

### 実施手順
1. 匿名 HTTP GET で `{{CLI_RELEASE_DOWNLOAD_URL}}` および `{{CLI_EXE_URL}}` から `pgextwin.exe` を取得し、リダイレクト先を含め HTTP 200 を確認する。
2. 取得した `pgextwin.exe` の実測 SHA-256 が公開記載値（`{{CLI_SHA256}}` / `{{CLI_SHA256_UPPER}}`）と完全一致することを確認する。
3. 匿名 HTTP GET で `{{SIGNED_FEED_URL}}` および `{{SIGNED_FEED_ENDPOINT_URL}}` を取得し、HTTP 200・JSONエンベロープ・必須メタデータを確認する。
4. 正規フィードに対する署名検証が PASS することを確認する。
5. ローカルコピーを1バイト改変した陰性テストを実行し、署名検証が確実に FAIL（拒否）となることを確認する。

### 合否基準
- **合格（PASS）**: Release資産・フィードすべて匿名 HTTP 200、SHA-256 完全一致、署名検証 正例PASS＋1バイト改変陰性FAIL、旧開発/staging/private URL 0件。
- **不合格（FAIL）**: 404/403/5xx・認証要求、SHA-256不一致、署名検証異常、改変コピー通過、旧リポURL/未置換トークン残存。
- **要判断（HOLD）**: GitHub Release CDN伝播遅延時は5分後に再試行し、2回連続失敗で FAIL 確定。

### 証跡の残し方
- 実行時刻、HTTPステータス・Content-Length・最終URL、SHA-256照合ログ、署名検証（正例PASS・陰性FAIL）の終了コードと要約ログを保存。

### 中止・切り戻し条件
- FAIL 発生時は Track 3 および W5/W6/W7 を即時中止。オーナー判断により該当 Release / フィードを非公開・ドラフト退避または差し替え、再署名後に Track 2 から再実行する。

---

## 3. Windows 新規 install E2E 確認（`WINDOWS_FRESH_INSTALL_E2E`）

### 実施手順
1. 既存 pgextwin 設定・キャッシュのないクリーンな Windows x64 環境で `{{CLI_EXE_URL}}` から `pgextwin.exe` を新規取得し、`Get-FileHash` で `{{CLI_SHA256}}` 一致を確認する。
2. `pgextwin.exe --version`（`{{CLI_VERSION}}` 一致）および `pgextwin.exe list`（公開匿名フィードからの一覧取得）を確認する。
3. 代表拡張機能1件以上に対して `pgextwin.exe install` を実行し、終了コード0・配置・ジャーナル整合を確認する。
4. `pgextwin.exe verify` および PostgreSQL 上での `CREATE EXTENSION` スモークを確認する。
5. `DROP EXTENSION` および `pgextwin.exe uninstall` を実行し、残骸・不整合を残さずクリーン復帰することを確認する。

### 合否基準
- **合格（PASS）**: 新規取得〜`list`〜`install`〜`verify`〜`CREATE EXTENSION`〜`uninstall` 全5ステップが匿名エンドポイントのみで終了コード0完走、残骸0。
- **不合格（FAIL）**: いずれかのステップで非0終了・未処理例外・DLL依存欠落・PostgreSQLロード失敗・アンインストール残骸が発生。
- **要判断（HOLD）**: Windows SmartScreen の初回評価警告のみの場合は署名・評判状況とあわせてオーナー判断（バイナリ改ざん・ハッシュ不一致は即 FAIL）。

### 証跡の残し方
- 実行時刻、OSビルド（`{{WINDOWS_E2E_HOST_OS_BUILD}}`）、検証 PostgreSQL バージョン（`{{WINDOWS_E2E_PG_VERSION_TESTED}}`）、`Get-FileHash`・各コマンド終了コード・`uninstall` 後ディレクトリ確認ログ（ユーザー名・ホスト名・DB資格情報はマスク）。

### 中止・切り戻し条件
- FAIL 発生時は公開告知・W5（SEO外部6施策）・W6/W7（上流連絡）を即時凍結し、該当 Release 撤回または `#1476` Phase B 切り戻し手順へ移行する。修正後は Track 2・Track 3 再完走 PASS まで再開禁止。

---

## 4. 未確定 `null` トークン一覧（全14種・すべて `UNINJECTED_NULL` 維持）

- **68文書台帳由来（11種）**: `{{CLI_EXE_URL}}`, `{{CLI_RELEASE_DOWNLOAD_URL}}`, `{{CLI_RELEASE_TAG}}`, `{{CLI_RELEASE_VERSION}}`, `{{CLI_SHA256}}`, `{{CLI_SHA256_UPPER}}`, `{{CLI_VERSION}}`, `{{RELEASE_DATE}}`, `{{RELEASE_TAG}}`, `{{SIGNED_FEED_ENDPOINT_URL}}`, `{{SIGNED_FEED_URL}}`
- **外部検証実行時記録枠（3種）**: `{{EXTERNAL_VERIFY_EXECUTED_AT_UTC}}`, `{{WINDOWS_E2E_HOST_OS_BUILD}}`, `{{WINDOWS_E2E_PG_VERSION_TESTED}}`
