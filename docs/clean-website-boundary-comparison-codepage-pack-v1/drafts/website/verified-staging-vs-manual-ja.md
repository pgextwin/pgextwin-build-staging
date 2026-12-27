# なぜ `pgextwin` か: 検証済みステージングと手動ダウンロードの比較

最終更新日: {{LAST_UPDATED_DATE}}

Windows で PostgreSQL 拡張機能を導入する際、各プロジェクトの配布ページから ZIP ファイルを個別に手動ダウンロードして運用するチームは少なくありません。本ガイドでは、手動ダウンロード運用と `pgextwin` の署名付きカタログ・ステージング運用の違いを事実ベースで整理します。

## PostgreSQL メジャー横断の探索と一貫性

- **手動ダウンロード**: PostgreSQL `15`〜`19` や `x64`/`x86` 向けビルドの有無を各配布サイトで個別に調べ、URL を手作業で管理する必要があります。
- **`pgextwin` 運用**: `pgextwin list` により単一の署名付きカタログフィード（`pgextwin.catalog.feed/v1`）を `--query`・`--origin`・`--pg`・`--arch`・`--category` で一貫して絞り込め、`--json` で機械処理できます。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
```

## 整合性検証と完了レシート

- **手動ダウンロード**: チェックサム形式が配布元ごとに異なり、ハッシュ未掲載のアーカイブや途中失敗したファイルが同じフォルダに混在しがちです。
- **`pgextwin` 運用**: `pgextwin download` は元バイト列を再照合し、選択全体が成功した場合にのみ完了レシートと署名付きフィード証跡を新規 `--output DIR` に書き出します。その後はオフライン環境でも、任意のホストからディレクトリ全体を検証できます。

```powershell
pgextwin verify .\stage-pg17-x64
```

## 稼働中 PostgreSQL サーバーとの安全な分離

手動 ZIP 展開と `pgextwin` はいずれも PostgreSQL を自動変更しませんが、`pgextwin` は設計レベルで以下の安全策を備えています。

- ソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL データベースへの接触を一切行わない。
- `--output DIR` は既存ディレクトリおよび Windows 予約デバイス名を拒否し、誤上書きを防止する。
- 外部設定ファイルや独自環境変数（`PGEXTWIN_*`）を不要とし、実行ごとの再現性を保ちやすい。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
