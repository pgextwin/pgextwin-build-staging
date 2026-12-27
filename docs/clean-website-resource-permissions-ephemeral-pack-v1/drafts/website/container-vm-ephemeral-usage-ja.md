# コンテナ・VM・一時環境利用ガイド（Container, VM, and Ephemeral Environment Usage Guide）

このガイドでは、Windows 仮想マシン（VM）、Windows コンテナ、および使い捨ての開発・検証環境において **pgextwin** を再現可能に活用する手順を説明します。

## 再現可能なプロビジョニングパターン

`pgextwin` は永続的な設定ファイルやレジストリ状態を前提としないため、一時的な Windows イメージや VM テンプレートへ簡潔に組み込めます。

1. **イメージ構築時または外部での事前ステージング**: 既存の親ディレクトリ配下へ新しい ASCII フォルダ名を指定して `pgextwin download ... --output <DIR> --json` を実行し、続いて `pgextwin verify <DIR> --json` で検証します。
2. **検証済みバンドルの受け渡し**: ダウンロードファイル・レシート・署名付きフィード証跡を含むディレクトリ一式を改変せずに Windows VM やコンテナイメージへマウントまたはコピーし、必要に応じてコピー後にも `pgextwin verify <DIR> --json` を再実行します。
3. **PostgreSQL 配置工程の分離**: `pgextwin verify` が終了コード `0` を返した後に、VM やイメージ構築スクリプト側で PostgreSQL への配置手順を実施します。

## 一時環境向けステージングスクリプト例

```powershell
$parent = "C:\stage"
New-Item -ItemType Directory -Force -Path $parent | Out-Null

$bundle = Join-Path $parent "pg17_x64_ephemeral"
pgextwin download <NAME> --pg 17 --arch x64 --output $bundle --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

pgextwin verify $bundle --json
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
```

## 一時環境でよくある注意点

- **マウント先の再利用**: `--output DIR` には既存フォルダを指定できないため、ビルドごとに一意なフォルダ名を生成するか、実行前に親ディレクトリ内の古いフォルダを整理してください。
- **メジャーバージョンのずれ防止**: VM やコンテナイメージ内の PostgreSQL と一致するよう、数値の `--pg MAJOR`（`15`〜`19`）と `--arch`（`x64` または `x86`）を明示固定してください。
- **スタンドアロンツールの扱い**: `standalone` ツールは数値の PostgreSQL メジャーバージョンを指定しない場合にのみ含まれる点に注意してください。

## 関連ガイド

- CI/CD パイプライン統合ガイド: `{{CICD_PIPELINE_GUIDE_URL}}`
- オフライン・エアギャップ持ち込み手順: `{{OFFLINE_AIRGAPPED_GUIDE_URL}}`
- リソース管理・ストレージ計画ガイド: `{{RESOURCE_MANAGEMENT_GUIDE_URL}}`
- Windows での複数 PostgreSQL バージョン管理: `{{MULTI_VERSION_PG_GUIDE_URL}}`
