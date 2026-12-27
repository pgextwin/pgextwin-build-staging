# Windows ディスククォータ・空き容量不足および中断リカバリガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

企業の Windows ワークステーションや共有ステージングサーバーでは、ユーザー単位の NTFS ディスククォータやボリューム空き容量の上限が設定されていることが一般的です。`pgextwin download`—特に一括取得の `pgextwin download --all`—の途中で容量不足やクォータ超過が発生した場合に、安全かつ確実に復旧するための手順を本ガイドで説明します。

## 2. 中断実行における完了境界の仕組み

`pgextwin` は、途中で中断したダウンロードディレクトリが検証済み成果物と誤認されない設計になっています。

- **全件成功時のみ証跡を出力**: 要求された選択対象すべてが正常完了した場合にのみ、完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡が `--output DIR` へ書き出されます。
- **同一フォルダへの上書き再開なし**: `--output DIR` は既存親ディレクトリ配下の**新規フォルダ名**（ASCII 英数字、`-`、`_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` の予約デバイス名は不可）である必要があるため、失敗フォルダへの上書き再開は行いません。
- **システム側への副作用なし**: 実行が中断しても、Windows レジストリ、常駐サービス、外部設定ファイル、PostgreSQL 本体への中途半端な変更は残りません。

## 3. 一括取得前の空き容量・NTFS クォータ確認

ダウンロード開始前にドライブの空き容量とクォータ設定を確認し、`pgextwin list --json` で取得対象を事前把握します。

```powershell
Get-PSDrive -Name D | Select-Object Name, Used, Free
fsutil quota query D:
pgextwin list --origin central --pg 17 --arch x64 --category extensions --json
```

`pgextwin download --all` を実行する場合は、不要なパッケージを避けるため `--origin`、`--arch`、`--pg`（`15`–`19` または `all`）、`--category`（`extensions` / `spatial` / `tools` / `drivers`）を明示してください。なお、`standalone` ツールは数値の `--pg MAJOR` を指定しない場合にのみ含まれます。

## 4. 未完了ステージングディレクトリの切り分け

容量不足やクォータエラーにより非 0 終了コードで中断した場合:

1. 正式な記録が必要な場合は中断フォルダへ `pgextwin verify DIR --json` を実行します（完了レシート・署名済みフィード証跡の欠如または不完全ファイルにより失敗します）。
2. 中断フォルダ内のファイルは決して PostgreSQL ホストへ配備・昇格させないでください。

## 5. クリーンな復旧手順

1. 中断したステージングディレクトリを完全に削除し、空き容量とクォータを解放する。
2. 追加の空き容量を確保するか、クォータ上限の引き上げを申請する（`{{STORAGE_QUOTA_REQUEST_CHANNEL}}`）。
3. **新しいフォルダ名**の `--output DIR` を指定して `pgextwin download` を再実行し、`pgextwin verify DIR --json` で整合性を確認する。

```powershell
pgextwin --version
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\stage\pg17_x64_retry02 --json
pgextwin verify D:\stage\pg17_x64_retry02 --json
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検証します。

## 6. 運用チェックリスト

- `--all` 一括取得の前にドライブ空き容量と NTFS クォータを確認する。
- `pgextwin verify DIR --json` に通らないディレクトリは使い捨てとみなし完全に削除する。
- 再実行時は必ず新規の `--output DIR` フォルダ名を指定する。
- 取得対象を絞るフィルタオプションは `pgextwin COMMAND --help` で確認する。
