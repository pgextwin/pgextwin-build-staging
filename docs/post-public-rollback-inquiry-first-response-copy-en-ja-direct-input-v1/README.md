# Post-Public Rollback Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に利用者から受領する拡張バイナリ・データベース・CLI 1.0 の切り戻し／ロールバック・アンインストール問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 切り戻し／ロールバック問い合わせ一次対応 直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1536` 照合済み）**:
  - `#1519`（`3c03a029`）は公開直後外部検証で異常が出た際の運営側切り戻し判断シート（`RB-1〜RB-4` / `RS-1〜RS-5` / `RC-1〜RC-3`）であり、公開後の利用者向け切り戻し／ロールバック問い合わせ一次対応文案束ではない
  - `#1531`（アップデート／アップグレード）、`#1532`（ダウンロード／取得失敗）、`#1534`（検証／署名エラー）、`#1536`（フィード／カタログ取得エラー）および `#1522/#1524/#1525/#1526/#1528/#1529` のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- 切り戻し手順相談は **GitHub Discussions**、切り戻し原因となったリグレッション不具合報告は公開 **GitHub Issues**、セキュリティ起因の緊急切り戻し相談は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null`＋解消条件のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-ROLLBACK-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`RO-01〜RO-06`）
- `copy/POST-PUBLIC-ROLLBACK-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`RO-01〜RO-06`）
- `post-public-rollback-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_rollback_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_rollback_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_rollback_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_rollback_inquiry_first_response_copy.py -v
```
