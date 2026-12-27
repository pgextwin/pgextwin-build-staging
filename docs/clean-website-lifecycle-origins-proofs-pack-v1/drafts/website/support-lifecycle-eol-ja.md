# サポートライフサイクル・EOL ガイド（Support Lifecycle and End-of-Life Guide）

このガイドでは、**pgextwin** における Windows バイナリの提供範囲と PostgreSQL メジャーバージョンのサポート周期の関係、および End-of-Life（EOL）移行に向けた計画手順を説明します。

## PostgreSQL メジャーバージョンの対象範囲

現行の CLI 1.0 契約において、`pgextwin` は Windows 向けの数値 PostgreSQL メジャーバージョン **`15`〜`19`**（署名付きカタログに記載された `x64`・`x86`）を対象としています。

- **メジャーバージョン単位の厳密な対応**: ある PostgreSQL メジャーバージョン向けにビルドされた拡張バイナリは、別のメジャーバージョンでは利用できません。
- **スロットごとの検証**: 各拡張×各 PostgreSQL メジャーバージョンの提供可否は、Windows ビルド・スモーク検証・ライセンス確認の通過状況に基づきます。基準を満たさないスロットは未収録または `HOLD` として扱われます。
- **個別の EOL 終了日**: 公開前時点での `pgextwin` カタログ各トラックの具体的な終了日は未確認です（正式公開後に `{{DEPRECATION_POLICY_URL}}` および `{{RELEASE_NOTES_URL}}` で確認してください）。

## CLI および署名付きフィードのライフサイクル

- **CLI 1.0 コマンドの安定性**: 主要コマンド（`pgextwin list`、`pgextwin download`、`pgextwin verify`、`pgextwin COMMAND --help`、`pgextwin --version`）は、`{{VERSIONING_POLICY_URL}}` および `{{DEPRECATION_POLICY_URL}}` に定める方針に従います。
- **フィード形式**: 署名付きカタログフィードの現行形式は `pgextwin.catalog.feed/v1` です。将来的な形式変更がある場合は、廃止前に `{{CHANGELOG_URL}}` で案内されます。

## EOL に向けた事前移行計画

1. 各 Windows ホストで利用中の拡張について、移行先メジャーバージョンでの提供状況を `pgextwin list --pg <NEXT_MAJOR> --arch <ARCH> --json` で事前照合します。
2. メンテナンスウィンドウより前に、移行先メジャー向けバンドルを別ディレクトリへ取得し、`pgextwin verify <DIR> --json` で検証を済ませます。
3. 旧 PostgreSQL ホストを退役させる前に、既存環境の検証済みバンドルとレシートを保管ポリシーに沿ってアーカイブします。

## 関連ガイド

- バージョニング方針: `{{VERSIONING_POLICY_URL}}`
- 非推奨方針: `{{DEPRECATION_POLICY_URL}}`
- Windows での複数 PostgreSQL バージョン管理: `{{MULTI_VERSION_PG_GUIDE_URL}}`
- メンテナンスウィンドウ計画: `{{MAINTENANCE_GUIDE_URL}}`
