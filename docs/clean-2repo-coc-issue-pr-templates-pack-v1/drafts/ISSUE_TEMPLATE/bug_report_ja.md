---
name: バグ報告 (JA)
about: Windows x64 ビルド・パッケージ・CLI・カタログの不具合を報告する
title: "[Bug]: "
labels: bug
---

> **セキュリティ上の注意**: 脆弱性はこの公開 Issue に投稿せず、`SECURITY_ja.md` に従ってください。

## 概要
発生した不具合の概要を簡潔に記載してください。

## 実行環境
- **Windows バージョン**: （例: Windows 11 x64 / Windows Server 2022 x64）
- **PostgreSQL バージョン**: （15 / 16 / 17 / 18 / 19 のマイナー版まで）
- **pgextwin CLI バージョン**: `{{CLI_VERSION}}`（該当する場合）
- **拡張機能名・バージョン**:
- **配布区分**: `central` / `external` / `standalone`

## 再現手順
1. 実行したコマンド（`pgextwin list` / `pgextwin download` / `pgextwin verify` / `CREATE EXTENSION ...`）
2. 実際のエラー出力と終了コード
3. 期待した動作

## 検証状況
- `pgextwin verify <DIR>` は成功しましたか？（はい / いいえ / 該当なし）
