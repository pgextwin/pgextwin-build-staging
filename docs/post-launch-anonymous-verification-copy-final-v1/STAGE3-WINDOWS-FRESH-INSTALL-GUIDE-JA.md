# 第3段階：クリーンな Windows x64 向け新規インストール・動作確認案内（JA）

- **検証環境**: クリーンな Windows x64 ホスト（`{{WINDOWS_E2E_HOST_OS_BUILD}}`）および使い捨てのローカル PostgreSQL（15〜19、検証版: `{{WINDOWS_E2E_PG_VERSION_TESTED}}`）
- **CLI リリース**: `{{CLI_RELEASE_TAG}}`（`{{CLI_VERSION}}`） | バイナリ: `{{CLI_EXE_URL}}` | SHA-256: `{{CLI_SHA256}}`

## 非侵襲 CLI の動作範囲

`pgextwin` は検証済み CLI 1.0 契約（`pgextwin list`・`pgextwin download`・`pgextwin verify`・`pgextwin --version`・`pgextwin COMMAND --help`）に従い、指定した新規 `--output DIR` への取得と検証のみを行います。PostgreSQL 本体、Windows サービス、Windows レジストリ、外部設定ファイル、独自の `PGEXTWIN_*` 環境変数は一切変更・依存しません。

## 新規 E2E 確認手順（`S3-1`〜`S3-5`）

1. **CLI 取得とハッシュ照合（`S3-1`）**: 新規一時フォルダへ `{{CLI_EXE_URL}}` を取得し、`Get-FileHash .\pgextwin.exe -Algorithm SHA256` が `{{CLI_SHA256}}` と一致すること、および `.\pgextwin.exe --version` が `{{CLI_VERSION}}` と一致することを確認します。
2. **匿名カタログ一覧取得（`S3-2`）**: `.\pgextwin.exe list --origin central --pg 17 --arch x64`（`--pg` は `{{WINDOWS_E2E_PG_VERSION_TESTED}}` に合わせる）を実行し、終了コード `0` を確認します。
3. **ダウンロードとオフライン検証（`S3-3`）**: 代表拡張 1 件以上を新規出力先へ取得し、ローカル検証します。
   ```powershell
   .\pgextwin.exe download <extension> --origin central --pg <major> --arch x64 --output C:\pgextwin-verify\run01
   .\pgextwin.exe verify C:\pgextwin-verify\run01
   ```
   双方とも終了コード `0` であることを確認します。
4. **PostgreSQL ロード確認（`S3-4`）**: 検証済みファイルを `C:\pgextwin-verify\run01` から使い捨てローカル PostgreSQL へ配置し、`psql` で `CREATE EXTENSION <extension>;` および `\dx` を実行して DLL / ABI エラーがないことを確認します。
5. **原状復帰確認（`S3-5`）**: `DROP EXTENSION <extension>;` を実行したうえで配置ファイルと一時フォルダ `C:\pgextwin-verify\run01` を削除し、残骸 `0` 件で原状復帰できることを確認します。

## 合格基準と停止条件

- **合格**: CLI ハッシュ・バージョン一致、`list` / `download` / `verify` すべて終了コード `0`、`CREATE EXTENSION` / `DROP EXTENSION` 成功、原状復帰後の残骸 `0` 件。
- **停止条件**: ハッシュ不一致、検証エラー、DLL/ABI ロード失敗、または原状復帰時の残骸が残った場合は、是正および再検証 PASS まで SEO 提出・公開告知を停止します。
