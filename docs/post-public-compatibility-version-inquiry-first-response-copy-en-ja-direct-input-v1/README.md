# Post-Public Compatibility / Supported-Version Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領する PostgreSQL メジャーバージョン・Windows アーキテクチャ・配布形態・EOL 方針等の互換性／対応バージョン問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 互換性／対応バージョン問い合わせ一次対応 直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - 実告知: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1538` 照合済み）**:
  - `#1522`（一般問い合わせ）、`#1524`（不具合報告受付）、`#1525`（セキュリティ報告受付）、`#1526`（ライセンス）、`#1528`（プライバシー）、`#1529`（インストール失敗）、`#1531`（アップデート／アップグレード）、`#1532`（ダウンロード／取得失敗）、`#1534`（検証／署名エラー）、`#1536`（フィード／カタログ取得エラー）、`#1538`（切り戻し／ロールバック）のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- 互換性・対応バージョン相談および要望は **GitHub Discussions**、対応表の事実誤認や再現する ABI 不具合は公開 **GitHub Issues**、セキュリティ懸念は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null`＋解消条件のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-COMPATIBILITY-VERSION-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`CV-01〜CV-06`）
- `copy/POST-PUBLIC-COMPATIBILITY-VERSION-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`CV-01〜CV-06`）
- `post-public-compatibility-version-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_compatibility_version_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_compatibility_version_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_compatibility_version_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_compatibility_version_inquiry_first_response_copy.py -v
```
