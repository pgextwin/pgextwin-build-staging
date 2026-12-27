# Website お知らせ文（EN / JA）

> ステータス: 直接入力ドラフト（公開サイト反映前）。公開日・タグ・URL・SHA-256等の実値はすべて `null` トークンのまま維持しています。

---

## English — Website News / Announcement

### Headline
**pgextwin {{CLI_RELEASE_TAG}} Public Release — 63 Windows x64 Extensions for PostgreSQL 15–19**

### Published Date
`{{RELEASE_DATE}}`

### Body
**pgextwin** is now publicly available (`{{CLI_RELEASE_TAG}}`), offering prebuilt Windows x64 PostgreSQL extension packages alongside a standalone CLI (`pgextwin.exe`, version `{{CLI_VERSION}}`) verified through a signed catalog feed.

- **Coverage**: 63 extensions across 296 version slots targeting PostgreSQL 15, 16, 17, 18, and 19 on Windows x64.
- **Verified workflow**: Use `pgextwin` (`list`, `download`, `verify`, `install`) with the signed catalog feed (`{{SIGNED_FEED_URL}}`) to inspect and install extensions reproducibly.
- **Non-included extensions**: 29 extensions that are not included in this catalog are documented on our dedicated Non-Included page, listing each exclusion reason, last checked date, and upstream official link.
- **Licensing & NOTICE**: Every distributed package has verified license and third-party NOTICE documentation.
- **Support & Security**: Community questions and feedback are hosted on GitHub Discussions (`{{DISCUSSIONS_URL}}`). Security vulnerabilities are accepted exclusively via GitHub Private Vulnerability Reporting (`{{SECURITY_ADVISORY_URL}}`, best-effort initial response within 7 days). Planned deprecations are announced 90 days in advance except in urgent security cases.

Download `pgextwin.exe` (`{{CLI_EXE_URL}}`, SHA-256: `{{CLI_SHA256}}`) from the official Release page (`{{CLI_RELEASE_DOWNLOAD_URL}}`) or browse the full English/Japanese documentation on `https://pgextwin.github.io/catalog/`.

---

## 日本語 — Website お知らせ文

### 見出し
**pgextwin {{CLI_RELEASE_TAG}} 正式公開 — PostgreSQL 15–19（Windows x64）向け 63拡張・296枠を提供開始**

### 公開日
`{{RELEASE_DATE}}`

### 本文
Windows x64 版 PostgreSQL 向け拡張機能パッケージおよび署名検証付き CLI（`pgextwin.exe`、`{{CLI_VERSION}}`）を提供する **pgextwin**（`{{CLI_RELEASE_TAG}}`）を正式公開しました。

- **収録範囲**: Windows x64 版 PostgreSQL 15・16・17・18・19 向けの **63拡張・296枠** を収録しています。
- **署名フィード検証付き CLI**: `pgextwin` の `list` / `download` / `verify` / `install` により、署名済み統合カタログフィード（`{{SIGNED_FEED_URL}}`）に基づく検証付き導入が行えます。
- **非収録29件の公開ページ**: 未収録の29件についても専用ページで理由・最終確認日・公式リンクを明示しています。
- **ライセンス・NOTICE**: 全収録配布物のライセンスおよびサードパーティ NOTICE を確認済みです。
- **サポート・セキュリティ窓口**: ご質問やご要望は GitHub Discussions（`{{DISCUSSIONS_URL}}`）、セキュリティ報告は GitHub Private Vulnerability Reporting（`{{SECURITY_ADVISORY_URL}}`、初回応答 7日以内ベストエフォート）へ集約しています（個人メールアドレスは非公開）。計画的廃止は原則 90日前に告知します（緊急のセキュリティ対応を除く）。

`pgextwin.exe`（`{{CLI_EXE_URL}}`、SHA-256: `{{CLI_SHA256}}`）は公式 Release ページ（`{{CLI_RELEASE_DOWNLOAD_URL}}`）から取得できます。詳細は公式サイト（`https://pgextwin.github.io/catalog/`）の英語・日本語ドキュメントをご覧ください。
