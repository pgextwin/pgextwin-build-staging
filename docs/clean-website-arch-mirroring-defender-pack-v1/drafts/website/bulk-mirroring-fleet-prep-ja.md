# 一括ミラーリングとフリート配布準備ガイド

最終更新日: {{LAST_UPDATED_DATE}}

複数の Windows PostgreSQL サーバーを運用するチームでは、ステージング用ホストで拡張機能バイナリを一括ダウンロード・検証し、検証済みディレクトリを社内配布基盤へ展開する運用が一般的です。本ガイドでは `pgextwin` を使った一括ステージング準備の手順を説明します。

## 取得範囲（フィルタ条件）の設計

`pgextwin download --all` では `--origin` と `--arch` の明示指定が必須であり、`--pg` や `--category` で対象範囲を絞り込めます。

- `--origin`: `central` / `external` / `standalone` / `all`
- `--pg`: 数値メジャー（`15`〜`19`）または `all`
- `--arch`: `x64` / `x86` / `all`
- `--category`: `extensions` / `spatial` / `tools` / `drivers`

実行前に同じフィルタ条件で `pgextwin list` を実行し、取得対象の一覧を事前確認してください。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json
```

## 一括ミラー用ディレクトリのステージング

`--output DIR` には既存の親ディレクトリ配下にある新規フォルダを指定します。フォルダ名は ASCII 英数字・`-`・`_` のみで構成し、Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は避けてください。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\mirror-pg17-x64-extensions
```

各ダウンロードファイルは転送後に元バイト列と再照合されます。完了レシートと署名付きフィード証跡（`pgextwin.catalog.feed/v1`）は、選択した全項目の取得が成功した場合にのみ `DIR` へ保存されます。途中で失敗した場合は不完全なディレクトリとして扱い、原因解消後に新しいディレクトリへ再取得してください。

## 社内配布前の検証

フリート配布向けに複製・アーカイブする前に、ステージングホスト上で `pgextwin verify DIR` を実行します。

```powershell
pgextwin verify .\mirror-pg17-x64-extensions
pgextwin verify .\mirror-pg17-x64-extensions --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検査し、全ファイルが完了レシートおよび署名付きフィード証跡と一致することを確認します。

## フリート配布ツールへの引き継ぎ

`pgextwin` は完全に非侵襲であり、ソフトウェアのインストール・アップグレード・アンインストール、PostgreSQL の設定やデータベースの変更は行いません。また外部設定ファイルや独自環境変数（`PGEXTWIN_*`）も使用しません。

複数ホストへ展開する際の推奨フローは次の通りです。

1. 検証済みステージングディレクトリを、完了レシートと署名付きフィード証跡を含めたまま読み取り専用の配布バンドルとしてアーカイブまたは複製する。
2. 転送先ホスト上（または配布パイプライン内）で再度 `pgextwin verify DIR` を実行し、転送時の破損がないことを確認する。
3. メンテナンスウィンドウ内で、組織標準の PostgreSQL 拡張機能展開手順に従って配置する。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
