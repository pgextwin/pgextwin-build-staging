# Post-Public Uninstall / Removal Inquiry First-Response Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領する PostgreSQL 拡張および `pgextwin` CLI 本体のアンインストール・完全削除・キャッシュ／PATH 整理に関する問い合わせへの、人間向け一次対応文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 アンインストール／削除問い合わせ一次対応 直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実対応: `0/1` 維持
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1541` 照合済み）**:
  - `#1405` は静的公開ドキュメント68文書群の適用準備パッチ、`#1538` は更新失敗時の切り戻し／ロールバック問い合わせ一次対応（`RO-01〜RO-06`）であり、データベース側 `DROP EXTENSION`・依存オブジェクト確認・`shared_preload_libraries` 解除・CLI 本体およびローカルキャッシュ／Windows PATH 削除・削除後ヘルス確認に特化した本束と重複なし
  - `#1522/#1524/#1525/#1526/#1528/#1529/#1531/#1532/#1534/#1536/#1540` および CLI/G1 機械作業（`#1537/#1539/#1541` 等）のいずれとも重複なし

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件・メールアドレス記載0件）
- 削除手順・環境相談は **GitHub Discussions**、再現性のある削除不具合や手順不備は公開 **GitHub Issues**、セキュリティ懸念は **GitHub Private Vulnerability Reporting**（初回応答7日以内ベストエフォート）へ集約する
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null`＋解消条件のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-UNINSTALL-REMOVAL-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語文案（`UN-01〜UN-06`）
- `copy/POST-PUBLIC-UNINSTALL-REMOVAL-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語文案（`UN-01〜UN-06`）
- `post-public-uninstall-removal-inquiry-first-response-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_uninstall_removal_inquiry_first_response_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_uninstall_removal_inquiry_first_response_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_uninstall_removal_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_uninstall_removal_inquiry_first_response_copy.py -v
```
