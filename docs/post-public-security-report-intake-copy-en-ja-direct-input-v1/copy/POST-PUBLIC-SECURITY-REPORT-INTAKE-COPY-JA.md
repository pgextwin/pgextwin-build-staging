# 正式公開後 セキュリティ報告受付文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）まで全件 `null` トークンのまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。セキュリティ脆弱性報告は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）へ集約し、非セキュリティの質問は GitHub Discussions（`{{DISCUSSIONS_URL}}`）へ案内します。セキュリティ報告への初回応答目標は **7日以内（ベストエフォート）** です。  
> **文案非掲載の台帳トークン**: `{{GA_ID}}`（W5 SEO 工程の測定台帳のみで管理し、セキュリティ受付文案には掲載しません）。

---

### SR-01: セキュリティ報告 受付入口案内・個人メール非公開方針

pgextwin の安全性向上にご協力いただきありがとうございます。pgextwin のパッケージング、署名・検証機構、CLI（`{{CLI_RELEASE_TAG}}`）、署名付きカタログフィード、またはカタログ Web サイト（`{{PUBLIC_CATALOG_SITE_URL}}`）に関するセキュリティ脆弱性を発見された場合は、**GitHub Private Vulnerability Reporting** から非公開でご報告ください。

- **非公開セキュリティ報告窓口**: `{{SECURITY_ADVISORY_URL}}`
- **セキュリティポリシー参照先**: `{{PUBLIC_SECURITY_POLICY_URL}}`
- **初回応答目標**: **7日以内（ベストエフォート）**

ご案内事項:
- 個人メールアドレスは公開しておらず、メールでのセキュリティ報告受付は行っていません。すべての脆弱性報告は GitHub Private Vulnerability Reporting に集約しています。
- 脆弱性の可能性がある内容は、公開 Issue や Discussions には投稿しないでください。
- セキュリティ以外の一般的なご質問は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、通常の不具合報告はドキュメント（`{{PUBLIC_DOCS_URL}}`）をご確認のうえ公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}` または `{{PUBLIC_CATALOG_ISSUES_URL}}`）をご利用ください。

---

### SR-02: 初回受領応答文案（7日以内ベストエフォート）

GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）から非公開でご報告いただきありがとうございます。

ご報告内容を受領し、一次確認を開始しました。公開中のセキュリティポリシー（`{{PUBLIC_SECURITY_POLICY_URL}}`）のとおり、初回トリアージおよび一次回答は **7日以内（ベストエフォート）** を目標に対応いたします。

情報の保全と経緯の明確化のため、今後のやり取りは公開 Issue・Discussions（`{{DISCUSSIONS_URL}}`）や外部メールではなく、この非公開の GitHub Security Advisory スレッド内で継続いただけますと幸いです。検証結果がまとまり次第、または追加の確認事項がある場合はこちらへご連絡いたします。

---

### SR-03: 再現手順・影響範囲の追加確認依頼文案

非公開でのご報告ありがとうございます。再現確認と影響範囲の評価を正確に進めるため、差し支えない範囲で以下の情報をご共有いただけますでしょうか。

- **対象コンポーネント**: CLI（`{{CLI_RELEASE_TAG}}`）、該当の Windows 拡張バイナリ／DLL、署名フィード検証、またはカタログサイト（`{{PUBLIC_CATALOG_SITE_URL}}`）
- **利用環境**: Windows のバージョン・アーキテクチャおよび PostgreSQL メジャーバージョン
- **最小限の安全な再現手順**: 実行コマンド、設定内容、観測された挙動（実運用の認証情報・秘密鍵・機密データは含めないでください）
- **検証情報**: 該当する場合の SHA-256 チェックサム、署名検証出力、エラーログなど

ご返信はこの非公開アドバイザリスレッド（`{{SECURITY_ADVISORY_URL}}`）へそのままご記入ください。引き続き 7日以内ベストエフォートの方針に沿って調査を進めます。

---

### SR-04: 対象境界・上流拡張由来脆弱性の切り分け案内文案

GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）からのご報告ありがとうございます。

一次確認の結果、対象範囲の切り分けについて以下のとおりご案内いたします。
- **pgextwin 側の配布・ビルド・CLI・フィードに起因する問題**: Windows ビルドパイプライン、パッケージング、署名・フィード検証、CLI（`{{CLI_RELEASE_TAG}}`）、カタログサイト（`{{PUBLIC_CATALOG_SITE_URL}}`）に関する問題は pgextwin 側で直接調査・修正を行います。
- **上流 PostgreSQL 拡張のソースコードに起因する問題**: 根本原因が上流拡張プロジェクト本体にある場合は、上流プロジェクトのセキュリティ窓口への報告・連携もあわせてご検討ください。pgextwin 側でも上流修正を追跡し、利用者保護のため必要な場合は該当 Windows バイナリ配布の一時停止や修正版リリースへの更新を検討します。

なお、確認の結果セキュリティ影響のない通常の機能不具合や利用相談と判断された場合は、セキュリティ上の懸念がないことを確認したうえで、GitHub Discussions（`{{DISCUSSIONS_URL}}`）または公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）での継続をご案内する場合があります。

---

### SR-05: 公開Issue/Discussions誤投稿時の初動保護・非公開移管文案

ご報告ありがとうございます。本件はセキュリティ脆弱性に関わる可能性があるため、利用者保護の観点から、この公開スレッドへの**さらなる攻撃手法の詳細・実証コード（PoC）・機密ログの追記はお控えください**。

安全に調査を進めるため、以下の対応をお願いいたします。
1. 詳細は **GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`）から非公開で再提出してください。
2. 悪用可能な情報が公開状態のまま拡散するのを防ぐため、本公開スレッドは最小化またはクローズしました。
3. 非公開での受領後、セキュリティポリシー（`{{PUBLIC_SECURITY_POLICY_URL}}`）に基づき **7日以内（ベストエフォート）** を目標に初回応答・トリアージを行います。

個人メールアドレスでの受付は行っておらず、非公開窓口は GitHub Private Vulnerability Reporting に一本化しています。セキュリティに関係しない一般的なご質問は引き続き GitHub Discussions（`{{DISCUSSIONS_URL}}`）をご利用ください。

---

### SR-06: 修正完了・協調的公開・セキュリティアドバイザリクローズ文案

責任ある開示と調査へのご協力に心より感謝申し上げます。

本件の修正対応が完了しましたのでご報告いたします。
- **修正済みコンポーネント／リリース**: `{{CLI_RELEASE_TAG}}`（および関連ドキュメント `{{PUBLIC_DOCS_URL}}`）
- **公開基準日参照**: `{{RELEASE_DATE}}`
- **セキュリティポリシー／アドバイザリ**: `{{PUBLIC_SECURITY_POLICY_URL}}` / `{{SECURITY_ADVISORY_URL}}`

利用者保護のため緊急の対処が必要な場合（脆弱な配布物の差し替えや停止等）は、通常の非推奨予告期間に対するセキュリティ例外として迅速に対応することがあります。

本 GitHub Security Advisory の公開・確定にあたり、GitHub ハンドル名でのクレジット記載をご希望か、匿名をご希望か、このスレッドでお知らせください。修正内容に関する追加のご確認はこちらへご返信いただけます。セキュリティ以外の公開後フィードバックは GitHub Discussions（`{{DISCUSSIONS_URL}}`）をご利用ください。
