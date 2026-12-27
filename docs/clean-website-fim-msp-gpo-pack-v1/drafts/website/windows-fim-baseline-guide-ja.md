# Windows ファイル整合性監視（FIM）およびベースライン変更ガイド

> 公開 URL: `{{SITE_BASE_URL}}` | CLI リリース: `{{CLI_RELEASE_TAG}}` | 最終確認日: `{{REVIEW_DATE}}`

## 1. 目的と適用範囲

本ガイドでは、Windows 管理者およびセキュリティ運用チームがファイル整合性監視（FIM: File Integrity Monitoring）ツールと `pgextwin` のステージングディレクトリを組み合わせて運用する方法を説明します。`pgextwin` は PostgreSQL 本体、Windows サービス、データベースカタログを変更せずに拡張機能パッケージの取得と検証のみを行うため、ファイルシステム上の変化範囲が明確で、ベースライン監視に適しています。

## 2. ステージング時のファイルフットプリント

`pgextwin download` を実行する際は、`--output DIR` に既存の親ディレクトリ配下の**新規フォルダ名**を指定する必要があります（使用可能文字は ASCII 英数字、ハイフン `-`、アンダースコア `_` のみ。`CON`、`PRN`、`AUX`、`NUL`、`COM1`–`COM9`、`LPT1`–`LPT9` などの Windows 予約デバイス名は使用不可）。

- **完了境界の明確化**: 選択対象すべてのダウンロードが成功した場合にのみ、`pgextwin` は完了レシートと署名済み `pgextwin.catalog.feed/v1` 証跡を `DIR` に書き出します。
- **隠れた副作用なし**: `pgextwin` は `DIR` 以外のファイルを書き換えず、外部設定ファイルや独自の `PGEXTWIN_*` 環境変数も参照しません。
- **フェーズの分離**: ステージング済みファイルは、各組織の変更管理手順に従って PostgreSQL 側へ配置されるまで静止状態で保持されます。

## 3. FIM 監視対象パスと除外範囲の設計

不要なアラートを抑えつつ改ざん検知を維持するため、取得中の領域と確定済みのステージングスナップショットを明確に分けます。

1. **ステージング親ルート**: 指定したステージング親フォルダ（例: `C:\pgextwin-staging\`）配下の新規子フォルダ作成を記録し、完了済み子フォルダへの予期しない変更をアラート対象にします。
2. **確定済みベースラインフォルダ**: ダウンロード完了後に `pgextwin verify DIR --json` が成功した `DIR` は読み取り専用として扱い、FIM の整合性ベースラインに登録します。
3. **CLI 実行バイナリの配置先**: `pgextwin.exe` を配置したディレクトリを FIM 監視対象に含め、CLI バイナリの不正差し替えを即座に検知できるようにします。

## 4. ベースラインの作成と更新手順

新しい拡張機能バンドルをステージングする際は、毎回同じ順序で処理します。

```powershell
pgextwin list --origin central --pg 17 --arch x64 --json
pgextwin download postgis --origin central --pg 17 --arch x64 --output C:\pgextwin-staging\pg17_x64_batch01 --json
pgextwin verify C:\pgextwin-staging\pg17_x64_batch01 --json
```

`pgextwin verify` でディレクトリ全体の整合性が確認できたら、`C:\pgextwin-staging\pg17_x64_batch01` を FIM ベースラインへ登録し、`pgextwin verify DIR --json` の出力を変更管理チケット（`{{CHANGE_TICKET_SYSTEM}}`）とあわせて保管します。`pgextwin verify DIR` はアーキテクチャによる絞り込みを行わずディレクトリ全体を検証するため、ステージング後にパッケージ、レシート、フィード証跡のいずれかが変更された場合、FIM と `pgextwin verify` の双方で検知できます。

## 5. FIM ドリフト検知時の調査と再検証

確定済みステージングフォルダ内で予期しないファイル作成・変更・削除が FIM に検知された場合は、次の手順で対応します。

1. 該当ステージングフォルダを隔離し、後続の配備作業を停止します。
2. 対象フォルダに対して `pgextwin verify DIR --json` を実行し、署名・レシート・ファイル整合性を確認します。
3. 現在のディレクトリ内容と、保管済みの検証 JSON および FIM ベースライン記録を比較します。
4. 差分が生じたフォルダを上書き修復せず、原因特定後に新しい `--output DIR` へ再ステージングします。

## 6. 運用チェックリスト

- `pgextwin --version` の結果が、FIM ベースライン登録済みの承認済み CLI バイナリと一致していることを確認する。
- ステージングバッチごとに一意な新規 `--output DIR` フォルダを割り当てる。
- 確定済みステージングフォルダへ読み取り専用の NTFS 権限を付与してから FIM へ登録する。
- ベースライン更新および定期監査のたびに `pgextwin verify DIR --json` の出力を記録・保管する。
