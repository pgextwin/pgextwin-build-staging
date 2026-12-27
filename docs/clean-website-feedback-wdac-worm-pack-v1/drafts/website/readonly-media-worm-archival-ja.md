# 読み取り専用メディア（ISO / WORM）保管・オフライン検証ガイド

最終更新日: {{LAST_UPDATED_DATE}}

長期的な再現性確保や統制記録のために検証済み PostgreSQL 拡張機能バンドルを保管する場合、ISO イメージ・WORM（Write-Once-Read-Many）ストレージ・ライトプロテクト付き媒体などの読み取り専用メディアが活用されます。本ガイドでは、`pgextwin` のバンドルを安全にアーカイブ・検証する手順を説明します。

## 検証済みステージングフォルダからの不変アーカイブ作成

1. ローカル NTFS 上の新規 ASCII フォルダ `--output DIR`（Windows 予約デバイス名不可）へ取得し、ローカルで検証します。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-stage\archive-pg17-x64-01
pgextwin verify C:\pgextwin-stage\archive-pg17-x64-01 --json
```

2. `archive-pg17-x64-01` ディレクトリ全体（全ダウンロードファイル・完了レシート・署名付きカタログフィード証跡 `pgextwin.catalog.feed/v1` を含む）を、ファイルの追加・削除・改名を一切行わずに ISO イメージまたは WORM 保管領域へ格納します。
3. 将来のオフライン検証が外部通信に依存しないよう、{{DOWNLOAD_PAGE_URL}} から入手した対応する `pgextwin.exe` バイナリ本体と `pgextwin --version` の記録も併せて保管してください。

## 読み取り専用マウント上での直接オフライン検証

`pgextwin verify DIR` は、アーキテクチャフィルタなし・外部ネットワーク通信なしでディレクトリ全体を読み取り専用で検証します。ISO をマウント（例: `E:\`）または読み取り専用媒体を接続した状態でそのまま実行できます。

```powershell
pgextwin verify E:\archive-pg17-x64-01 --json
```

`pgextwin verify` は `DIR` 内への書き込みを行わないため、読み取り専用メディア上でも問題なく実行でき、対象ホストへ複製する前に媒体破損やビット反転がないことを確認できます。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
