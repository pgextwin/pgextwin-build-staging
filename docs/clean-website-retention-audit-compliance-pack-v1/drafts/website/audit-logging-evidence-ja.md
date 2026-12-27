# 監査ログ・証跡管理ガイド（Audit Logging and Evidence Guide）

このガイドでは、Windows 環境で **pgextwin** を用いたステージング・検証・変更管理を行う際に、検証可能な監査証跡を組織内で整備・保管する方法を説明します。

## `--json` による構造化証跡の採取

`pgextwin` は常駐デーモンや中央ログサーバーを持たず、管理者が CLI 実行時に決定論的で機械可読な証跡を直接採取する設計です。

- **CLI バイナリバージョン**: 変更管理チケットや CI ジョブの冒頭で `pgextwin --version` の出力を記録します。
- **カタログ照会スナップショット**: 取得前に `pgextwin list --pg <MAJOR> --arch <ARCH> --json` を保存し、対象パッケージと origin（`central`、`external`、`standalone`）を記録します。
- **ダウンロード記録**: 終了コード `0` とあわせて `pgextwin download ... --output <DIR> --json` の出力を保存します。
- **ディレクトリ全体検証記録**: 配置前に `pgextwin verify <DIR> --json` の結果を保存します。`pgextwin verify` はアーキテクチャフィルタなしでディレクトリ全体を検証します。

## バンドルレシートと署名付きフィード証跡の保全

- 完了レシートおよび署名付きフィード証跡は、`pgextwin download` で選択した全対象が成功した場合に**のみ** `--output DIR` へ保存されます。
- 変更レビューや監査期間が完了するまで、ステージングディレクトリを読み取り専用または改変防止ストレージに保管してください。
- 検証済みステージングディレクトリ内のファイルを編集・改名・削除しないでください。内容変更により後続の `pgextwin verify <DIR>` 検証が無効になります。

## 組織の変更管理ログとの紐づけ

`pgextwin` の証跡を、各組織の Windows・PostgreSQL 運用記録（変更チケット番号、作業者、配置日時、PostgreSQL 側の事後スモーク確認結果）と紐づけて保管することで、配置済み拡張から検証済みレシートまで一貫して追跡できます。

## 関連ガイド

- サプライチェーン検証・監査ガイド: `{{SUPPLY_CHAIN_AUDIT_GUIDE_URL}}`
- 署名付きフィード・レシート・証跡ガイド: `{{SIGNED_FEED_PROOFS_GUIDE_URL}}`
- 終了ステータスと JSON 出力の契約: `{{EXIT_STATUS_JSON_GUIDE_URL}}`
- データ保持・プライバシー運用ガイド: `{{DATA_RETENTION_PRIVACY_GUIDE_URL}}`
