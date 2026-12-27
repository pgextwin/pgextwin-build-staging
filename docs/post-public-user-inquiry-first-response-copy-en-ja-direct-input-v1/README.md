# 正式公開後 問い合わせ一次対応文案（EN/JA）直接入力束（v1）

- **進捗分子**: 正式公開後 問い合わせ一次対応文案直接入力 **`0/1 → 1/1`件 ready**（実対応 **`0/1`**・実告知 **`0/1`**・SEO **`0/6`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）
- **非重複根拠**: `#1412〜#1521` に正式公開後の利用者問い合わせ一次対応テンプレート（EN/JA）は存在せず、8シナリオ（`IQ-01`〜`IQ-08`）を新規補完する純増差分です。
- **未確定 `null` 維持**: 投稿者ハンドル・公開サイトURL・非収録ページURL・公開ドキュメントURL・Discussions URL・Private Vulnerability Reporting URL・CLIリリースタグ・スレッドURLの **8項目** をすべて `null` 維持（捏造ゼロ・個人メール非公開）。

## オフライン検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest docs/post-public-user-inquiry-first-response-copy-en-ja-direct-input-v1/test_post_public_inquiry_first_response.py
PYTHONDONTWRITEBYTECODE=1 python3 docs/post-public-user-inquiry-first-response-copy-en-ja-direct-input-v1/verify_post_public_inquiry_first_response.py
```
