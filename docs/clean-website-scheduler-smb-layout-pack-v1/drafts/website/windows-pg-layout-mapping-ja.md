# Windows PostgreSQL 配置レイアウト対応ガイド

最終更新日: {{LAST_UPDATED_DATE}}

Windows 環境での PostgreSQL 配置は、標準インストーラによる配置、ポータブル ZIP 展開、複数メジャーバージョンの共存など多岐にわたります。本ガイドでは、`pgextwin` のステージング出力を既存の PostgreSQL ディレクトリ構成へ安全に対応づける考え方を解説します。

## `pgextwin` が PostgreSQL フォルダへ直接書き込まない理由

`pgextwin` は意図的に非侵襲設計を採用しています。

- いずれのコマンドも `Program Files\PostgreSQL\<MAJOR>` や任意の PostgreSQL ルートへファイルをインストール・アップグレード・アンインストールしません。
- `--output DIR` は常に既存親ディレクトリ内の新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を要求します。
- 選択全体が成功した場合にのみ、完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）が `DIR` へ保存されます。

**検証付き取得**と**ホストへの配置**を明確に分離しているため、PostgreSQL の導入方式にかかわらず同じ CLI ワークフローを利用できます。

## 対象レイアウトに合わせたステージング条件の決定

対象の PostgreSQL インスタンスに向けて取得する前に、以下の3点を確認してください。

1. **PostgreSQL メジャーバージョン**（`15`〜`19`）→ PostgreSQL 依存拡張機能では `--pg MAJOR` に指定します。
2. **サーバーバイナリのアーキテクチャ**（`x64` / `x86`）→ `--arch` に指定します。
3. **`standalone` ツール** → 数値の `--pg MAJOR` を指定しない場合のみ対象となるため、別フォルダとして切り分けて取得します。

```powershell
pgextwin list --origin central --pg 17 --arch x64
pgextwin download --all --origin central --pg 17 --arch x64 --output .\stage-pg17-x64
pgextwin verify .\stage-pg17-x64
```

## 複数バージョン共存環境での対応づけポイント

1台の Windows ホストに複数メジャー（例: PostgreSQL 16 と 17）が共存している場合や、インストーラ版とポータブル ZIP 版を併用している場合は、以下を徹底してください。

- `(pg_major, arch)` の組み合わせごとに独立したステージングディレクトリを用意し、異なるメジャー向けバイナリの混在を防ぐ。
- 各 PostgreSQL ルート（お使いの配布形態に応じた `lib`・`share\extension`・`bin` 等）へ配置する前に `pgextwin verify DIR` を再実行する。
- `standalone` ツールは特定の PostgreSQL メジャー配下に混ぜず、独立したツール用ディレクトリで管理する。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
