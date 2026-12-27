# Post-Public Privacy Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領するプライバシー・計測（GA4/Cookie）・CLI通信・公開スレッド上の個人情報取り扱いに関する問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 プライバシー問い合わせ一次対応文案（EN/JA）直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1527` 照合済み）**:
  - `#1522`（`70d74f9f`）は一般問い合わせ一次対応文案（`IQ-01〜IQ-08`）のみ
  - `#1524`（`3438e6ff`）は非セキュリティ不具合報告受付文案（`BR-01〜BR-06`）のみ
  - `#1525`（`36bced7a`）はセキュリティ報告受付文案（`SR-01〜SR-06`）のみ
  - `#1526`（`05571811`）はライセンス問い合わせ一次対応文案（`LI-01〜LI-06`）のみ

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- プライバシーに関する一般相談は **GitHub Discussions**、記載修正・公開スレッド整理依頼は公開 **GitHub Issues**、機密情報漏えい・セキュリティ懸念は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID `{{GA_ID}}`・公開URL・リリース等）は全 `10` 件 `null` のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-PRIVACY-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`PR-01〜PR-06`）
- `copy/POST-PUBLIC-PRIVACY-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`PR-01〜PR-06`）
- `post-public-privacy-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_privacy_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_privacy_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_privacy_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_privacy_inquiry_first_response_copy.py -v
```
