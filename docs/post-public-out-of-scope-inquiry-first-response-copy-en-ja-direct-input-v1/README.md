# Post-Public Out-of-Scope Inquiry First-Response Copy (EN/JA) Direct-Input Pack v1

正式公開後の **対象外案内問い合わせ一次対応文案（EN/JA）直接入力束** です。

## 目的・位置づけ
- **切替経緯**: 「問い合わせ分類／振り分け一次対応文案」は既存の PR `#1549`（HEAD `07246f28edbe1030c9b484f8a4fb0da8c226e619`、`正式公開後 サポート窓口案内問い合わせ一次対応文案（EN/JA）直接入力束`、公式サポート窓口一覧・振り分け案内 `SC-01`〜`SC-06`）および PR `#1522`（HEAD `70d74f9f34abb73bb8824b34ae13742897c00621`、`正式公開後 問い合わせ一次対応文案（EN/JA）直接入力束`）と実質的に重複するため新規PRを作成せず、代替指定の **正式公開後 対象外案内問い合わせ一次対応文案（EN/JA）直接入力束** へ切り替えました。
- **分子更新**: 正式公開後 対象外案内問い合わせ一次対応 直接入力 **0/1 → 1/1件 ready**（+1）
- **維持カウンタ**:
  - 実対応: **0/1**
  - 実告知: **0/1**
  - G1実確認: **0/1**
  - Phase B実切替: **0/2**
  - SEO実施: **0/6**
  - 上流連絡 承認: **0/79** / 実送信: **0/79**
- **非重複**: 既存の公開ドキュメント68文書、問い合わせ一次対応文案群（`#1522`〜`#1550`）、および CLI/G1 機械作業（`#1537`・`#1539`・`#1541`・`#1543`・`#1545`・`#1548`）と重複しません。

## 収録ファイル（6ファイル）
1. `README.md` — 本ドキュメント
2. `copy/POST-PUBLIC-OUT-OF-SCOPE-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語一次対応文案（`OS-01`〜`OS-06`）
3. `copy/POST-PUBLIC-OUT-OF-SCOPE-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語一次対応文案（`OS-01`〜`OS-06`）
4. `post-public-out-of-scope-inquiry-first-response-copy-manifest.json` — メタデータ・`null`維持10項目＋解消条件・ガバナンス制約
5. `verify_post_public_out_of_scope_inquiry_first_response_copy.py` — オフライン機械検証スクリプト
6. `test_post_public_out_of_scope_inquiry_first_response_copy.py` — 単体試験（6テスト）

## 運用・ガバナンス制約
- 未確定の実値（10項目）はすべて `null` と解消条件で維持し、一切捏造しません。
- 個人メールアドレスは非公開（`mailto:` 0件・メールアドレス0件）とし、GitHub Discussions / Issues / Private Vulnerability Reporting へ誘導します（セキュリティ初回応答は7日以内ベストエフォート）。
- 本パックは staging ドラフトPRのみであり、正式収録・公開・署名・マージ・dispatch・リポジトリ操作・上流送信・外部登録・機能有効化・告知投稿・SEO実施策は行いません。

## オフライン検証手順
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_out_of_scope_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_out_of_scope_inquiry_first_response_copy.py -v
```
