# WDAC・AppLocker 許可リスト対応ガイド

最終更新日: {{LAST_UPDATED_DATE}}

セキュリティ強化された Windows Server 環境では、Windows Defender Application Control（WDAC）や AppLocker によって未承認の実行ファイルや DLL の読み込みがブロックされます。本ガイドでは、許可リスト運用環境で `pgextwin` およびステージング済み拡張機能バイナリを安全に導入準備する手順を説明します。

## 書き込み不可の承認済みフォルダへ `pgextwin.exe` を配置する

WDAC や AppLocker では `%TEMP%` や `Downloads` などのユーザー書き込み可能フォルダからの実行が既定で禁止されることが多いため、以下を推奨します。

- {{DOWNLOAD_PAGE_URL}} から入手し検証した `pgextwin.exe` を、管理者所有の読み取り専用フォルダ（例: `C:\tools\pgextwin\`）へ配置する。
- 発行元ベース（Authenticode 署名公開時）のルールを用いる場合は、公式の発行元名（{{SIGNING_PUBLISHER_NAME}}）を確認する。
- ハッシュベースの許可ルールを採用する場合は、検証済み `pgextwin.exe` の SHA-256 ハッシュと `pgextwin --version` の出力をセットで記録する。

## ポリシー承認前のステージング DLL 評価

`pgextwin download` は PostgreSQL へ自動インストールを行わないため、セキュリティチームは展開前に検疫用ステージングフォルダ内でファイルを評価・承認できます。

```powershell
pgextwin download --all --origin central --pg 17 --arch x64 --output C:\pgextwin-intake\pg17-x64-review01
pgextwin verify C:\pgextwin-intake\pg17-x64-review01 --json
```

`pgextwin verify DIR` で全ファイルが完了レシートおよび署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）と一致することを確認した後に、対象 PostgreSQL ホスト向けの WDAC／AppLocker 許可ルールを生成してください。

## 監査モードでの事前検証

本番へ強制モード（Enforce Mode）を適用する前に、同一の PostgreSQL メジャー（`15`〜`19`）およびアーキテクチャ（`x64` / `x86`）を備えた検証用 Windows ホストで監査モード（Audit Mode）テストを実施してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
