# 社内ヘルプデスク・一次切り分け（L1 トリアージ）ガイド

最終更新日: {{LAST_UPDATED_DATE}}

社内 IT ヘルプデスクが `pgextwin` に関する問い合わせを受けた際、最初に4項目の読み取り専用チェックを行うことで、CLI 指定ミス・ネットワーク／ウイルス対策ソフト起因・PostgreSQL 側課題を素早く切り分けられます。

## 最初に確認すべき4つの読み取り専用チェック

問い合わせ者へ以下の情報（社内ホスト名等の機密情報はマスク済み）の共有を依頼してください。

1. **CLI バージョン**: `pgextwin --version` の出力。
2. **実行コマンド全文**: 使用したサブコマンド（`list` / `download` / `verify`）およびフラグ（`--origin`, `--pg`, `--arch`, `--category`, `--output`）。
3. **出力ディレクトリ規約の確認**: `--output DIR` が既存親ディレクトリ内の新規フォルダであり、ASCII 英数字・`-`・`_` のみで構成され、Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）に該当しないこと。
4. **オフライン検証結果**（既にステージング済みフォルダがある場合）:

```powershell
pgextwin verify <STAGING_DIR> --json
```

## 担当チームへの適切な振り分け

- **フォルダ命名違反や必須フラグ不足**（`download --all` での `--origin` / `--arch` 欠落、PostgreSQL 依存の単体 `download NAME` での数値 `--pg MAJOR` 欠落など）: `pgextwin COMMAND --help` を参照して一次対応（L1）で解決可能。
- **通信・プロキシ・ウイルス対策ソフトによる隔離**: ネットワーク担当またはエンドポイントセキュリティ担当へ連携（広範なドライブ除外は避け、解消後に `pgextwin verify DIR` で再確認する）。
- **PostgreSQL の起動エラーや `CREATE EXTENSION` 失敗**: DBA チームへ連携（`pgextwin` は PostgreSQL の導入先や DB を一切変更しない）。

## 社外サポートへのエスカレーション

{{DOWNLOAD_PAGE_URL}} から入手した公式バイナリで再現する問題が解消しない場合は、上記4項目の確認結果を添えて {{SUPPORT_CHANNEL_URL}} へ連絡してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
