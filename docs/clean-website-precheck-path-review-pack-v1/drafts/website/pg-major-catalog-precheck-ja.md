# PostgreSQL メジャーバージョン移行前カタログ事前確認ガイド（`15`〜`19`）

最終更新日: {{LAST_UPDATED_DATE}}

Windows 上で PostgreSQL のメジャーバージョン移行を計画する際は、停止ウィンドウを確定する前に、移行先メジャー（`15`〜`19`）および対象アーキテクチャ（`x64` / `x86`）で必要な拡張機能がすべて署名付きカタログ（`pgextwin.catalog.feed/v1`）に揃っているか事前確認してください。

## 現行メジャーと移行先メジャーのカタログ比較

`pgextwin list --json` を使い、現行メジャーと移行先メジャーのカタログ一覧をそれぞれ保存します。

```powershell
pgextwin list --origin all --pg 16 --arch x64 --json > catalog-pg16-x64.json
pgextwin list --origin all --pg 17 --arch x64 --json > catalog-pg17-x64.json
```

出力した2つの JSON を稼働中データベースで有効化している拡張機能一覧と突き合わせます。`standalone` ツールを併用している場合は、数値の `--pg MAJOR` を指定せず別途確認してください。

```powershell
pgextwin list --origin standalone --arch x64 --json > catalog-standalone-x64.json
```

## 停止ウィンドウ前の移行先バイナリ事前ステージング

移行先メジャーに必要な拡張機能が揃っていることを確認できたら、メンテナンス開始前に新規の `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）へ事前取得・検証を済ませておきます。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output .\prestage-pg17-x64
pgextwin verify .\prestage-pg17-x64 --json
```

## 事前検証と DB アップグレード実行の分離

`pgextwin` は `pg_upgrade` の実行、ソフトウェアのインストール・アップグレード、稼働中 PostgreSQL インスタンスへの変更を一切行いません。メンテナンス直前に `pgextwin verify` で `.\prestage-pg17-x64` を再検証したうえで、組織標準のバックアップおよびメジャーアップグレード手順を実施してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
