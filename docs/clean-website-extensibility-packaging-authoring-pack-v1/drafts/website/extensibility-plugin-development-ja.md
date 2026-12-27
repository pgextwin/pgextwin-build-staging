# 拡張性・プラグイン開発ガイド（Extensibility and Plugin Development Guide）

このガイドでは、Windows 自動化ワークフローにおける **pgextwin** の拡張・連携方法と、CLI 1.0 契約におけるプラグイン機構の境界を説明します。

## プロセス内プラグインではなく外部連携を前提とする設計（CLI 1.0 境界）

**pgextwin** CLI 1.0 契約では、CLI バイナリ自身にプロセス内プラグインローダー、動的フック API、またはプラグイン用サブコマンドは含まれていません（サポートされるコマンドは `list`・`download`・`verify`・`COMMAND --help`・`--version` のみです）。将来のメジャー版で公式 CLI プラグイン API が提供されるかどうかは現時点で**未確認**です。

検証ツール内部へ第三者コードを読み込む代わりに、`pgextwin` は外部スクリプトやオーケストレーションツールと安全に組み合わせて拡張できる設計を採用しています。

- **`--json` 構造化出力**: `pgextwin list`、`pgextwin download`、`pgextwin verify` は機械可読な JSON を出力するため、PowerShell・Python・.NET・CI ラッパーから決定論的に結果を処理できます。
- **厳格な終了ステータス判定**: 外部ラッパーは終了コード `0` と非ゼロをゲートとして、組織固有の配置工程へ進むか判断します。
- **非侵襲な分離**: ファイル配置・サービス再起動・SQL 実行を `pgextwin` の外に保つことで、`pgextwin verify DIR` の検証保証を損ないません。

## 安全な外部ラッパーの構築ポイント

`pgextwin` を呼び出す社内ラッパーや補助ツールを実装する際は、次の原則を守ってください。

1. `--origin`・`--pg`・`--arch`・`--output`・`--json` を明示指定して呼び出します。
2. `--output DIR` には既存の親ディレクトリ配下で新規の ASCII フォルダ名（英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を毎回生成します。
3. `pgextwin verify <DIR> --json` を実行し、非ゼロ終了時は直ちに後続処理を中断します。
4. PostgreSQL インスタンスへの配置やチケットシステムへの記録などの独自処理は、ステージングディレクトリを改変せず監査済みの外部ラッパー側で実行してください。

## 関連ガイド

- PowerShell・シェル連携パターン: `{{POWERSHELL_SHELL_GUIDE_URL}}`
- 終了ステータスと JSON 出力の契約: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- カスタム拡張パッケージングの概要: `{{CUSTOM_PACKAGING_GUIDE_URL}}`
- Windows 向け拡張作者ガイド: `{{EXTENSION_AUTHORING_GUIDE_URL}}`
