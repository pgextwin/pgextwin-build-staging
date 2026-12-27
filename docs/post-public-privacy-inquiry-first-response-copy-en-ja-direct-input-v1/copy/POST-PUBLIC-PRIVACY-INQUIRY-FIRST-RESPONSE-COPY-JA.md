# 正式公開後 プライバシー問い合わせ一次対応文案（日本語）

> **公開ステータス**: 切替前直接入力ドラフトです。未確定の実値は Phase B 切替・正式公開（`{{RELEASE_DATE}}`）および W5 SEO 有効化（`{{GA_ID}}`）まで全件 `null` トークンのまま維持します。  
> **反映方針**: 個人メールアドレスは一切公開しません（`mailto:` 0件）。プライバシーに関する一般的なご質問は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、記載修正や公開スレッド整理のご依頼は公開 Issue（`{{PUBLIC_CATALOG_ISSUES_URL}}`／`{{PUBLIC_BUILD_ISSUES_URL}}`）、セキュリティや認証情報漏えいに関わるご連絡は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ集約します。

---

### PR-01: プライバシー問い合わせ窓口案内・個人メール非公開方針

pgextwin のプライバシーおよびデータ取り扱いについてお問い合わせいただきありがとうございます。

個人メールアドレスは公開しておらず、メールでの受付は行っていません。内容に応じて、以下の公式 GitHub 窓口をご利用ください。

- **プライバシーポリシー参照先**: `{{PUBLIC_PRIVACY_POLICY_URL}}`（ドキュメント一覧: `{{PUBLIC_DOCS_URL}}`）
- **プライバシーに関する一般的なご質問**: GitHub Discussions（`{{DISCUSSIONS_URL}}`）
- **プライバシー記載の修正依頼・公開スレッド整理のご要望**: `{{PUBLIC_CATALOG_ISSUES_URL}}` または `{{PUBLIC_BUILD_ISSUES_URL}}`
- **セキュリティ脆弱性・機密情報漏えいのご報告**: GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）

---

### PR-02: カタログサイト計測（GA4・Cookie）・ホスティング（GitHub Pages）に関する一次応答文案

pgextwin カタログ Web サイト（`{{PUBLIC_CATALOG_SITE_URL}}`）のアクセス計測、Cookie、およびホスティングに関するご質問ありがとうございます。

- **静的サイトホスティング**: カタログサイトは GitHub Pages 上の静的サイトとして配信されており、標準的なサーバー／ネットワークアクセスログは GitHub 社の Privacy Statement に基づき処理されます。
- **アクセス解析（GA4）**: 公開後の集計アクセス解析（Google Analytics 4、W5 SEO 工程で有効化される測定 ID `{{GA_ID}}`）の有効状況や、ブラウザ設定・コンテンツブロッカーによるオプトアウト方法については、プライバシーポリシー（`{{PUBLIC_PRIVACY_POLICY_URL}}`）に明記しています。
- **アカウント不要**: カタログやドキュメント（`{{PUBLIC_DOCS_URL}}`）の閲覧に会員登録・ログイン・個人プロフィール入力は不要です。

実際のサイト挙動と `{{PUBLIC_PRIVACY_POLICY_URL}}` の記載に相違がある場合は、`{{PUBLIC_CATALOG_ISSUES_URL}}` までお知らせください。

---

### PR-03: CLI 1.0・拡張ダウンロード時のテレメトリ・通信挙動に関する一次応答文案

pgextwin CLI（`{{CLI_RELEASE_TAG}}`）の通信挙動およびテレメトリに関するお問い合わせありがとうございます。

- **アカウント・個人プロファイル収集なし**: pgextwin CLI はログイン機能を設けず、個人プロファイルの収集を行いません。通信は、選択された PostgreSQL 拡張の検証・導入のために署名付きカタログフィードおよび公式リリースアーカイブを HTTPS で取得する処理に限られます。
- **標準的な通信メタデータ**: GitHub Releases／GitHub Pages からの HTTPS ダウンロード時に伴う標準的な通信情報（IP アドレスやリクエストヘッダー等）は、配信基盤である GitHub 社の Privacy Statement に従って処理されます。

技術的な詳細はドキュメント（`{{PUBLIC_DOCS_URL}}`）およびプライバシーポリシー（`{{PUBLIC_PRIVACY_POLICY_URL}}`）をあわせてご参照ください。

---

### PR-04: GitHub 公開スレッド（Issues・Discussions）での個人情報取り扱い案内文案

GitHub Issues および Discussions 上での情報取り扱いについてご質問いただきありがとうございます。

公開の GitHub Discussions（`{{DISCUSSIONS_URL}}`）および公開 Issue（`{{PUBLIC_BUILD_ISSUES_URL}}`／`{{PUBLIC_CATALOG_ISSUES_URL}}`）に投稿された内容は誰でも閲覧可能であり、GitHub 社の利用規約および Privacy Statement の対象となります。

ご質問や診断ログを共有される際は、個人の連絡先、内部ホスト名、秘密鍵、アクセストークン、機密性の高いデータベース内容などを事前に削除・マスクしたうえで投稿してください。セキュリティ脆弱性や機密情報に関わる内容は公開スレッドではなく GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）をご利用ください。

---

### PR-05: 公開スレッドへの個人情報誤投稿・削除／伏せ字依頼への一次応答文案

速やかにご連絡いただきありがとうございます。

公開 Issue や Discussions のコメントに個人情報や機密な環境情報を誤って投稿された場合は、以下の手順でご対応ください。
1. ご自身のコメントは、GitHub の編集・削除機能からただちに修正または削除していただけます。
2. メンテナ側でのコメント最小化（非表示化）やスレッドクローズが必要な場合は、機密内容を再掲せず対象コメントのリンクのみを `{{PUBLIC_CATALOG_ISSUES_URL}}` または `{{PUBLIC_BUILD_ISSUES_URL}}` にてお知らせください。
3. 認証情報・秘密鍵・悪用可能なセキュリティ情報が露出した場合は、直ちに該当認証情報を失効・再発行のうえ、**GitHub Private Vulnerability Reporting**（`{{SECURITY_ADVISORY_URL}}`、初回応答7日以内ベストエフォート）へ非公開でご連絡ください。

なお、GitHub の編集履歴の保持・削除仕様は GitHub プラットフォーム側の規約に従うため、プラットフォームレベルの完全削除が必要な場合は GitHub Support への申請もあわせてご検討ください。

---

### PR-06: 個人情報開示・削除請求の対象範囲および外部プラットフォーム境界の案内文案

個人情報の開示・訂正・削除に関するお問い合わせありがとうございます。

公開基準日（`{{RELEASE_DATE}}`）以降の運用範囲および責任境界は、プライバシーポリシー（`{{PUBLIC_PRIVACY_POLICY_URL}}`）のとおり以下の構成となっています。
- **pgextwin 独自のユーザーデータベースなし**: pgextwin はユーザーアカウント基盤、メーリングリスト、または閲覧者の個人情報を蓄積する独自データベースを運用していません。
- **外部プラットフォーム側の管理範囲**: GitHub（Pages・Releases・Issues・Discussions）や、有効化されている場合のアクセス解析サービス（GA4 `{{GA_ID}}` 等）が保持するアカウント情報・ログ・計測データについては、各事業者のプライバシー設定およびサポート窓口にてお手続きください。
- **リポジトリ公開記載の修正**: `{{PUBLIC_CATALOG_SITE_URL}}` や `{{PUBLIC_DOCS_URL}}` 上で pgextwin が管理している公開テキスト（貢献者・帰属表記の事実修正など）に関するご要望は、`{{PUBLIC_CATALOG_ISSUES_URL}}` または `{{DISCUSSIONS_URL}}` にてお知らせいただければ速やかに確認・更新いたします。
