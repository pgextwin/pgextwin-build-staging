# Phase B Public Release Notes Draft (EN / JA)

- **Status**: DRAFT ONLY — Do NOT publish until G1 owner confirmation, Phase B 2-repo cutover (`#1308` / `#1309`), and formal signing/publication are completed.
- **Deduplication**: Legacy frozen `095ebfc6` release-notes template is in `#1123` (`210a6747`); this file covers the clean `pgextwin/build` (`1512723678`) & `pgextwin/catalog` (`1512723737`) Phase B launch announcement without fabricating unfinalized values.

---

## English Draft (`{{RELEASE_TAG}}` — `{{RELEASE_DATE}}`)

### Highlights

- **Clean repositories published**: `pgextwin/build` and `pgextwin/catalog` are live for Windows x64 PostgreSQL 15, 16, 17, 18, and 19.
- **CLI `{{CLI_VERSION}}`**: Standalone Windows x64 CLI supporting `list`, `download`, `verify`, and `install`.
- **Published package coverage**: `{{PUBLISHED_COMBINATION_COUNT}}` verified extension/PostgreSQL combinations published in this release (planned scope: 63 extensions across 296 combinations), with 29 reviewed non-included items documented separately.

### Verification Metadata (Populate at Release Time Only)

- **Catalog Website**: `{{SITE}}en/`
- **CLI Binary URL**: `{{CLI_EXE_URL}}`
- **CLI Binary SHA-256**: `{{CLI_SHA256}}`
- **Signed Catalog Feed SHA-256**: `{{SIGNED_CATALOG_SHA256}}`

### Licensing & Third-Party Notices

Original pgextwin tooling and documentation are under the PostgreSQL License. All packaged extensions, bundled libraries, and upstream patches retain their respective licenses and third-party notices.

---

## 日本語下書き（`{{RELEASE_TAG}}` — `{{RELEASE_DATE}}`）

### 主な内容

- **clean リポジトリ公開**: Windows x64 向け PostgreSQL 15 / 16 / 17 / 18 / 19 対応の `pgextwin/build` および `pgextwin/catalog` を公開しました。
- **CLI `{{CLI_VERSION}}`**: `list` / `download` / `verify` / `install` に対応した Windows x64 単体 CLI を提供します。
- **公開パッケージ範囲**: 本リリースでは検証済み `{{PUBLISHED_COMBINATION_COUNT}}` 組み合わせを公開しています（計画総枠: 63拡張・296組み合わせ）。審査済み非収録29件はカタログ内で別掲しています。

### 検証用メタデータ（公開時に確定値を差し込み）

- **カタログ Web サイト**: `{{SITE}}ja/`
- **CLI バイナリ URL**: `{{CLI_EXE_URL}}`
- **CLI バイナリ SHA-256**: `{{CLI_SHA256}}`
- **署名付きカタログ SHA-256**: `{{SIGNED_CATALOG_SHA256}}`

### ライセンス・第三者通知

pgextwin 独自のツール・文書には PostgreSQL License を適用します。各拡張機能・同梱ライブラリ・上流由来パッチには、それぞれのライセンス条件および第三者通知が適用されます。
