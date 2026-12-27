# Post-Public License Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領するライセンス・帰属表示・再配布条件に関する問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 ライセンス問い合わせ一次対応文案（EN/JA）直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1525` 照合済み）**:
  - `#1477`（`731fcc95`）は切替前の内部ライセンス履歴・ロールバック資料照合レシートであり、公開後ユーザー・権利者向け一次対応文案ではない
  - `#1522`（`70d74f9f`）は一般問い合わせ一次対応文案（`IQ-01〜IQ-08`）のみ
  - `#1524`（`3438e6ff`）は非セキュリティ不具合報告受付文案（`BR-01〜BR-06`）のみ
  - `#1525`（`36bced7a`）はセキュリティ報告受付文案（`SR-01〜SR-06`）のみ

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- ライセンスに関する一般相談は **GitHub Discussions**、表記修正・帰属不備・削除要望は公開 **GitHub Issues**、セキュリティ関連は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 個別の法的助言は行わず、事実情報（同梱 `LICENSE` / `NOTICE`・上流ライセンス参照先）の案内にとどめる
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null` のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-LICENSE-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`LI-01〜LI-06`）
- `copy/POST-PUBLIC-LICENSE-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`LI-01〜LI-06`）
- `post-public-license-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_license_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_license_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_license_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_license_inquiry_first_response_copy.py -v
```
