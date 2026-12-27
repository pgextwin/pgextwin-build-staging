# 環境間アーティファクト昇格ガイド（Dev / Staging / Production）

最終更新日: {{LAST_UPDATED_DATE}}

開発・ステージング・本番の各環境で個別に `pgextwin download` を実行すると、環境ごとに新しいカタログ更新を取り込んでしまい、構成差異が生じる場合があります。本ガイドでは、一度だけ取得・検証したディレクトリをそのまま各環境へ昇格する手順を説明します。

## 再ダウンロードではなく検証済みディレクトリを昇格する理由

`pgextwin download` は取得したファイルの元バイト列を再照合し、選択全体が成功した場合にのみ完了レシートと署名付きカタログフィード証跡（`pgextwin.catalog.feed/v1`）を `--output DIR` に保存します。この不変ディレクトリを昇格することで、開発・ステージングで検証したのと完全に同一のバイト列を本番へ届けられます。

## ステップ1: 取得専用環境で一度だけステージングする

既存の親フォルダ配下に新規フォルダ名（ASCII 英数字・`-`・`_` のみ、Windows 予約デバイス名不可）を指定し、昇格対象の選択を取得します。

```powershell
pgextwin --version
pgextwin list --origin central --pg 17 --arch x64 --json > selection-pg17-x64.json
pgextwin download --all --origin central --pg 17 --arch x64 --output .\release-candidate-pg17-x64
```

アーティファクト保管庫へ登録する前に、取得ホスト上で直ちに検証を実行します。

```powershell
pgextwin verify .\release-candidate-pg17-x64 --json
```

## ステップ2: 検証済みバンドルを不変資産として保管する

`.\release-candidate-pg17-x64` ディレクトリ全体（ダウンロードファイル・完了レシート・署名付きフィード証跡を含む）を、社内アーティファクトリポジトリや読み取り専用共有へ保管します。検証後にディレクトリ内のファイルを編集・改名・削除するとレシート照合に失敗するため、一切変更しないでください。

## ステップ3: 各昇格ゲートで再検証する

開発・ステージング・本番へ適用する直前に、保管庫から取得したディレクトリに対して対象ホスト（または踏み台ホスト）で `pgextwin verify DIR` を実行します。

```powershell
pgextwin verify .\release-candidate-pg17-x64
```

`pgextwin verify DIR` はアーキテクチャフィルタなしでディレクトリ全体を検査します。`pgextwin` 自体はソフトウェアのインストール・アップグレード・アンインストールや PostgreSQL・データベースの変更を行わないため、実配置は各環境の承認済み変更ウィンドウ内で組織の展開手順に従って実施してください。

## 昇格が差し戻された場合の扱い

ステージングや QA で問題が見つかった場合、既存のステージングフォルダを上書きしないでください。{{RELEASE_NOTES_URL}} を確認したうえで別名の新規 `--output DIR` へ再取得・再検証し、開発環境から昇格フローをやり直してください。

## 関連リンク

- 公式ウェブサイト: {{PUBLIC_WEBSITE_URL}}
- ダウンロードページ: {{DOWNLOAD_PAGE_URL}}
- リリースノート: {{RELEASE_NOTES_URL}}
- サポート窓口: {{SUPPORT_CHANNEL_URL}}
