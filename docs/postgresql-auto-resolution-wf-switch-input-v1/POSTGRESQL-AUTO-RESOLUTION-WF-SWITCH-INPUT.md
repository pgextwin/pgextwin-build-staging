# staging ワークフローの PostgreSQL 取得方式切替（versions.json 自動解決）

- **ステータス**: staging ドラフト直接入力（**未適用・未マージ・未 dispatch・正式配布ビルド無変更・署名/公開/上流送信なし**）
- **進捗管理**: 内部直接入力 `0/1 → 1/1`（親「基盤整備」は `3/5` 不変。Muse による適用・dispatch 検証後に `4/5` へ遷移）
- **実証済み根拠**: `pgextwin/pgextwin-build-staging` `main`（`3fb414f22de0463a5d4450265af0a0d6890a3096`）、[Run 52443275559](https://github.com/pgextwin/pgextwin-build-staging/actions/runs/52443275559)（`.github/workflows/postgresql-auto-resolution.yml`、`success`、PG 15–19 解決成功）

## 1. 概要・公開/レビュー向け説明文（JA / EN）

### 日本語（JA）
- **概要**: staging 環境の候補・プローブ系ワークフローにおける PostgreSQL 取得方式を、固定ピンおよび Chocolatey インストーラー依存から、postgresql.org の versions.json と EDB 公式 ZIP を用いた自動解決へ切り替えるための直接入力です。
- **必須ガードレール**: versions.json と versions.rss の相互照合、.sha256 サイドカーおよび ZIP 本体の SHA-256 検証、supported:false（サポート終了メジャー）の既定拒否、解決済みバージョンと SHA-256 のログ明示を必須とします。
- **適用範囲**: 本切替は staging 環境の検証ワークフローのみを対象とし、正式配布ビルド（pgextwin/build）の固定ピン運用は次バッチ公開後まで変更しません。更新検知は月 1 回およびバッチ開始前の読み取り専用差分確認（差分のみ報告）で運用します。

### English (EN)
- **Title**: Switching Staging Workflows to PostgreSQL Auto-Resolution (versions.json + EDB ZIP)
- **Summary**: This direct input prepares existing staging candidate and probe workflows to move off fixed version pins and Chocolatey installers onto verified automatic PostgreSQL resolution using postgresql.org versions.json and official EDB ZIP archives.
- **Required Guardrails**: Every auto-resolved download enforces versions.json and versions.rss cross-checking, mandatory .sha256 sidecar and archive SHA-256 verification, default rejection of supported:false (EOL) majors, and explicit logging of the resolved version and SHA-256.
- **Scope Boundary**: This switch applies only to staging verification workflows; formal production builds in pgextwin/build remain fixed-pin until after the next batch release. Update detection runs as a read-only diff check once a month and before each batch, reporting differences only.

## 2. `main` 全 14 ワークフロー棚卸し（対象 / 対象外）

- **合計 14 件**: 即時切替対象 **2 件** ／ 参照実装（移行済み） **1 件** ／ 候補ブランチ側（dot 並行回避・後続） **6 件** ／ 対象外 **5 件**

| ワークフロー | 分類 | 現行の PostgreSQL 取得方式 | 切替方針 |
|---|---|---|---|
| `.github/workflows/fleet-rehearsal.yml` | **即時切替対象** | scripts/install-postgresql.ps1 経由で Chocolatey .exe（metadata/postgresql.json 固定ピン）＋陳腐化ハードコード EDB .exe フォールバック表（PG14–18、PG19欠落）を使用 | scripts/resolve-postgresql.ps1 download --major <major> --dest-dir <dir> --receipt <receipt> で EDB ZIP を自動解決・SHA256 検証・展開し、postgres.exe -V と receipt JSON をログ出力して PGROOT/PATH へ設定 |
| `.github/workflows/pg_tokenizer-candidate.yml` | **即時切替対象** | ワークフロー内で choco: postgresql18 / choco_version: '18.7.1' をハードコードし、choco install を直接実行 | choco / choco_version の固定ピンを撤去し、scripts/resolve-postgresql.ps1 download --major ${{ matrix.pg }} --dest-dir $env:RUNNER_TEMP\pg-auto --receipt $env:RUNNER_TEMP\pg-auto\receipt.json で自動解決・SHA256 検証・展開・ログ出力へ切替 |
| `.github/workflows/postgresql-auto-resolution.yml` | 参照実装（移行済み） | scripts/resolve-postgresql.ps1（resolve / diff / download）実装済み（Run 52443275559 success、PG15–19 解決実証済み） | 切替不要（参照実装・Read-only diff 確認基準として維持） |
| `.github/workflows/pg_graphql-win32-probe.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/pg_graphql-win32/probe.ps1 は候補ブランチ側で管理） | dot 担当の C1/B 候補検証と重複回避のため今回変更しない。候補ブランチ側で probe.ps1 内の PG 取得を resolve-postgresql.ps1 へ順次統一 |
| `.github/workflows/pg_jsonschema-win32-probe.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/pg_jsonschema-win32/probe.ps1 は候補ブランチ側で管理） | dot 担当の C1 候補検証と重複回避のため今回変更しない。候補ブランチ側で順次統一 |
| `.github/workflows/pg_jieba-candidate.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/pg_jieba-cross-pg/probe.ps1 は候補ブランチ側で管理） | dot 担当の B 候補接続作業と重複回避のため今回変更しない。候補ブランチ側で順次統一 |
| `.github/workflows/vectorscale-win32-probe.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/vectorscale-win32/probe.ps1 は候補ブランチ側で管理） | dot 担当の B4 候補検証と重複回避のため今回変更しない。候補ブランチ側で順次統一 |
| `.github/workflows/wrappers-win32-probe.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/wrappers-win32/probe.ps1 は候補ブランチ側で管理） | dot 担当の B4 候補検証と重複回避のため今回変更しない（オーナー決定により今回は見送り・対応中維持） |
| `.github/workflows/zhparser-candidate.yml` | 候補ブランチ側（dot 並行回避） | main 上はスタブ（candidate/zhparser-pg18-functional/probe.ps1 は候補ブランチ側で管理） | dot 担当の B 候補検証と重複回避のため今回変更しない。候補ブランチ側で順次統一 |
| `.github/workflows/cli-distribution-windows-validation.yml` | 対象外 | PostgreSQL 取得なし（tools/seo-cli-windows-validation/run.py の CLI 配布検証のみ） | 切替不要（対象外） |
| `.github/workflows/parquet-fdw-win32-probe.yml` | 対象外 | main 上はスタブ（parquet 系候補） | parquet 系深追い禁止方針のため対象外 |
| `.github/workflows/parquet-s3-fdw-win32-probe.yml` | 対象外 | main 上はスタブ（parquet 系候補） | parquet 系深追い禁止方針のため対象外 |
| `.github/workflows/parquet_fdw-pg17-win32-probe.yml` | 対象外 | main 上はスタブ（parquet 系候補） | parquet 系深追い禁止方針のため対象外 |
| `.github/workflows/pg_parquet-win32-probe.yml` | 対象外 | main 上はスタブ（parquet 系候補） | parquet 系深追い禁止方針のため対象外 |

### 関連レガシースクリプト棚卸し

- **`scripts/install-postgresql.ps1`** (`replace_on_switch`): fleet-rehearsal.yml から呼び出されている Chocolatey .exe＋陳腐化ハードコード EDB 表（PG14–18）。EDB ZIP 自動解決（scripts/resolve-postgresql.ps1 download）ベースへ置換対象。
- **`scripts/install-postgresql-component-only.ps1`** (`legacy_unused_experiment`): 過去の PR 限定 Chocolatey 実験スクリプト（PG14–18 固定）。現行ワークフローから未使用のため切替対象外（将来整理候補）。

## 3. 即時切替対象 2 ワークフローの適用仕様

### 3-1. `.github/workflows/fleet-rehearsal.yml`（＋ `scripts/install-postgresql.ps1`）
- **撤去対象**: `scripts/install-postgresql.ps1` 内の `choco install` およびハードコード `$edb` フォールバック表（`14.24.0 / 15.19.0 / 16.15.5 / 17.11.4 / 18.6.5`、PG 19 欠落）。
- **置換仕様**:
  1. `./scripts/resolve-postgresql.ps1 download --major $Major --dest-dir $dest --receipt $dest\receipt.json` を実行（`versions.json` + `versions.rss` 照合・`.sha256` 照合・`supported:false` 既定拒否）。
  2. receipt JSON（解決版・URL・SHA-256）を標準出力へ明示ログ出力。
  3. 単一 ZIP を `$dest\sdk` へ展開し、`pgsql\include\server\postgres.h`、`pgsql\lib\postgres.lib`、必須実行ファイル（`postgres.exe`, `pg_config.exe`, `initdb.exe`, `pg_ctl.exe`, `pg_isready.exe`, `psql.exe`, `share\extension\plpgsql.control`）および `postgres.exe -V` を検証。
  4. `PGROOT=$dest\sdk\pgsql`、`PGPORT=$TestPort`、`$dest\sdk\pgsql\bin` を `GITHUB_ENV` / `GITHUB_PATH` へ書き出す。

### 3-2. `.github/workflows/pg_tokenizer-candidate.yml`
- **撤去対象**: `choco: postgresql18`、`choco_version: "18.7.1"` および `choco install` ステップ。
- **置換仕様**:
  1. `./scripts/resolve-postgresql.ps1 download --major ${{ matrix.pg }} --dest-dir $env:RUNNER_TEMP\pg-auto --receipt $env:RUNNER_TEMP\pg-auto\receipt.json` を実行。
  2. receipt JSON を標準出力へ明示し、ZIP を `$env:RUNNER_TEMP\pg-auto\sdk` へ展開、`postgres.exe -V` と `pg_config.exe --version` を確認。
  3. `PGROOT` と `PATH` に展開済み `pgsql\bin` を設定して後続ビルドへ引き渡す。

## 4. 必須ガードレール（4A 最小堅牢セット）

1. versions.json を正本とし、versions.rss と照合（trailing-zero 欠落防御＋1回のみ RSS フォールバック、両方失敗時は即エラー）
2. 自動解決した EDB ZIP に対し .sha256 サイドカー照合およびダウンロード済み ZIP の SHA-256 検証を必須化（不一致時はファイル削除のうえ即エラー）
3. supported:false（EOL メジャー）は既定拒否（明示的な --allow-eol 指定がない限りエラー）
4. 解決済みバージョン・取得元・URL・SHA-256・receipt JSON を実行ログへ明示出力
5. Chocolatey .exe 依存および陳腐化したハードコード EDB フォールバック表（14.24.0〜18.6.5、PG19 欠落）を撤去

## 5. 未確認項目（初回 dispatch 確認・dot 並行回避）

1. 未確認: fleet-rehearsal.yml 後続ステップにおけるポータブル EDB ZIP 展開環境（initdb / pg_ctl 実行権限・Windows サービス非登録状態）の初回実測結果（Muse による切替後初回 dispatch にて確認）
2. 未確認: pg_tokenizer-candidate.yml の EDB ZIP 展開後パス（PGROOT / pg_config.exe / pgrx 連携）の初回実測結果（Muse による切替後初回 dispatch にて確認）
3. 未確認: dot 並行作業中の 6 候補ブランチ（pg_graphql / pg_jsonschema / pg_jieba / vectorscale / wrappers / zhparser）上にある probe.ps1 の現行 PG 取得実装（重複回避のため dot 完了後に個別確認）
