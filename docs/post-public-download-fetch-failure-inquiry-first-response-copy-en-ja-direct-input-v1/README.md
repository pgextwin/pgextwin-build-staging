# Post-Public Download / Fetch-Failure Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領するカタログフィード取得・リリースアーカイブダウンロード失敗問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 ダウンロード／取得失敗問い合わせ一次対応文案（EN/JA）直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1531` 照合済み）**:
  - `#1405`（`2046dd9f`）は静的公開ドキュメント適用準備、`#1503`（`b0433bcc`）は CLI 内蔵ヘルプ／エラー文案、`#1485/#1449` は内部テストフィクスチャであり、公開後利用者向け一次対応文案ではない
  - `#1522`（一般問い合わせ）、`#1524`（不具合報告受付）、`#1525`（セキュリティ報告受付）、`#1526`（ライセンス問い合わせ）、`#1528`（プライバシー問い合わせ）、`#1529`（インストール失敗）、`#1531`（アップデート／アップグレード）のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- ネットワーク・プロキシ・取得手順相談は **GitHub Discussions**、リンク切れ（404）や再現性のある取得不具合は公開 **GitHub Issues**、不審なリダイレクトや改ざん疑いは **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null` のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-DOWNLOAD-FETCH-FAILURE-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`DF-01〜DF-06`）
- `copy/POST-PUBLIC-DOWNLOAD-FETCH-FAILURE-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`DF-01〜DF-06`）
- `post-public-download-fetch-failure-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_download_fetch_failure_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_download_fetch_failure_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_download_fetch_failure_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_download_fetch_failure_inquiry_first_response_copy.py -v
```
