# Windows 長パス（`MAX_PATH`）・OneDrive 同期・リパースポイント運用規約

最終更新日: {{LAST_UPDATED_DATE}}

Windows 環境では、従来の 260 文字パス制限（`MAX_PATH`）、OneDrive 等のクラウド同期フォルダ、NTFS リパースポイント（ジャンクション／シンボリックリンク）がステージングや整合性検証の妨げになる場合があります。本ガイドでは `pgextwin` を安定実行するためのローカルパス規約を整理します。

## 親ステージングパスを短く保つ

深いユーザープロファイル配下ではなく、`C:\pgextwin-stage\` のような浅い ASCII ローカル NTFS ルート配下へ出力してください。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-stage\pg17-x64-01
pgextwin verify C:\pgextwin-stage\pg17-x64-01
```

親パスを短く保つことで、260 文字制限に対する十分な余裕を確保でき、長パス非対応の後続 Windows ツールでも問題なくディレクトリを参照できます。

## クラウド同期フォルダ（OneDrive・デスクトップ・ドキュメント）を避ける

OneDrive で同期されているフォルダ（既知のフォルダの移動が有効なデスクトップやドキュメントを含む）配下には `--output DIR` を配置しないでください。

- `pgextwin download` のバイト再照合中に同期クライアントがファイルをロックする場合があります。
- ファイルオンデマンドによる実体退避や競合コピーの生成によりディレクトリ内容が変化し、`pgextwin verify DIR` の検証失敗を引き起こす可能性があります。

## NTFS ジャンクション・シンボリックリンク・予約名を避ける

- シンボリックリンクやジャンクション経由ではなく、実体のローカル NTFS 親ディレクトリへステージングしてください。
- `--output DIR` に指定する新規フォルダ名は ASCII 英数字・`-`・`_` のみとし、Windows 予約デバイス名（`CON`, `PRN`, `AUX`, `NUL`, `COM1`〜`COM9`, `LPT1`〜`LPT9`）は使用しないでください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
