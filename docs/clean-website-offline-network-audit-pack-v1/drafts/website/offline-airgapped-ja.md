# オフライン・エアギャップ利用ガイド（Offline and Air-Gapped Usage Guide）

このガイドでは、インターネットから隔離されたオフライン環境またはエアギャップ環境の Windows PostgreSQL ホスト向けに、**pgextwin** のパッケージを事前取得・持ち込み・検証する手順を説明します。

## 2段階の持ち込みモデル

`pgextwin` は検索・ダウンロード・検証のみを行う非侵襲 CLI であるため、オフライン運用では「インターネット接続可能なステージング端末」と「隔離された対象ホスト」の責務を明確に分離します。

1. **インターネット接続可能な Windows 端末で事前取得する**
   - まず `pgextwin list --pg <MAJOR> --arch <ARCH> --json` で対象を確認します。
   - 既存の親ディレクトリ配下に、ASCII 英数字・ハイフン（`-`）・アンダースコア（`_`）のみの新規フォルダ名（Windows 予約デバイス名は不可）を指定してダウンロードします。

     ```powershell
     pgextwin download <NAME> --pg 17 --arch x64 --output .\offline_stage_pg17 --json
     ```

   - `--all` で一括取得する場合は、`--origin`（`central`、`external`、`standalone`、`all`）と `--arch`（`x64`、`x86`、`all`）を必ず明示してください。

     ```powershell
     pgextwin download --all --origin central --pg 17 --arch x64 --output .\offline_central_pg17 --json
     ```

2. **持ち出し前にステージング端末で検証する**
   ステージング端末上で `pgextwin verify .\offline_stage_pg17 --json` を実行します。レシートおよび署名付きフィード証跡は、選択した全対象が成功した場合にのみ対象ディレクトリへ保存されます。

3. **ステージングディレクトリ一式をそのまま移送する**
   ダウンロードされたパッケージ本体、レシート、署名付きフィード証跡を含むディレクトリ全体を改変せず、各組織で承認されたオフライン移送手段で持ち込みます。

4. **エアギャップ環境内で再検証する**
   隔離された Windows ホスト上で次を実行します。

   ```powershell
   pgextwin verify .\offline_stage_pg17 --json
   ```

   `pgextwin verify` はアーキテクチャによる絞り込みを行わずディレクトリ全体を検証します。検証に失敗した場合は直ちに作業を停止し、ファイルを配置しないでください。

## オフライン運用時の注意点

- 単一の PostgreSQL 向け拡張を取得する場合は数値の `--pg MAJOR`（`15`〜`19`）が必須です。`standalone` ツールは数値メジャーを指定しない場合にのみ含まれます。
- 検証前にステージングディレクトリ内のファイルを編集・改名・削除しないでください。ディレクトリ内容の変更は整合性検証の失敗につながります。
- `pgextwin` はインストール・アップグレード・アンインストールや PostgreSQL への変更を一切行いません。検証済みファイルの配置は各組織の運用手順で実施してください。

## 関連ガイド

- 企業プロキシ・ファイアウォール環境での利用: `{{PROXY_NETWORKING_GUIDE_URL}}`
- サプライチェーン検証と監査証跡: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- 通常のダウンロード・検証手順: `{{DOWNLOAD_VERIFY_GUIDE_URL}}`
- 日常運用の標準ランブック: `{{OPERATIONS_RUNBOOK_URL}}`
