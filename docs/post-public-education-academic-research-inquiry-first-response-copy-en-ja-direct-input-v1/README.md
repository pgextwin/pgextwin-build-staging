# Post-Public Education / Academic / Research Inquiry First-Response Copy (EN/JA) Direct-Input Pack

正式公開後における **教育機関／学術・研究利用問い合わせ** への一次対応文案（英語・日本語）をまとめた直接入力束です（staging ドラフトPR専用・リハーサル用）。

## 目的と状態

- **担当ロール**: Muse
- **重複切替メモ**: 当初依頼の「法務／権利関係」は既存の4束（#1526 ライセンス / #1528 プライバシー / #1562 商標・ブランド利用 / #1564 著作権・コンテンツ削除依頼）と実質重複するため、重複PRを作成せず未重複テーマである「教育機関／学術・研究利用問い合わせ一次対応文案」へ切り替えて作成しています。
- **直接入力準備状況**: `0/1 -> 1/1` 件 ready
- **維持カウンタ**: 実対応 `0/1` / 実告知 `0/1` / G1実確認 `0/1` / Phase B実切替 `0/2` / SEO `0/6` / 上流承認 `0/79` / 上流実送信 `0/79`
- **連絡ポリシー**: 個人メールアドレス非公開（`mailto:` 0件・メールアドレス 0件）、公式窓口は GitHub Discussions / GitHub Issues / GitHub Private Vulnerability Reporting（セキュリティ初回応答は 7日以内ベストエフォート）
- **未確定値管理**: 10個の未確定実値はすべて `null` と解消条件を維持し、捏造を行いません。

## 同梱ファイル（6ファイル）

1. `README.md` — 本概要ドキュメント
2. `copy/POST-PUBLIC-EDUCATION-ACADEMIC-RESEARCH-INQUIRY-FIRST-RESPONSE-COPY-EN.md` — 英語一次対応文案（`EA-01`〜`EA-06`）
3. `copy/POST-PUBLIC-EDUCATION-ACADEMIC-RESEARCH-INQUIRY-FIRST-RESPONSE-COPY-JA.md` — 日本語一次対応文案（`EA-01`〜`EA-06`）
4. `post-public-education-academic-research-inquiry-first-response-copy-manifest.json` — セクション定義・カウンタ・ガバナンス制約・null維持トークン一覧
5. `verify_post_public_education_academic_research_inquiry_first_response_copy.py` — オフライン機械検証スクリプト
6. `test_post_public_education_academic_research_inquiry_first_response_copy.py` — 6ケースの単体テスト

## 検証コマンド

```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_education_academic_research_inquiry_first_response_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_education_academic_research_inquiry_first_response_copy.py -v
```

## ガバナンス制約

本束は `pgextwin/pgextwin-build-staging` のドラフトPRとして管理され、正式収録・一般公開・署名・マージ・workflow dispatch・リポジトリ操作・上流送信・外部登録・機能有効化・告知・先行SEOは一切実行しません。
