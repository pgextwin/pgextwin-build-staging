# X（旧Twitter）向け告知文・スレッド分割案（EN / JA）

> ステータス: 直接入力ドラフト（実投稿前）。単独短文およびスレッド各投稿は、280字以内を目安に設計しています。実値トークン（`{{...}}`）は未置換のまま維持しています。

---

## English — Single Post (<= 280 chars)

```text
pgextwin {{CLI_RELEASE_TAG}} is live!
63 Windows x64 PostgreSQL 15-19 extensions (296 slots), CLI {{CLI_VERSION}} (list/download/verify/install), and signed feed verification.
Site: https://pgextwin.github.io/catalog/
Release: {{CLI_RELEASE_DOWNLOAD_URL}}
#PostgreSQL #Windows
```

## English — Thread Split Proposal (3 posts, each <= 280 chars)

### Post 1/3
```text
1/3 pgextwin {{CLI_RELEASE_TAG}} is officially out ({{RELEASE_DATE}}): Windows x64 builds of 63 PostgreSQL 15-19 extensions (296 version slots) with license & NOTICE verification.
Catalog & docs (EN/JA): https://pgextwin.github.io/catalog/
```

### Post 2/3
```text
2/3 CLI {{CLI_VERSION}} (pgextwin.exe) handles list, download, verify, and install using our cryptographically signed catalog feed ({{SIGNED_FEED_URL}}).
Release & SHA-256: {{CLI_RELEASE_DOWNLOAD_URL}}
```

### Post 3/3
```text
3/3 We also document 29 non-included extensions on a dedicated page with reasons, last checked dates, and official links.
Feedback -> GitHub Discussions: {{DISCUSSIONS_URL}}
Security -> Private Vulnerability Reporting: {{SECURITY_ADVISORY_URL}}
```

---

## 日本語 — 単独短文（280字以内目安）

```text
pgextwin {{CLI_RELEASE_TAG}} を正式公開しました！
PostgreSQL 15–19（Windows x64）向け 63拡張・296枠と、署名フィード検証付き CLI {{CLI_VERSION}}（list/download/verify/install）を提供しています。
公式サイト: https://pgextwin.github.io/catalog/
Release: {{CLI_RELEASE_DOWNLOAD_URL}}
#PostgreSQL #Windows
```

## 日本語 — スレッド分割案（3投稿・各280字以内目安）

### 投稿 1/3
```text
1/3 pgextwin {{CLI_RELEASE_TAG}} を正式公開しました（{{RELEASE_DATE}}）。
Windows x64 版 PostgreSQL 15–19 向けの 63拡張・296枠をライセンス・NOTICE確認済みで配布しています。
公式サイト（EN/JA）: https://pgextwin.github.io/catalog/
```

### 投稿 2/3
```text
2/3 CLI {{CLI_VERSION}}（pgextwin.exe）は署名済みカタログフィード（{{SIGNED_FEED_URL}}）を使い、list / download / verify / install まで一貫して検証付きで実行できます。
Release・SHA-256: {{CLI_RELEASE_DOWNLOAD_URL}}
```

### 投稿 3/3
```text
3/3 非収録29件も別ページで理由・最終確認日・公式リンクを明示しています。
ご質問は GitHub Discussions（{{DISCUSSIONS_URL}}）、セキュリティ報告は Private Vulnerability Reporting（{{SECURITY_ADVISORY_URL}}・初回応答7日以内目安）へお願いします。
```
