# CLI 1.0・署名カタログフィード Windows E2E 人間向けチェックリスト（JA）

- **位置づけ**: **pgextwin CLI 1.0**（`list`・`download`・`verify`・`install`）および固定署名カタログフィード v1 に対する、Windows x64 実機エンドツーエンド確認用の人間向けチェックリスト文案（JA版）。
- **検証済み基準**: 候補 `pgextwin/catalog-clean-candidate`（`cli-v1-integrated-candidate` @ `1cfb2625efccec60c23f66ba6e7af3562ca3d7d2`、Run `52130875900` 機械確認 `28/28 PASS`）、基準PR `#1498`（`2d930f77`）・`#1503`（`b0433bcc`）・`#1506`（`0eb763b4`）・`#1441`・`#1448`。
- **進捗分子**: 本チェックリスト直接入力 **`0/1 → 1/1`件 ready**（CLI 候補完成 **`0/1`**・Windows 実機 E2E **`0/1`** 維持）。
- **placeholder判断12種 決定事項の反映**: 公開日・施行日・レビュー日＝正式切替日（切替まで `null` 維持）／廃止告知 **90日**（セキュリティ緊急時例外あり）／セキュリティ初回応答 **7日以内ベストエフォート**／個人メール **非公開**（`mailto:` 0件、GitHub Private Vulnerability Reporting・Discussions へ集約）／GA4有効化・測定IDは W5 SEO 工程で投入（`null`）／Discussions・Private Vulnerability Reporting は W3 Phase B で有効化。

## 1. Windows 実機 E2E 人間確認チェックリスト（`WE-1`〜`WE-8`）

### WE-1: E2E実行前 本番前提・ID確定ゲート確認
- **確認対象**: `#1498` 記載の既存6項目残工程の完了状況および本番識別ピン（`{{PRODUCTION_CATALOG_REPOSITORY_ID}}`・`{{PRODUCTION_BUILD_REPOSITORY_ID}}`・`{{OFFLINE_TRUST_ROOT_SHA256}}`）。
- **手順**: 本番 CLI リリース `{{CLI_RELEASE_VERSION}}`（`{{CLI_RELEASE_TAG}}`）および署名フィード v1（`{{SIGNED_FEED_ENDPOINT_URL}}`）が承認・公開済みであることを確認し、候補 fixture ワークフロー（`.github/workflows/cli-contract-fixtures.yml`）を本番E2Eの代替にしていないことを確認する。
- **合格条件**: E2E 着手前に本番識別ピン・URL がすべて非 `null` で確定しており、カタログ規模が基準（63拡張・296組合せ・PG15–19・NOTICE 83/83）と整合していること。
- **証跡の残し方**: 確定済みリポジトリID・コミットSHA・確認時刻をE2E開始前ログへ記録する。
- **不合格時の停止条件**: 識別ピンまたは信頼ルートが1件でも未設定（`null`）のままの場合は E2E を即時中止する（CLI の fail-closed 終了コード `5` が期待挙動）。

### WE-2: Windows x64 クリーン環境での CLI 取得・SHA-256 検証
- **確認対象**: クリーンな Windows x64 環境（`{{WINDOWS_E2E_TARGET_OS_BUILD}}`）で `{{CLI_EXE_URL}}` から取得した Native AOT 単体バイナリ `pgextwin.exe`。
- **手順**: 未ログイン（匿名）で `pgextwin.exe` をダウンロードし、`Get-FileHash -Algorithm SHA256` で算出したハッシュを `{{CLI_SHA256}}` と完全照合する。
- **合格条件**: 匿名 HTTP 200 で取得でき、SHA-256 が `{{CLI_SHA256}}` と完全一致し、追加 .NET ランタイムなしで起動できること。
- **証跡の残し方**: `Get-FileHash` 出力と `pgextwin --help` 実行結果を保存する。
- **不合格時の停止条件**: SHA-256 不一致・取得失敗・起動不能が1件でもあれば E2E を即時中止する。

### WE-3: 固定署名カタログフィード・オフライン信頼ルート検証
- **確認対象**: 固定署名カタログフィード v1（`{{SIGNED_FEED_ENDPOINT_URL}}`）、ダイジェスト（`{{SIGNED_CATALOG_SHA256}}`）、オフライン信頼ルート（`{{OFFLINE_TRUST_ROOT_SHA256}}`）。
- **手順**: 正常な固定署名フィードに対する検証を実行し、あわせて改ざん／未信頼フィードまたは未設定信頼ルートに対する異常系テストで fail-closed 拒否を確認する。
- **合格条件**: 正常フィードは検証通過し、改ざん・未信頼入力は `stderr` 出力＋終了コード `5`（`verification_failed` / `offline_trust_root_not_configured`）で確実に拒否されること。
- **証跡の残し方**: 正常系・異常系の実行出力（終了コードおよび機密除外済み `stderr` JSON）を保存する。
- **不合格時の停止条件**: 改ざんフィードを受理した場合、または信頼失敗時に終了コード `0` を返した場合は重大ブロッカーとして即時中止する。

### WE-4: `list` コマンド Windows 実機 E2E 確認
- **確認対象**: Windows x64 上での `pgextwin list`（ライブ署名フィード参照）。
- **手順**: 有効条件（PG15–19 拡張検索）、一致なし条件、不正引数条件を実行し、人間向け表示と `stdout` の JSON 出力（`pgextwin.cli.result/v1`）を確認する。
- **合格条件**: 正常検索は終了コード `0`、一致なしは `3`（`no_match`）、引数不正は `2`（`invalid_argument`）、通信失敗時は `4`（`network_error`）を返すこと。
- **証跡の残し方**: 各パターンの `stdout`/`stderr` と `$LASTEXITCODE` を保存する。
- **不合格時の停止条件**: 終了コード不一致、`pgextwin.cli.result/v1` JSON 破損、拡張一覧欠落があれば E2E を停止する。

### WE-5: `download`・`verify` コマンド Windows 実機 E2E 確認
- **確認対象**: Windows x64 上での `pgextwin download`・`pgextwin verify`、ダウンロードレシート（`pgextwin.download.receipt/v1`）、および上書き禁止境界。
- **手順**: 新規フォルダへパッケージを取得してレシート形式（`pgextwin.download.receipt/v1`）を確認し、同一出力先への再実行で上書き禁止を検証する。続いて正常ファイルと 1バイト改変ファイルに対して `verify` を実行する。
- **合格条件**: 正常取得・検証は終了コード `0`、既存出力先競合は上書きせず終了コード `6`（`output_exists`）、改変ファイルは終了コード `5`（`verification_failed` / `artifact_mismatch`）で失敗すること。
- **証跡の残し方**: レシート JSON、`$LASTEXITCODE` 記録、改変ファイル失敗ログを保存する。
- **不合格時の停止条件**: 既存ファイルを誤上書きした場合、または改変ファイルが `verify` を通過した場合は公開を即時中止する。

### WE-6: `install` コマンド保護適用・中断ロールバック E2E 確認
- **確認対象**: 隔離 Windows x64 PostgreSQL 配置先（`{{WINDOWS_E2E_PG_INSTALL_DIR}}`）に対する `pgextwin install`（`#1448` ジャーナル／ledger-last・5中断境界に準拠）。
- **手順**: 先に計画確認および未承認 `--apply`・未対応配置先ガードを確認したうえで、隔離環境へ承認済み保護適用を実行し、配置結果と中断時ロールバック挙動を確認する。
- **合格条件**: 未対応配置先は終了コード `6`（`unsupported_install_target`）、未承認適用は終了コード `5`（`install_apply_not_available` / `install_route_not_approved`）、承認済み適用は終了コード `0` で完了し、ロールバック時に孤立ファイルが残らないこと。
- **証跡の残し方**: 適用前後のディレクトリ一覧、`$LASTEXITCODE`、ロールバック確認記録を保存する。
- **不合格時の停止条件**: 部分破損・ロールバック失敗・`--apply` ガード回避が起きた場合は公開を即時中止する。

### WE-7: 終了コード8種・エラー出力契約・人間向け文案整合確認
- **確認対象**: 全**8種の終了コード**（`0`, `1`, `2`, `3`, `4`, `5`, `6`, `130`）、`stdout`/`stderr` 分離、および `#1503` EN/JA ヘルプ／エラー文案との整合。
- **手順**: 実測した終了コード（`0`, `2`, `3`, `4`, `5`, `6`、および Ctrl+C `130`・内部エラー `1` の契約）と `stderr` JSON（`pgextwin.cli.result/v1`）を照合し、個人メールアドレス（`mailto:` 0件）が露出していないことを確認する。
- **合格条件**: 4コマンド（`list`・`download`・`verify`・`install`）すべてで終了コード・ストリーム分離・`#1503` 文案が整合していること。
- **証跡の残し方**: 終了コード照合表と実行ログ抜粋を保存する。
- **不合格時の停止条件**: `stdout` へのエラー混入、未定義終了コード、個人メール露出があれば公開を停止する。

### WE-8: 証跡保管・placeholder判断12種整合・合否サインオフ
- **確認対象**: Windows E2E 証跡一式と公開ポリシー整合。
- **手順**: `WE-1`〜`WE-7` の全項目 PASS を確認し、placeholder判断12種（廃止告知90日・セキュリティ緊急時例外、初回応答7日以内ベストエフォート、連絡先は GitHub Private Vulnerability Reporting／Discussions のみ、GA4 は SEO 工程）との矛盾がないことを確認して `{{WINDOWS_E2E_OPERATOR_SIGN_OFF}}` を記入する。
- **合格条件**: 8/8 区分すべて PASS、未解決 FAIL 0件、確認者サインオフ完了。
- **証跡の残し方**: サインオフ済みチェックリストと機密除外済み E2E ログをリリース証跡束へ保管する。
- **不合格時の停止条件**: `WE-1`〜`WE-7` に未解決 FAIL が1件でも残る場合は CLI 1.0 公開・告知を中止する。

## 2. 本チェックリスト内の未確定 `null` トークン一覧（12件）

| トークン名 | 現在値 | 解消条件 |
| --- | --- | --- |
| `{{CLI_RELEASE_VERSION}}` | `null` | CLI 1.0 正式ビルドのセマンティックバージョン（X.Y.Z）。 |
| `{{CLI_RELEASE_TAG}}` | `null` | CLI 1.0 正式 GitHub Release タグ（cli-vX.Y.Z）。 |
| `{{CLI_EXE_URL}}` | `null` | 本番 pgextwin.exe の匿名 HTTP 200 ダウンロードURL。 |
| `{{CLI_SHA256}}` | `null` | 本番 pgextwin.exe の実測 SHA-256（小文字）。 |
| `{{SIGNED_FEED_ENDPOINT_URL}}` | `null` | 本番固定署名カタログフィード v1 エンドポイントURL。 |
| `{{SIGNED_CATALOG_SHA256}}` | `null` | 公開署名カタログフィード v1 の実測 SHA-256。 |
| `{{OFFLINE_TRUST_ROOT_SHA256}}` | `null` | 本番オフライン信頼ルート SHA-256 ピン。 |
| `{{PRODUCTION_CATALOG_REPOSITORY_ID}}` | `null` | 承認済み最終公開 pgextwin/catalog の数値リポジトリID。 |
| `{{PRODUCTION_BUILD_REPOSITORY_ID}}` | `null` | 承認済み最終公開 pgextwin/build の数値リポジトリID。 |
| `{{WINDOWS_E2E_TARGET_OS_BUILD}}` | `null` | E2E 実行に使用したクリーン Windows x64 のOSバージョン・ビルド番号。 |
| `{{WINDOWS_E2E_PG_INSTALL_DIR}}` | `null` | 検証に使用した隔離 PostgreSQL Windows x64 配置ディレクトリ。 |
| `{{WINDOWS_E2E_OPERATOR_SIGN_OFF}}` | `null` | WE-1〜WE-8 完了時に記録する確認者ハンドルと UTC 完了時刻。 |
