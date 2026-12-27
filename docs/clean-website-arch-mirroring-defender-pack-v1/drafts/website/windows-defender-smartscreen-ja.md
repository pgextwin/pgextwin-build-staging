# Windows Defender・SmartScreen・ウイルス対策ソフト対応ガイド

最終更新日: {{LAST_UPDATED_DATE}}

Windows 向けネイティブバイナリや PostgreSQL 拡張機能ファイルをダウンロードする際、Microsoft Defender SmartScreen やエンドポイントのウイルス対策ソフトが検査・遅延・隔離を行う場合があります。本ガイドでは、セキュリティ水準を下げずに整合性を安全に確認する手順を説明します。

## SmartScreen やウイルス対策ソフトの警告が出る理由

Windows Defender SmartScreen は、実行ファイルのレピュテーション、Authenticode 署名情報、およびダウンロード元のマーク（Mark-of-the-Web）を評価します。新しいリリースの CLI やネイティブ DLL は、環境内で評価が定着するまで警告や詳細スキャンの対象となることがあります。

- 署名発行元名（署名提供時）: {{SIGNING_PUBLISHER_NAME}}
- 参照証明書サムプリント（公開時）: {{SIGNING_CERT_THUMBPRINT}}

利用中のリリースチャネルでこれらが未公開の場合は、実行前に {{DOWNLOAD_PAGE_URL}} に掲載された公式チェックサムで CLI バイナリの整合性を確認してください。

## 初回実行前の CLI バイナリ確認

`pgextwin` は必ず {{DOWNLOAD_PAGE_URL}} から入手し、ダウンロードコマンドを実行する前に整合性とバージョンを確認してください。

```powershell
pgextwin --version
pgextwin verify --help
```

未検証のミラーや第三者から送付された添付ファイルに対して、SmartScreen やウイルス対策ソフトの警告を無視して実行しないでください。

## ステージングディレクトリ内の隔離・改変を検知する

エンドポイント保護製品が、`--output DIR` 内に保存された直後のファイルをスキャンまたは隔離する場合があります。`pgextwin download` は取得バイト列を再照合し、選択全体が成功した場合のみ完了レシートと署名付きフィード証跡（`pgextwin.catalog.feed/v1`）を書き出すため、ダウンロード後の干渉は `pgextwin verify DIR` で即座に検知できます。

```powershell
pgextwin verify .\stage-pg17-x64
pgextwin verify .\stage-pg17-x64 --json
```

ダウンロード完了後にウイルス対策ソフトがファイルを削除・隔離・変更した場合、`pgextwin verify` が欠損または不一致を報告します。

## 安全なエンドポイント運用ポリシー

- **広範なスキャン除外を避ける**: ドライブ全体やユーザープロファイル全体をウイルス対策のスキャン対象から除外しないでください。
- **検証後に許可登録する**: セキュリティチームがアプリケーション制御や Defender の許可リストを運用している場合は、リアルタイム保護を無効化するのではなく、検証済みハッシュおよび署名付きフィード証跡に基づいて許可してください。
- **新規ディレクトリへ再取得する**: 誤検知が解消されたら、既存のディレクトリを使い回さず新規の `--output DIR` へ再取得し、`pgextwin verify DIR` で再検証してください。

## 誤検知や改ざんの疑いがある場合の連絡先

公式ダウンロードで継続的な検知が発生した場合や、予期しない `pgextwin verify` 失敗が起きた場合は以下へ連絡してください。

- 改ざんの疑いやセキュリティ上の懸念: {{SECURITY_CONTACT_EMAIL}}
- 一般的な運用相談・誤検知の確認: {{SUPPORT_CHANNEL_URL}}

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
