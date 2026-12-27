# 正式公開後 不具合報告受付文案（EN/JA）直接入力束（v1）

- **進捗分子**: 公開後 不具合報告受付文案直接入力 **`0/1 → 1/1`件 ready**（実受付・実送信 **`0/1`**・SEO **`0/6`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）
- **非重複根拠**: `#1412〜#1522` に公開後の不具合報告受付文案（EN/JA）は存在せず、`#1522`（一般問い合わせ一次対応）とも重複しない専用受付文案6区分（`BR-01`〜`BR-06`）を新規補完しています。
- **決定済みポリシー反映**: 個人メール非公開（`mailto:` 0件）・GitHub Private Vulnerability Reporting／Discussions 集約・セキュリティ初回応答7日以内ベストエフォート・廃止告知90日（緊急時例外）。
- **未確定 `null` 維持**: 公開日・GA測定ID・公開Issues URL 2件・公開サイトURL・ドキュメントURL・Discussions URL・Private Vulnerability Reporting URL・CLIリリースタグの **9項目** をすべて `null` 維持。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/post-public-bug-report-intake-copy-en-ja-direct-input-v1/test_post_public_bug_report_intake_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/post-public-bug-report-intake-copy-en-ja-direct-input-v1/verify_post_public_bug_report_intake_copy.py
```
