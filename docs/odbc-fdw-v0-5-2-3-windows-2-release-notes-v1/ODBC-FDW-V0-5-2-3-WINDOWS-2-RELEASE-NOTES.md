# `odbc_fdw` `v0.5.2.3-windows.2` EN/JA リリースノート文面（公開前ドラフト）

- **位置づけ**: `odbc_fdw` 自前フォーク更新（`v0.5.2.3-windows.2`、PG15–19）の公開前リリースノート直接入力。正式公開・署名・カタログ反映・上流送信は未実施（親分子 `odbc_fdw` 正式収録更新 `0/1` は不変）。
- **カバー範囲**:
  - EN/JA リリースノートタイトル・本文（公開前ドラフト明示バナー付き）
  - 取得元切替（`CartoDB/odbc_fdw` `dfb157dbf7` → `ShutenOishi/odbc_fdw` `626e73e9fa`）、`pg18-compat.patch` 削除、PG15–19 対応、`LICENSE` 不変（SHA-256 記載）、Windows ODBC Driver Manager 前提
  - 正式リリース時のみ差し替えるプレースホルダ一覧（公開日・URL・PG15–19 署名済み ZIP SHA-256）

## English Release Note (Pre-Publication Draft)

**Title**: [Draft] odbc_fdw v0.5.2.3-windows.2 — Maintained Fork Source Update (PostgreSQL 15–19, Windows x64)

[DRAFT — Pre-Publication Release Note]
This release note is a pre-publication draft for `odbc_fdw` (`v0.5.2.3-windows.2`). Formal signing, asset checksum publication, and catalog registration are pending final release execution.

## Summary
- **Maintained fork source switch**: Switches the Windows x64 build source from the archived `CartoDB/odbc_fdw` repository (`dfb157dbf75c41381687608caf8fd35e2f973493`) to the maintained `ShutenOishi/odbc_fdw` fork (`626e73e9fa01b502ab18effa345309e89fd1217f`).
- **Version & PostgreSQL compatibility**: Extension version remains `0.5.2.3` (SQL `default_version`: `0.5.2`), targeting PostgreSQL 15–19 on Windows x64 (packaging revision `windows.2`, superseding `v0.5.2.3-windows.1`).
- **Compatibility & patch cleanup**: Integrates PostgreSQL 17/18 compatibility and security fixes directly from the maintained fork, removing the separate local `pg18-compat.patch`.
- **License & NOTICE**: Upstream `LICENSE` bytes are unchanged (SHA-256: `faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4`), with per-major NOTICE bundles included.
- **Runtime prerequisite**: No `shared_preload_libraries` entry is required; an appropriate Windows ODBC driver configured in the Windows ODBC Driver Manager is required for your target external database.

## Pre-Publish Placeholders (Swap at Formal Release Only)
- Release date (UTC): `{{RELEASE_DATE_UTC}}`
- Release tag URL: `{{RELEASE_TAG_URL}}`
- Catalog page: `{{CATALOG_PUBLIC_URL}}`
- Signed ZIP SHA-256 (PG15–19): `{{PG15_ZIP_SHA256}}`, `{{PG16_ZIP_SHA256}}`, `{{PG17_ZIP_SHA256}}`, `{{PG18_ZIP_SHA256}}`, `{{PG19_ZIP_SHA256}}`


## 日本語リリースノート（公開前ドラフト）

**件名**: 【ドラフト】odbc_fdw v0.5.2.3-windows.2 — 保守フォーク取得元切替更新（PostgreSQL 15–19・Windows x64）

【ドラフト — 公開前リリースノート】
本リリースノートは `odbc_fdw`（`v0.5.2.3-windows.2`）の公開前ドラフトです。正式署名・アセット SHA-256 確定・カタログ反映は正式公開手続き完了後に実施します。

## 主な変更点
- **保守フォークへの取得元切替**: Windows x64 ビルドの取得元を、アーカイブ済みの `CartoDB/odbc_fdw`（`dfb157dbf75c41381687608caf8fd35e2f973493`）から、保守継続中のフォーク `ShutenOishi/odbc_fdw`（`626e73e9fa01b502ab18effa345309e89fd1217f`）へ切り替えました。
- **バージョン・対応 PostgreSQL 枠**: 拡張バージョンは `0.5.2.3`（SQL `default_version`: `0.5.2`）のまま、Windows x64 向け PostgreSQL 15–19（パッケージ改訂 `windows.2`、`v0.5.2.3-windows.1` からの更新）を対象とします。
- **互換修正・パッチ整理**: PostgreSQL 17/18 互換修正およびセキュリティ修正がフォーク本体へ取り込まれたため、従来の個別パッチ `pg18-compat.patch` を削除しました。
- **ライセンス・NOTICE**: 元の `LICENSE` ファイルはバイト単位で不変（SHA-256: `faf8bd06943733f181eb43eed094b3717470c8a6b2fb8c378628e26a7ef2a2c4`）であり、各 PostgreSQL メジャー版向けの NOTICE を同梱します。
- **実行前提**: `shared_preload_libraries` の設定は不要です。接続先データベースに対応する Windows ODBC ドライバーを Windows ODBC Driver Manager に導入して利用します。

## 公開直前の差し替え項目（正式リリース時のみ確定値へ置換）
- 公開日（UTC）: `{{RELEASE_DATE_UTC}}`
- リリースタグ URL: `{{RELEASE_TAG_URL}}`
- カタログページ: `{{CATALOG_PUBLIC_URL}}`
- 署名済み ZIP SHA-256（PG15–19）: `{{PG15_ZIP_SHA256}}`, `{{PG16_ZIP_SHA256}}`, `{{PG17_ZIP_SHA256}}`, `{{PG18_ZIP_SHA256}}`, `{{PG19_ZIP_SHA256}}`

