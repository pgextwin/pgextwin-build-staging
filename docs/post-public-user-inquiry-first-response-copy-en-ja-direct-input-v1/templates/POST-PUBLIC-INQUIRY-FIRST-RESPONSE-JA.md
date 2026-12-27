# 正式公開後 問い合わせ一次対応文案（JA）

- **位置づけ**: 正式公開後に GitHub Discussions / Issues へ寄せられる利用者・メンテナからの問い合わせに対する、自然で丁寧な日本語一次対応テンプレート（`IQ-01`〜`IQ-08`）。
- **確定事実のみ使用**: Windows x64・PostgreSQL 15–19・63拡張／296枠・NOTICE 83/83・CLI 1.0（`list`/`download`/`verify`/`install`）・非収録29件専用ページ・個人メール非公開（`mailto:` 0件、GitHub Discussions／Private Vulnerability Reporting 集約）・セキュリティ初回応答7日以内ベストエフォート・廃止告知90日（セキュリティ緊急時例外）。
- **進捗分子**: 問い合わせ一次対応文案直接入力 **`0/1 → 1/1`件 ready**（実対応 **`0/1`**・実告知 **`0/1`**・SEO **`0/6`**・上流承認 **`0/79`**・実送信 **`0/79`** 維持）。

---

### IQ-01: 一般的な使い方・導入手順の問い合わせ
`{{REPORTER_HANDLE}}` 様

pgextwin についてお問い合わせいただきありがとうございます。現在、Windows x64・PostgreSQL 15–19 向けに 63拡張・296枠のバイナリと `pgextwin` CLI 1.0（`list`・`download`・`verify`・`install`）を提供しています。

対応拡張の一覧は `{{PUBLIC_CATALOG_SITE_URL}}`、導入手順は `{{PUBLIC_DOCS_URL}}` をご覧ください。分かりにくい箇所があれば、ご利用の PostgreSQL バージョンと実行コマンドを `{{INQUIRY_THREAD_URL}}` にてお知らせください。

---

### IQ-02: 非収録拡張の確認・収録要望の問い合わせ
`{{REPORTER_HANDLE}}` 様

お問い合わせありがとうございます。現在 pgextwin で非収録としている拡張（29件）については、公開可能な理由と公式リポジトリへのリンクを `{{PUBLIC_NON_INCLUDED_PAGE_URL}}` にまとめています。

収録可否は Windows x64 でのビルド可否・ライセンス・上流許諾状況を踏まえて慎重に検討しているため、具体的な時期のお約束はいたしかねます。ご要望を `{{DISCUSSIONS_URL}}` にお寄せいただきありがとうございます。

---

### IQ-03: CLI 1.0 エラー・終了コードの一次確認
`{{REPORTER_HANDLE}}` 様

CLI の不具合・エラーをご報告いただきありがとうございます。正確な調査のため、差し支えない範囲で以下の情報をお知らせいただけますでしょうか（私的パスやトークン等は除外してください）。

1. CLI のバージョン／リリースタグ（`{{CLI_RELEASE_TAG}}`）
2. 実行したコマンド（`list` / `download` / `verify` / `install`）
3. 終了コード（`0`〜`6` または `130`）と `stderr` 出力
4. Windows x64 のバージョンと PostgreSQL バージョン（15–19）

内容を確認のうえ `{{INQUIRY_THREAD_URL}}` にて改めてご案内いたします。

---

### IQ-04: セキュリティ脆弱性報告の案内（Private Vulnerability Reporting）
`{{REPORTER_HANDLE}}` 様

セキュリティに関するご連絡をありがとうございます。再現手順の詳細や機密情報は、公開 Issue や Discussion には投稿しないようお願いいたします。

セキュリティ報告は、GitHub の Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）より非公開でお送りください（個人メールアドレスは非公開としています）。初回応答は 7日以内ベストエフォートで対応いたします。

---

### IQ-05: ライセンス・NOTICE・上流帰属表記の問い合わせ
`{{REPORTER_HANDLE}}` 様

ライセンスおよび帰属表記についてご確認ありがとうございます。pgextwin では配布バイナリに対応する第三者ライセンス・NOTICE 表記（83/83 閉包済）と各公式リポジトリへのリンクを掲載しています。

上流メンテナ様からの修正・削除のご要望や、表記上の不備にお気づきの点がありましたら、`{{INQUIRY_THREAD_URL}}` にて詳細をお知らせください。オーナー確認のうえ速やかに対応いたします。

---

### IQ-06: 対象外 PostgreSQL バージョン・非 Windows 環境の問い合わせ
`{{REPORTER_HANDLE}}` 様

ご質問ありがとうございます。現在 pgextwin の対象環境は **Windows x64** および **PostgreSQL 15–19** です。対象外の OS・アーキテクチャ・PostgreSQL バージョンは未対応であり、未確定の対応時期はお伝えしておりません。

ご要望を `{{DISCUSSIONS_URL}}` にお寄せいただきありがとうございます。

---

### IQ-07: 廃止告知・サポート方針の問い合わせ
`{{REPORTER_HANDLE}}` 様

サポート・廃止方針についてお問い合わせいただきありがとうございます。`{{PUBLIC_DOCS_URL}}` 記載の方針に基づき、計画的な廃止は原則 **90日前** に告知いたします（緊急のセキュリティ対応時は例外となる場合があります）。

特定の拡張やバージョンに関するご質問があれば、`{{INQUIRY_THREAD_URL}}` にてお知らせください。

---

### IQ-08: 不具合・リンク切れ・チェックサム相違報告の一次受付
`{{REPORTER_HANDLE}}` 様

ご報告いただきありがとうございます。ドキュメントの正確性とパッケージの整合性を重視しており、ただちに確認を進めます。

未記載の場合は、該当ページ URL（`{{PUBLIC_CATALOG_SITE_URL}}` / `{{PUBLIC_DOCS_URL}}`）またはリリースタグ（`{{CLI_RELEASE_TAG}}`）と確認された事象をお知らせください。確認後、`{{INQUIRY_THREAD_URL}}` にて結果をご報告いたします。

---

## 本テンプレート内の未確定 `null` トークン一覧（8件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{REPORTER_HANDLE}}` | `null` | 問い合わせ投稿者の公開 GitHub ハンドル。 |
| `{{PUBLIC_CATALOG_SITE_URL}}` | `null` | Phase B 切替後の公開カタログWebサイト実URL。 |
| `{{PUBLIC_NON_INCLUDED_PAGE_URL}}` | `null` | 非収録29件専用ページの公開実URL。 |
| `{{PUBLIC_DOCS_URL}}` | `null` | 公開済み EN / JA ドキュメント一覧の実URL。 |
| `{{DISCUSSIONS_URL}}` | `null` | Phase B 有効化後の GitHub Discussions 実URL。 |
| `{{SECURITY_ADVISORY_URL}}` | `null` | Phase B 有効化後の Private Vulnerability Reporting 実URL。 |
| `{{CLI_RELEASE_TAG}}` | `null` | 確定した CLI 1.0 正式 GitHub Release タグ。 |
| `{{INQUIRY_THREAD_URL}}` | `null` | 対応中の Discussion / Issue スレッド実URL。 |
