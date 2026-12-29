# 既存 staging ワークフロー PostgreSQL 自動解決切替（実適用候補・ドラフト）

- **根拠直接入力**: `pgextwin/pgextwin-build-staging#1903`（HEAD `9f7c66dc862fc392ef2133709290308bb2c4f745`）
- **実証済みアンカー**: `.github/workflows/postgresql-auto-resolution.yml`（Run `52443275559` `success`、PG 15–19 解決成功、`scripts/resolve_postgresql.py` / `scripts/resolve-postgresql.ps1`）
- **ステータス**: 実適用候補ドラフト PR（**未マージ・未 dispatch・正式配布ビルド無変更・公開/署名/上流送信なし**）
- **進捗**: 内部「実適用候補化」`0/1 → 1/1`（親「PostgreSQL 取得方式【基盤整備】」は `3/5` 不変。適用＋dispatch 実測検証後に `4/5`）

## 日本語説明（JA）
staging 環境の即時切替対象 2 ワークフロー（`.github/workflows/fleet-rehearsal.yml`＋`scripts/install-postgresql.ps1`、および `.github/workflows/pg_tokenizer-candidate.yml`）について、Chocolatey インストーラー固定ピンおよび陳腐化したハードコード EDB フォールバック表を撤去し、実証済みの `versions.json`＋EDB ZIP 自動解決（`scripts/resolve-postgresql.ps1 download`）へ切り替える実適用候補です。解決時には `versions.json` と `versions.rss` の相互照合、`.sha256` サイドカーおよび ZIP 本体の SHA-256 検証、`supported:false`（EOL メジャー）の既定拒否、解決版・SHA-256・receipt JSON のログ明示を行います。正式生産ビルド（`pgextwin/build`）の固定ピン運用は次バッチ公開後（対象外）であり、本 PR では変更しません。

## English Explanation (EN)
This draft candidate switches the two immediate-migration staging workflows (`.github/workflows/fleet-rehearsal.yml` with `scripts/install-postgresql.ps1`, and `.github/workflows/pg_tokenizer-candidate.yml`) off Chocolatey installer pins and the stale hardcoded EDB fallback table onto the verified `versions.json` + EDB ZIP auto-resolution (`scripts/resolve-postgresql.ps1 download`). Resolution enforces `versions.json` and `versions.rss` cross-checking, mandatory `.sha256` sidecar and archive SHA-256 verification, default rejection of `supported:false` (EOL) majors, and explicit logging of the resolved version, SHA-256, and receipt JSON. Formal production builds (`pgextwin/build`) remain fixed-pin until after the next batch release and are not modified here.

## 対象・除外一覧
- **即時切替対象（本 PR 変更対象・2 件＋共通スクリプト 1 件）**:
  - `.github/workflows/fleet-rehearsal.yml`（`scripts/install-postgresql.ps1` を EDB ZIP 自動解決へ置換）
  - `.github/workflows/pg_tokenizer-candidate.yml`（`choco_version: "18.7.1"` 固定ピン撤去、`resolve-postgresql.ps1 download` へ置換）
- **除外（本 PR で無変更）**:
  - 参照実装（1 件）: `.github/workflows/postgresql-auto-resolution.yml`
  - 候補ブランチ依存・dot 重複回避（6 件）: `pg_graphql-win32-probe.yml`, `pg_jsonschema-win32-probe.yml`, `pg_jieba-candidate.yml`, `vectorscale-win32-probe.yml`, `wrappers-win32-probe.yml`, `zhparser-candidate.yml`
  - 対象外（5 件）: `cli-distribution-windows-validation.yml`, `parquet-fdw-win32-probe.yml`, `parquet-s3-fdw-win32-probe.yml`, `parquet_fdw-pg17-win32-probe.yml`, `pg_parquet-win32-probe.yml`
  - 正式生産ビルド（`pgextwin/build`）一本化: 次バッチ公開後（対象外）

## 未検証項目
1. 未確認: `fleet-rehearsal.yml` 切替後の Windows ランナー初回 `workflow_dispatch` 実測（ポータブル EDB ZIP 展開環境での `invoke-central-build.ps1` 完走確認）
2. 未確認: `pg_tokenizer-candidate.yml` 切替後の Windows ランナー初回 `workflow_dispatch` 実測（`PG_ROOT` 展開先パスと `adapter.ps1` / `initdb.exe` / `pg_ctl.exe` 完走確認）
