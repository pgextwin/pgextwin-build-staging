# 教育・ラボ・トレーニング環境プレイブック

最終更新日: {{LAST_UPDATED_DATE}}

大学の演習室、技術ワークショップ、社内 DBA 研修などで多数の Windows 端末から同時に拡張機能バイナリをダウンロードすると、会場ネットワークの逼迫や通信エラーの原因になります。本プレイブックでは、講師が事前に検証済みバンドルを1回だけ取得し、安全に配布する運用を紹介します。

## 講義前のワークショップ用バンドル事前ステージング

講師用端末でカリキュラムに必要な拡張機能を確認し、新規の `--output DIR`（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）へ一括ステージングします。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --category extensions
pgextwin download --all --origin central --pg 17 --arch x64 --category extensions --output .\workshop-pg17-x64
```

完了後ただちに検証を実行し、完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）が揃っていることを確認します。

```powershell
pgextwin verify .\workshop-pg17-x64
```

## 外部回線を使わずに演習端末へ配布する

検証済みの `.\workshop-pg17-x64` ディレクトリと、{{DOWNLOAD_PAGE_URL}} から入手した `pgextwin` CLI バイナリを、演習室内の共有フォルダ・ラボ VM ゴールデンイメージ・配布用 USB 等へ複製します。受講者端末でも検証が通るよう、ディレクトリ内のファイルは一切変更しないでください。

## 受講者向けのハンズオン検証演習

実習の冒頭で、各受講者に手元へコピーしたフォルダに対して `pgextwin verify` を実行してもらいます。

```powershell
pgextwin --version
pgextwin verify .\workshop-pg17-x64 --json
```

これにより、演習中に外部インターネット接続を使わずに Windows 上のサプライチェーン整合性検証を体験できます。`pgextwin` は PostgreSQL の変更や自動インストールを行わないため、演習 DB への導入タイミングは講師側で完全に制御できます。

## 次回開催・別クラス向けのリセット

クラス交代時は一時フォルダの削除またはラボ VM スナップショットの巻き戻しだけで初期化できます。新学期などで最新バイナリへ更新したい場合は、新しい `--output DIR`（例: `.\workshop-pg17-x64-term2`）へ再取得・再検証してからゴールデンイメージを更新してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
