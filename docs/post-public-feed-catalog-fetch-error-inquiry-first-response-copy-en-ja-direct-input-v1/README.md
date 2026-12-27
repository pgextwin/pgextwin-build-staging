# Post-Public Feed / Catalog Fetch Error Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領する署名付きカタログフィード（`feed`）およびカタログ Web サイト一覧・検索インデックスの取得・解析エラー問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 フィード／カタログ取得エラー問い合わせ一次対応 直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1535` 照合済み）**:
  - `#1532`（`0cc94624`）はリリースアーカイブのダウンロード／HTTP・レート制限・途中切断等の取得失敗全般（`DF-01〜DF-06`）であり、署名付きカタログフィードの JSON 解析・スキーマ不一致・ローカルキャッシュ／CDN 反映遅延・カタログ Web インデックス読込エラーに特化した一次対応文案束ではない
  - `#1534`（`f4c36928`）は SHA-256／Authenticode 署名・証明書チェーン検証エラー（`VS-01〜VS-06`）のみ
  - `#1522`（一般問い合わせ）、`#1524`（不具合報告受付）、`#1525`（セキュリティ報告受付）、`#1526`（ライセンス）、`#1528`（プライバシー）、`#1529`（インストール失敗）、`#1531`（アップデート／アップグレード）のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- フィード／カタログ取得環境相談は **GitHub Discussions**、カタログ一覧・フィード構造不具合は公開 **GitHub Issues**、想定外ホスト混入やフィード改ざん疑いは **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・署名フィードURL・公開URL・リリース等）は全 `10` 件 `null`＋解消条件のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-FEED-CATALOG-FETCH-ERROR-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`FC-01〜FC-06`）
- `copy/POST-PUBLIC-FEED-CATALOG-FETCH-ERROR-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`FC-01〜FC-06`）
- `post-public-feed-catalog-fetch-error-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_feed_catalog_fetch_error_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_feed_catalog_fetch_error_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_feed_catalog_fetch_error_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_feed_catalog_fetch_error_inquiry_first_response_copy.py -v
```
