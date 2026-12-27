# pgextwin カタログ

> `pgextwin/catalog`（ID `1512723737`, ベースライン `0d3ccb8b4a25d1570df64ccdd1477a4a6690c2e7`）の Phase B 公開切替向け冒頭下書きです。現行 `README_ja.md` の「非公開プレビュー」見出しを公開後に差し替え、既存の検証済み `## 非収録`（29件）セクションはそのまま保持してください。

Windows x64 向け PostgreSQL 15〜19 拡張機能アーカイブを検索・検証・導入するためのカタログおよびコマンドラインツールです。[English](README.md)

## 概要

- **Webサイト**: [pgextwin カタログ]({{SITE}}ja/)
- **CLIコマンド**: `list` / `download` / `verify` / `install`（JSON出力と終了コードの仕様は [CLI契約](tools/registry-v1/README.md) を参照）
- **中央ビルドと外部提供パッケージの区別**: 署名付きカタログ上で、`pgextwin/build` による中央ビルドと外部提供元によるオリジナル配布物を明確に区別します。
- **非収録項目**: 審査の結果、本カタログに収録しない29件については理由・確認状況・公式リンクを別枠で明示しています。

## クイックスタート（Phase B 公開後）

1. GitHub Releases から `pgextwin.exe`（`{{CLI_VERSION}}`）を取得し、SHA-256（`{{CLI_SHA256}}`）を検証します。
2. `pgextwin list` で利用中の PostgreSQL メジャーバージョン（15〜19）に対応する拡張機能を確認します。
3. `pgextwin download` / `pgextwin verify` / `pgextwin install` を用い、導入前にチェックサムと署名を検証します。

<!-- catalog-clean-candidate@0d3ccb8b の検証済み ## 非収録（29件）セクションをこの下にそのまま保持 -->
