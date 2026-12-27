# 相互運用性ガイド（Interoperability）

`pgextwin` パッケージおよび CLI 1.0（`{{CLI_RELEASE_VERSION}}`）を Windows 版 PostgreSQL や自動化ツールと組み合わせる際の整合・連携境界を説明します。

## 1. PostgreSQL メジャーバージョンの ABI 結合

PostgreSQL 拡張機能の DLL は特定の PostgreSQL メジャーバージョン（`15`〜`19`）向けにビルドされています。`--pg MAJOR` は必ず対象サーバーのメジャーバージョンと一致させ、別メジャー向け DLL を混在配置しないでください。

## 2. アーキテクチャ一致（`x64` / `x86`）

`--arch`（`x64` または `x86`）は PostgreSQL サーバー本体のアーキテクチャと厳密に一致させてください。`pgextwin verify DIR` は **アーキテクチャフィルタなしでフォルダ全体** を検証するため、出力フォルダをアーキテクチャ単位で分けておくと誤配置を防止できます。

## 3. 配布元境界（`central` / `external` / `standalone`）

- PostgreSQL 紐づきの `central` / `external` パッケージを単体取得（`pgextwin download NAME`）する場合は数値の `--pg MAJOR` が必須です。
- `standalone` ツールは特定の PostgreSQL メジャーに依存せず、数値の `--pg MAJOR` を指定しない場合のみ `pgextwin list` / `pgextwin download` の対象になります。

## 4. 自動化・CI ツールとの相互運用（`--json`）

PowerShell・CI/CD ランナー・構成管理ツールからは、`pgextwin list`・`pgextwin download`・`pgextwin verify DIR` に `--json` を付けて連携し、`pgextwin verify DIR --json` の正常終了（終了コード 0）を配置前の必須ゲートとしてください（API リファレンス: `{{API_REFERENCE_URL}}`、対応表: `{{COMPATIBILITY_URL}}`）。
