# Windows NTFS・ReFS・exFAT ステージングファイルシステムガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

Windows のステージングホストや可搬転送ドライブでは、NTFS、ReFS（Resilient File System）、exFAT、あるいは旧来の FAT32 ボリュームが利用されます。本ガイドでは、ファイルシステムの特性が `pgextwin` のステージングディレクトリ、アクセス制御、オフライン検証へ与える影響を整理します。

## 2. pgextwin ステージング向けファイルシステム比較

`pgextwin` は既存親ディレクトリ配下の新規 `--output DIR` へ通常ファイルを書き出すのみで、外部設定ファイル・Windows レジストリ・独自の `PGEXTWIN_*` 環境変数を必要としません。ただし、運用の信頼性確保には下層ファイルシステムの選定が重要です。

| ファイルシステム | NTFS ACL | 大容量ファイル対応 | 推奨用途 |
| --- | --- | --- | --- |
| **NTFS** | あり | あり | ステージングホスト、踏み台サーバー、共有引き渡し領域の標準選択 |
| **ReFS** | あり | あり | Windows Server の長期アーカイブ向けステージングプールに好適 |
| **exFAT** | なし | あり | 一時的な USB 搬送に利用可（転送後に必ず `pgextwin verify` を再実行） |
| **FAT32** | なし | 4 GiB 上限 | ファイルサイズ上限と ACL 欠如のため、一括ステージングには非推奨 |

## 3. 全 Windows ファイルシステム共通のパス・命名規則

対象ボリュームが NTFS・ReFS・exFAT のいずれであっても、`pgextwin download` の `--output DIR` には同一の命名規則が適用されます。

- 既存の親ディレクトリ配下の**新規フォルダ名**であること。
- 使用可能文字は ASCII 英数字、ハイフン（`-`）、アンダースコア（`_`）のみ。
- Windows 予約デバイス名（`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9`）を使用しないこと。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output D:\ntfs_stage\pg17_x64_batch01 --json
pgextwin verify D:\ntfs_stage\pg17_x64_batch01 --json
```

`pgextwin download --all` で一括取得する場合は `--origin` と `--arch` を明示します。なお、`standalone` ツールは数値の `--pg MAJOR`（`15`–`19`）を指定しない場合にのみ含まれます。

## 4. exFAT 可搬ドライブにおける ACL 消失への対処

exFAT は NTFS アクセス制御リスト（ACL）を保持しないため、検証済みフォルダを exFAT の USB メモリへコピーすると読み取り専用 NTFS 権限が失われます。

1. まず NTFS または ReFS ボリューム上で `pgextwin download` と初回の `pgextwin verify DIR --json` を完了させる。
2. `DIR` 一式（取得パッケージ、完了レシート、署名済み `pgextwin.catalog.feed/v1` 証跡）を exFAT ドライブへコピーする。
3. 宛先 Windows ホストの NTFS または ReFS ボリュームへコピーし直し、読み取り専用 NTFS ACL を再設定したうえで、配備前に再度 `pgextwin verify DIR --json` を実行する。

## 5. ファイルシステム間コピー後の整合性検証

`pgextwin verify DIR --json` はアーキテクチャフィルタなしでディレクトリ全体を検証し、完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡に基づく暗号学的整合性を確認します。ファイルシステム間コピーの直後に毎回 `pgextwin verify` を実行することで、切り詰めやウイルス対策ソフトによる干渉、転送漏れを即座に検知できます。

## 6. 運用チェックリスト

- 常設および共有の `pgextwin` ステージングルートには NTFS または ReFS を採用する。
- FAT32 はステージング領域や `--all` 一括取得の保存先として避ける。
- exFAT 可搬メディアを経由した転送後は、毎回 `pgextwin verify DIR --json` を再実行する。
- オフライン環境でコマンド仕様を確認する際は `pgextwin COMMAND --help` を参照する。
