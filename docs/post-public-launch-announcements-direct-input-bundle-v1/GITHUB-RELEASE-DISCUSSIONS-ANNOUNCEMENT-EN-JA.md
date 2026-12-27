# GitHub Release / Discussions 告知文（EN / JA）

> ステータス: 直接入力ドラフト（実投稿・公開前）。実値トークン（`{{...}}`）は Phase B 切替・CLI 1.0 確定・公開直後外部検証 PASS 後に実値へ置換してください。

---

## English — GitHub Release & Discussions Announcement

### Title
`pgextwin {{CLI_RELEASE_TAG}} — Windows x64 PostgreSQL 15–19 Extension Catalog & CLI {{CLI_VERSION}}`

### Body
We are pleased to announce the public release of **pgextwin** (`{{CLI_RELEASE_TAG}}`, published `{{RELEASE_DATE}}`), providing Windows x64 builds of PostgreSQL extensions and a standalone CLI (`pgextwin.exe`) backed by a cryptographically signed catalog feed.

#### What is included in this release
- **63 extensions / 296 version-combination slots** built for **PostgreSQL 15–19 on Windows x64**.
- **CLI {{CLI_VERSION}} (`pgextwin.exe`)**: supports `list`, `download`, `verify`, and `install` workflows against the signed catalog feed.
- **Signed catalog feed verification**: every package download and metadata lookup is verified against the signed feed (`{{SIGNED_FEED_URL}}`).
- **Transparent non-included catalog (29 entries)**: extensions not bundled in this release are listed on a dedicated page with the reason for exclusion, last checked date, and upstream official links.
- **License & NOTICE compliance**: all bundled distributions include verified license and third-party NOTICE records.

#### Download & Verification
- **Release page**: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- **Direct binary (`pgextwin.exe`)**: `{{CLI_EXE_URL}}`
- **SHA-256**: `{{CLI_SHA256}}`
- **Website & Documentation (EN/JA)**: `https://pgextwin.github.io/catalog/`

#### Feedback, Support & Security
- **Questions, feedback, and community discussions**: Please use GitHub Discussions (`{{DISCUSSIONS_URL}}`).
- **Security reports**: Please submit vulnerability reports through GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`). Initial triage response is best-effort within 7 days. Personal email addresses are not used for support or security intake.
- **Deprecation policy**: Planned deprecations are announced at least 90 days in advance (with exceptions for urgent security advisories).

---

## 日本語 — GitHub Release / Discussions 向け告知文

### タイトル
`pgextwin {{CLI_RELEASE_TAG}} 正式公開 — Windows x64 PostgreSQL 15–19 向け拡張カタログ・CLI {{CLI_VERSION}}`

### 本文
Windows x64 版 PostgreSQL 向け拡張機能パッケージと署名検証付き CLI を提供する **pgextwin**（`{{CLI_RELEASE_TAG}}`、公開日 `{{RELEASE_DATE}}`）を正式公開しました。

#### 主な収録内容
- **PostgreSQL 15–19（Windows x64）向け 63拡張・296枠** のビルド済みバイナリを提供しています。
- **CLI {{CLI_VERSION}}（`pgextwin.exe`）**: `list` / `download` / `verify` / `install` の一連の操作に対応しています。
- **署名済みカタログフィードによる検証**: 配布メタデータおよびパッケージは署名フィード（`{{SIGNED_FEED_URL}}`）により検証されます。
- **非収録29件の明示**: 本配布に含まれない29件の拡張機能については、別ページにて理由・最終確認日・公式リンクを明示しています。
- **ライセンス・NOTICE 確認済み**: 全収録パッケージのライセンスおよびサードパーティ NOTICE を整備・確認済みです。

#### ダウンロード・検証情報
- **Release ページ**: `{{CLI_RELEASE_DOWNLOAD_URL}}`
- **CLI バイナリ（`pgextwin.exe`）**: `{{CLI_EXE_URL}}`
- **SHA-256**: `{{CLI_SHA256}}`
- **公式サイト・ドキュメント（EN/JA）**: `https://pgextwin.github.io/catalog/`

#### お問い合わせ・セキュリティ報告・運用方針
- **ご質問・フィードバック**: GitHub Discussions（`{{DISCUSSIONS_URL}}`）にて受け付けています。
- **脆弱性・セキュリティ報告**: GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`）よりご報告ください（初回応答は 7日以内ベストエフォート）。個人メールアドレスは非公開としており、受付窓口は GitHub 機能へ集約しています。
- **廃止方針**: 計画的な廃止は原則 90日前に告知します（緊急のセキュリティ対応を除く）。
