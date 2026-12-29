# 既存 staging ワークフロー PostgreSQL 自動解決切替 適用直接入力（#1905・#1906 整合版）

- **根拠アンカー**:
  - 切替設計入力: `pgextwin/pgextwin-build-staging#1903`（HEAD `9f7c66dc862fc392ef2133709290308bb2c4f745`）
  - CI 警告実装: `pgextwin/pgextwin-build-staging#1905`（HEAD `01332c021f2d13310cda96aa32d45104995f415d`、Run `52449331119` / `52449528991` `success`、`scripts/check_postgresql_update.py`）
  - 自動解決実証: `.github/workflows/postgresql-auto-resolution.yml`（Run `52443275559` `success`、PG 15–19 解決成功）
- **ステータス**: 適用直接入力ドラフト PR（**未マージ・未 dispatch・`#1908` および正式生産ビルド `pgextwin/build` 無変更・公開/署名/上流送信なし**）
- **進捗分子**: 内部「既存 staging WF 切替 適用直接入力」**`0/1 → 1/1`**。親「PostgreSQL 取得方式【基盤整備】」は現在 **`3/5` 不変**（Muse による単一ワークフロー dispatch 検証 PASS 後に **`3/5 → 4/5`**）。

## #1905・#1906 整合方針
- 重複していた `scripts/warn_postgresql_pin_diff.py` を撤去し、`#1905` の実証済み `scripts/check_postgresql_update.py`（および `tests/test_check_postgresql_update.py`）へ一本化。
- 更新検知は **CI 警告のみ**（`metadata/postgresql.json` の固定ピンと `versions.json` 最新マイナー版を比較し、差分時のみ `::warning` と `GITHUB_STEP_SUMMARY` へ出力。自動ピン更新なし・ビルド停止なし・チェック失敗時も `exit 0`）。
- 取得処理は `scripts/resolve-postgresql.ps1 download`（`versions.json`＋`versions.rss` 照合、`.sha256` 照合必須、`supported:false` 既定拒否、解決版・SHA のログ明示）を使用。実 SHA 値の捏造・ハードコードは一切行わない。
- `#1908`（正式生産ビルド一本化直接入力）および正式生産ビルド `pgextwin/build` には一切触れない。

## 適用対象ファイル（本 PR）
1. `.github/workflows/fleet-rehearsal.yml`（ビルド開始時 `check_postgresql_update.py` 警告追加＋`install-postgresql.ps1` の EDB ZIP 自動解決呼び出し）
2. `scripts/install-postgresql.ps1`（Chocolatey・陳腐化フォールバック表撤去、`resolve-postgresql.ps1 download`＋receipt ログ出力＋`check_postgresql_update.py` 非ブロッキング呼び出し）
3. `.github/workflows/pg_tokenizer-candidate.yml`（`choco_version` 撤去、`check_postgresql_update.py` 警告追加＋`resolve-postgresql.ps1 download`＋receipt ログ出力）
4. `.github/workflows/postgresql-auto-resolution.yml`（`#1905` 整合: `check_postgresql_update.py` パス・警告ステップ追加）
5. `scripts/check_postgresql_update.py`・`tests/test_check_postgresql_update.py`（`#1905` 実証済みスクリプト・単体テスト）
6. `tests/test_staging_wf_pg_auto_resolution_switch.py`（切替・`#1905` 整合・dispatch 入力・公開安全性テスト）
7. `docs/postgresql-auto-resolution-wf-switch-apply-v1/staging-wf-pg-auto-resolution-dispatch-input.json`（Muse 単一ワークフロー dispatch 検証用直接入力）

## Muse 単一ワークフロー dispatch 検証 直接入力

### 第1推奨（単一枠 PG18・最小検証）
- **対象ワークフロー**: `.github/workflows/pg_tokenizer-candidate.yml`（`pg_tokenizer PG18 central contract candidate`）
- **対象リポジトリ / ref**: `pgextwin/pgextwin-build-staging` / `candidate/staging-wf-pg-auto-resolution-switch-v1`
- **入力**:
  - `pg_major`: `18`
  - `expected_commit`: 本 PR の最新 HEAD（40桁 SHA）
- **実行コマンド雛形**:
  ```bash
  gh workflow run pg_tokenizer-candidate.yml \
    --repo pgextwin/pgextwin-build-staging \
    --ref candidate/staging-wf-pg-auto-resolution-switch-v1 \
    -f pg_major=18 \
    -f expected_commit=<PR_1906_HEAD_40_HEX>
  ```
- **期待結果**:
  1. `Warn if a newer PostgreSQL minor is available (warn-only)` が `scripts/check_postgresql_update.py --metadata metadata/postgresql.json` を実行し `exit 0`（マイナー差分時のみ `::warning`＋Step Summary 表示、自動更新なし・ビルド停止なし）。
  2. `Prepare PostgreSQL 18 (versions.json + EDB ZIP auto-resolution)` が Chocolatey を一切呼ばず `scripts/resolve-postgresql.ps1 download --major 18 --dest-dir ... --receipt ...` を実行。
  3. ログに receipt JSON（解決版・ダウンロード URL・`.sha256` 検証済み SHA-256）が明示出力され、`supported:false` 既定拒否と `.sha256` 照合が機能。
  4. 展開済み EDB ZIP から `postgres.exe -V` と `pg_config.exe --version` が PostgreSQL 18.x を返し、ワークフロー全体が `success` で完了。

### 任意追加検証（`fleet-rehearsal.yml`）
- **対象ワークフロー**: `.github/workflows/fleet-rehearsal.yml`（`Private Windows packaging rehearsal`）
- **入力**: `extension`: `vector`、`expected_commit`: 本 PR の最新 HEAD（40桁 SHA）
- **期待結果**: `plan` ジョブで `check_postgresql_update.py` が warn-only 実行され、Windows ジョブの `install-postgresql.ps1` が EDB ZIP 自動解決＋receipt ログ出力＋バイナリ検証を通過。

## 検証経路修正（Run `52453045404` 反映・存在ガード）
- Run `52453045404`（HEAD `767725a6c72b3573c488b8b91b4c0fad66abda3a`）では Step 4（`check_postgresql_update.py` warn-only）および Step 7（`versions.json`＋EDB ZIP 自動解決）はいずれも PASS し、Step 9 のみ `./candidate/pg_tokenizer-central-win32/adapter.ps1` 不在（dot 候補ブランチ専用ファイル）で失敗。
- 対策として `.github/workflows/pg_tokenizer-candidate.yml` に存在ガード（`adapter_check`）を追加。`adapter.ps1` が存在する候補ブランチでは従来の Rust/pgrx＋adapter 経路を無変更のまま実行し、存在しない `#1906` / `main` では自動解決済み `$env:PG_ROOT` に対して自己完結の `initdb.exe` → `pg_ctl.exe start` → `psql.exe -c "SELECT version();"` → `pg_ctl.exe stop` スモークと receipt アップロード（`pg-auto-resolution-wf-switch-receipt`）を実行して完結する。
