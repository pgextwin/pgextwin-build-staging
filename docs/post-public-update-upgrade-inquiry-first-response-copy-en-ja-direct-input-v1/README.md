# Post-Public Update / Upgrade Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領する Windows 向け PostgreSQL 拡張・CLI 1.0 のアップデート／アップグレード問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 アップデート／アップグレード問い合わせ一次対応文案（EN/JA）直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1530` 照合済み）**:
  - `#1405`（`2046dd9f`）は静的公開ドキュメント（Download / Verify / Upgrade & Uninstall）の clean 適用準備パッチであり、公開後の利用者問い合わせ一次対応文案ではない
  - `#1522`（一般問い合わせ）、`#1524`（不具合報告受付）、`#1525`（セキュリティ報告受付）、`#1526`（ライセンス問い合わせ）、`#1528`（プライバシー問い合わせ）、`#1529`（インストール失敗問い合わせ）のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- アップデート・移行相談は **GitHub Discussions**、再現性のある更新不具合は公開 **GitHub Issues**、緊急セキュリティ関連は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null` のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-UPDATE-UPGRADE-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`UU-01〜UU-06`）
- `copy/POST-PUBLIC-UPDATE-UPGRADE-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`UU-01〜UU-06`）
- `post-public-update-upgrade-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_update_upgrade_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_update_upgrade_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_update_upgrade_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_update_upgrade_inquiry_first_response_copy.py -v
```
