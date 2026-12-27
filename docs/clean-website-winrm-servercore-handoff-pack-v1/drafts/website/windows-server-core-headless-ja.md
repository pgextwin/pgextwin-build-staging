# Windows Server Core（ヘッドレス・コンソール）運用ガイド

最終更新日: {{LAST_UPDATED_DATE}}

Windows Server Core はエクスプローラーやデスクトップブラウザを持たない最小構成のサーバー環境です。`pgextwin` は GUI に一切依存しない純粋なコマンドラインツールであるため、Server Core のコンソール運用へそのまま組み込めます。

## Server Core への CLI バイナリ配置

管理用ワークステーションで {{DOWNLOAD_PAGE_URL}} から `pgextwin` を入手し、組織のリリース確認手順で整合性を確認したうえで、Server Core ホスト（例: `C:\tools\pgextwin\`）へ配置します。コンソールから動作を確認してください。

```powershell
C:\tools\pgextwin\pgextwin.exe --version
C:\tools\pgextwin\pgextwin.exe list --help
```

## コンソール完結の検索・ステージング・検証

カタログ検索・ダウンロード・オフライン検証はすべて Server Core 上の PowerShell またはコマンドプロンプトから実行できます。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json > C:\staging\catalog-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\staging\pg17-x64-core01
pgextwin verify C:\staging\pg17-x64-core01 --json > C:\staging\verify-pg17-x64-core01.json
```

`--json` 出力をローカルファイルへリダイレクトしておくと、コンソール上で確認しやすいだけでなく、管理端末へ回収してレビューする際にも便利です。

## Server Core 運用時の主要ルール

- **新規出力フォルダ**: `--output DIR` は既存親ディレクトリ配下の新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）である必要があります。
- **`standalone` ツールの分離**: `standalone` ツールは数値の `--pg MAJOR`（`15`〜`19`）を指定しない場合にのみ含まれます。
- **自動インストールなし**: `pgextwin` はソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL 設定・データベースの変更を一切行いません。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
