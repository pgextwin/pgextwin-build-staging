# Post-Public Security Report Intake Copy (EN/JA) Direct Input Bundle v1

正式公開後に受領するセキュリティ脆弱性報告のための、人間向け受付案内・一次応答文案（EN/JA 対訳）直接入力束です。

## 位置づけ・分子更新
- **更新対象**: 正式公開後 セキュリティ報告受付文案（EN/JA）直接入力 `0/1 → 1/1` 件 ready
- **維持項目**:
  - 実受付・実応答: `0/1` 維持（Private Vulnerability Reporting 有効化自体は未実施）
  - G1 実確認: `0/1` 維持
  - Phase B 実切替: `0/2` 維持
  - SEO 外部施策: `0/6` 維持
  - 上流連絡 承認: `0/79` / 実送信: `0/79` 維持
- **非重複確認（`#1405〜#1524`・既存 `SECURITY.md` 照合済み）**:
  - 既存 `SECURITY.md`（公開ドキュメント68文書群）は静的ポリシー文書であり、運用時の受付・一次応答・誤公開保護・協調的公開の対訳テンプレート束ではない
  - `#1522`（`70d74f9f`）は一般問い合わせ一次対応文案（`IQ-01〜IQ-08`）のみ
  - `#1524`（`3438e6ff`）は非セキュリティ不具合報告受付文案（`BR-01〜BR-06`）のみ

## 決定済み方針の反映
- 個人メールアドレスは一切公開しない（`mailto:` 0件）
- セキュリティ脆弱性報告は **GitHub Private Vulnerability Reporting** へ集約し、非セキュリティの質問・相談は **GitHub Discussions**（不具合は公開 Issues）へ振り分ける
- セキュリティ報告への初回応答目標は **7日以内（ベストエフォート）** とする
- 未確定の実値（公開日・GA4測定ID・公開URL・リリース等）は全 `10` 件 `null` のまま維持し、一切捏造しない

## 収録ファイル
- `copy/POST-PUBLIC-SECURITY-REPORT-INTAKE-COPY-EN.md` — 英語文案（`SR-01〜SR-06`）
- `copy/POST-PUBLIC-SECURITY-REPORT-INTAKE-COPY-JA.md` — 日本語文案（`SR-01〜SR-06`）
- `post-public-security-report-intake-copy-manifest.json` — 構成・`null`トークン台帳・統制フラグ定義
- `verify_post_public_security_report_intake_copy.py` — オフライン整合性検証スクリプト
- `test_post_public_security_report_intake_copy.py` — 単体テスト（`unittest` 6件）

## 実行方法（オフライン検証）
```bash
PYTHONDONTWRITEBYTECODE=1 python3 verify_post_public_security_report_intake_copy.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_post_public_security_report_intake_copy.py -v
```
