# トラブルシューティング — pgextwin（Windows x64）

[English](troubleshooting-en.md)

> Phase B 公開切替向け下書き（`{{SITE}}ja/troubleshooting/`）。`tools/registry-v1/README.md`（`74edabec2c13`）に基づいています。

## CLI 取得・検証時のエラー

### `pgextwin download` で出力フォルダが拒否される
- `--output DIR` は、**既存の親ディレクトリ配下の新しいフォルダ名**である必要があります。
- フォルダ名には ASCII 英数字・ハイフン（`-`）・アンダースコア（`_`）のみを使用し、Windows 予約デバイス名（`CON`、`NUL`、`PRN`、`AUX`、`COM1`、`LPT1` 等）を避けてください。

### パッケージが見つからない／セレクタ指定エラー（`--pg` / `--arch` / `--origin`）
- PostgreSQL 紐づけ拡張の単体取得には `--pg MAJOR`（15〜19）が必須です。一方、`standalone` パッケージでは数値の `--pg MAJOR` を指定できません。
- 一括取得（`--all`）では `--arch x64|x86|all` および `--origin` の明示が必要です。
- 正確なパッケージ名・`origin`・対応アーキテクチャは `pgextwin list --query <name> --json` で確認してください。

### `pgextwin verify DIR` が失敗する
- 取得が途中で中断された場合、レシートと署名付きフィード証明は出力されません。新しい出力ディレクトリで `pgextwin download` を再実行してください。
- ウイルス対策ソフトによる隔離や手動編集で `DIR` 内のファイルが変更されていないか確認してください。

## PostgreSQL 読み込み時のエラー

### `ERROR: could not load library ...` や DLL 不足が出る
- 取得したパッケージがご利用中の PostgreSQL メジャーバージョン（15〜19）および `x64` に一致しているか確認してください。
- 検証済みアーカイブに同梱されている依存 DLL も漏らさず配置したか確認してください。
- `postgresql.conf` の `shared_preload_libraries` への追記と PostgreSQL サービス再起動が必要な拡張でないか、アーカイブ内の README を確認してください。

## 解決しない場合

- **CLI・カタログの不具合**: `{{CATALOG_ISSUES_URL}}`
- **ビルド・パッケージの不具合**: `{{BUILD_ISSUES_URL}}`
- **質問・相談**: `{{DISCUSSIONS_URL}}`
- **セキュリティ脆弱性**: 公開 Issue には投稿せず、`SECURITY_ja.md` に従ってください。
