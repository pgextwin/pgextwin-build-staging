# `pg_statsinfo` PG18 単枠 Summary (`-r Summary`) 検証 Dispatch-Ready 直接入力

- **分子の増分**: `pg_statsinfo Catalog/CLI実測の dispatch-ready確認` **`0/1 → 1/1`**（既存 `Summary検証dispatch-ready` 契約へ 2 スナップショット取得条件・比較手順・期待差分 10 項目・フェーズ別失敗切り分け・`#1889` 整合を補完）
- **最新一括判断入力との整合**: `#1889`（HEAD `8f8ded772ae8f0aaf30c29e12b25c02afbedde15`）の条件付き技術確認項目（`pg_statsinfo` PG18 監視セット単枠、`#1858` Run `52392486265` PASS・`#1857` Catalog/CLI 6 メンバー契約・`#1879` dispatch-ready）と一致。新規分母・新規ゲート・新規未完了項目の追加なし。
- **正式な移植分子**: **`0/1`（不変）** — Muse による単一枠 dispatch 検証とオーナー承認完了まで動かさない
- **照合済み既存 staging ドラフト PR（重複作成なし）**:
  - `#1790` (`candidate/pg-statsinfo-summary-cross-pg-v1`, HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`): PG15–19 単枠ネイティブ Summary (`-r Summary`) 2 スナップショット候補・非 PIPE 待機修正済み（PG18 Run `52339153832` PASS、PG15 `52342041477` / PG16 `52343605329` / PG17 `52347724611` PASS）
  - `#1858` (`rehearsal/pg-statsinfo-central-build-input-v1`, HEAD `5bdcb426ade9f920ac276d709fb6594115174be8`): PG18 中央 Build 監視一式契約（`candidate.patch` SHA-256 `f5c889c290e5636103b729e300fcf30e18a33f9960c34e417b29b8f40f1bee7b`、Test Contract v2、`invoke-central-build.ps1`、unsigned finalizer、Run `52392486265` PASS）
  - `#1857` (`candidate/pg-statsinfo-monitoring-catalog-install-v1`, HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`): Catalog/CLI 監視一式 install 契約
  - `#1865` (`rehearsal/pg-statsinfo-formal-inclusion-dispatch-input-v1`, HEAD `bebe0870e2d5fa115e6f1e7b3fe27e2a174ced8d`): 正式収録準備・dispatch 入力票
- **安全ガード**: ドラフト PR のみ。正式収録・公開・署名・マージ・上流送信・dispatch 実行は未実施。グループ A（旧 1）・`odbc_fdw`（旧 2）・dot 担当 4 拡張・共有 `scripts/`・正式 `extensions/` は非変更。

---

## 1. 既存候補の Dispatch 可否検証と不足分補完

- GitHub Actions 登録済みワークフロー: `.github/workflows/statsinfo-win32-probe.yml`（Workflow ID: `471537055`、`active`）
- すでに `#1858`（中央 Build＋Summary 統合ルート）および `#1790`（単体 Summary 検証ルート）の双方に実体が存在するため、本 PR ではワークフロー・パッチを重複生成せず、**PG18 単枠 Summary (`-r Summary`) の即 dispatch 入力と起動待ち `cancelled` 再発防止ガード契約**のみを最小構成で補完する。

### 推奨 Dispatch 方法（Muse 実行用・PG18 単一枠）

| 優先 | ルート | Workflow / ID | Ref（branch） | Inputs | 期待成果物（receipt のみ） |
| --- | --- | --- | --- | --- | --- |
| **第 1 推奨（中央 Build＋Summary 一貫）** | `#1858` 中央監視一式 | `.github/workflows/statsinfo-win32-probe.yml` (`471537055`) | `rehearsal/pg-statsinfo-central-build-input-v1` | `pg_major=18`, `expected_commit=5bdcb426ade9f920ac276d709fb6594115174be8` | `statsinfo-central-receipt.json`（`status=PASS`, `packageMemberCount=6`, `nativeSmokeCompleted=true`, `nativeSummary` 10 項目一致, `cleanup=true`, バイナリ非アップロード） |
| **第 2 選択肢（単体 Summary 再確認）** | `#1790` 単体 2-snapshot Summary | `.github/workflows/statsinfo-win32-probe.yml` (`471537055`) | `candidate/pg-statsinfo-summary-cross-pg-v1` | `pg_major=18`, `expected_commit=e4e470183931ef6c45afc4e918e35e930112eff5` | `statsinfo-summary-receipt.json`（`status=PASS`, 同一インスタンス 2 スナップショット, `reporterListRowsMatched=2`, `summaryFieldsMatched=10`, `reporterExit=0`, `cleanup=true`） |

※ 通常の `pgextwin/build` `build-extension.yml` は署名/attestation を含むため、現行署名禁止下では dispatch しない。

---

## 2. 起動待ち `cancelled` 再発防止ガード（待機条件・タイムアウト）

前回の起動待ち `cancelled`（`#1790` Run `52333575145`）は、`pg_ctl start` が起動した常駐子プロセス（`pg_statsinfod.exe` / バックグラウンドワーカー）が継承した標準出力 `PIPE` ハンドルを保持し続け、Windows の `subprocess.communicate` が `TimeoutExpired` 後もリーダースレッド join で無期限ブロックしたことが直接原因だった。また `#1858` Run `52389242829` では OS ログインロール既定値による `SQLSTATE 28000` 失敗が発生した。

本契約では以下を必須再発防止条件として固定し、静的＋実プロセス単体テストで検証する:

1. **非 PIPE スクラッチファイル捕捉（`file_capture`）**: `pg_ctl start` / `pg_ctl stop` を含む全サブプロセスで `stdout=PIPE` / `stderr=PIPE` を禁止し、ランナー固有スクラッチディレクトリ内の通常ファイルへリダイレクトする（子プロセスがハンドルを保持しても親 `pg_ctl` 終了と同時に制御が返る）。
2. **有界待機・明示タイムアウト**:
   - `pg_ctl -D <data> -l pg.log -t 60 -w start`（外側タイムアウト `90s`）
   - `pg_statsinfod.exe` 起動確認ポーリング: `1s` 間隔・上限 `30s`（対象ランナーの実行パス厳密一致）
   - SQL クエリタイムアウト: `PGOPTIONS="-c statement_timeout=30000 -c DateStyle=ISO,YMD -c IntervalStyle=postgres"`
   - `pg_statsinfo.exe -r Summary -i <id> -b <begin> -e <end>` 外側タイムアウト `60s`
   - 停止: `pg_ctl -m immediate -t 30 -w stop`（外側タイムアウト `45s`）＋残存 `pg_statsinfod.exe` の `Stop-Process -Force` 清掃確認（`20s`）
   - ジョブ全体タイムアウト: `#1790` `25m` / `#1858` `60m`
3. **ロール解決固定（`SQLSTATE 28000` 回避）**: テストフィクスチャの `repository_server` / `target_server` を `initdb` 既存 `postgres` ロール＋loopback `PGPORT` へ明示固定する。
4. **失敗時有界診断・確実な清掃**: `daemon` フェーズ失敗時は最大 3 ログファイル各末尾 `4096 B` のみ出力し、`finally` でスクラッチ・ZIP・ソースを確実に削除した上で receipt JSON のみ `if: always()` でアップロードする。

---

## 2.5. `-r Summary` 2 スナップショット差分検証の詳細仕様（取得条件・比較手順・期待 10 項目・判定基準・失敗切り分け）

### 対象バージョン・前提
- **主対象（単一枠）**: PostgreSQL **`18`（`18.7` / Windows x64）**、`ossc-db/pg_statsinfo` tag **`18.0`**（commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`）、`#1858` 中央 Build 契約（`candidate.patch` SHA-256 `f5c889c290e5636103b729e300fcf30e18a33f9960c34e417b29b8f40f1bee7b`、6 メンバー配置＝`#1857` Catalog/CLI 契約と整合）。
- **参考（単体 probe 既 PASS 枠）**: `#1790` で PG `15`（Run `52342041477`）・PG `16`（Run `52343605329`）・PG `17`（Run `52347724611`）・PG `18`（Run `52339153832`）が PASS 済み。PG `19` は上流未宣言のため今回対象外。

### スナップショット取得条件（使い捨て loopback クラスタ）
1. `initdb.exe -D <data> -U postgres --auth=trust -E UTF8` で使い捨てクラスタを作成し、`postgresql.conf` に `listen_addresses = '127.0.0.1'`、`shared_preload_libraries = 'pg_statsinfo'`、`pg_statsinfo.repository_server = 'host=127.0.0.1 port=<port> dbname=postgres user=postgres'`、`pg_statsinfo.target_server = 'host=127.0.0.1 user=postgres'`、`pg_statsinfo.snapshot_interval = 1min`、`pg_statsinfo.enable_maintenance = 'off'` を設定する。
2. `pg_ctl start` 後、`pg_statsinfod.exe` の実パス一致プロセス起動（上限 `30s`）とリポジトリ関数・テーブル準備（`statsinfo.snapshot(text)`・`statsrepo.snapshot`・`statsrepo.get_summary(bigint,bigint)`、上限 `80s`）を確認する。
3. 開始スナップショット取得: `SELECT statsinfo.snapshot('pgextwin-summary-begin');` を実行し、`statsrepo.snapshot` から `(snapid=b, instid=i)` の 1 行出現を待機する。
4. 差分生成ワークロード実行: 実トランザクション（`BEGIN; CREATE TEMP TABLE statsinfo_summary_probe(x integer); INSERT INTO statsinfo_summary_probe VALUES (1),(2); COMMIT;` および `BEGIN; INSERT INTO statsinfo_summary_probe VALUES (3); ROLLBACK;`）＋ `SELECT pg_stat_force_next_flush();` を実行し、`2s` 待機する。
5. 終了スナップショット取得: `SELECT statsinfo.snapshot('pgextwin-summary-end');` を実行し、`statsrepo.snapshot` から `(snapid=e, instid=j)` を取得する。`e > b`・`i == j`（同一インスタンス）・`extract(epoch FROM (e.time - b.time)) > 0` を必須条件とする。

### 比較手順と期待される差分項目（10 項目）
1. **スナップショット一覧照合（`reporter-list`）**: `pg_statsinfo.exe -l -i <i> -h 127.0.0.1 -p <port> -U postgres -d postgres` を実行し、`Snapshot List` 見出し配下に `b`・`e` の 2 行が同一 `instid` で各 1 回ずつ出現することを確認する（`reporterListRowsMatched == 2`）。
2. **Summary 出力 vs SQL 正本照合（`reporter-summary`）**: `statsrepo.get_summary(b, e)` の 10 列テキスト結果と、`pg_statsinfo.exe -r Summary -i <i> -b <b> -e <e> -h 127.0.0.1 -p <port> -U postgres -d postgres` の出力を突き合わせる。
3. **期待される差分項目（全 10 項目完全一致）**:
   - `Database System ID` / `Host` / `Port` / `PostgreSQL Version`
   - `Snapshot Begin` / `Snapshot End` / `Snapshot Duration`（正の経過時間）
   - `Total Database Size` / `Total Commits`（`>= 0`） / `Total Rollbacks`（`>= 0`）

### 判定基準（PASS 条件）
- `status == "PASS"`、`phase == "complete"`、`sameInstance == true`、`len(snapshotIds) == 2`（`snapshotIds[1] > snapshotIds[0]`）
- `reporterListRowsMatched == 2`、`summarySQLRows == 1`、`summaryFieldsMatched == 10`、`reporterExit == 0`
- 出力レポートに `STATSINFO Report (host: ...)` と単一の `/* Summary */` セクションが存在すること
- 第 1 推奨ルート（`#1858`）では併せて `packageMemberCount == 6`・`nativeSmokeCompleted == true`・`cleanup == true`・`rawPackageUploaded == false`・`signature == false`・`publication == false` を満たすこと

### 失敗時の切り分け（`receipt.phase` 基準）

| `receipt.phase` | 主な失敗原因 | 確認ポイント・対処方針 |
|---|---|---|
| `prepare` / `build` | single-frame 識別子不一致（`expected_commit` / `pg_major`）、EDB ZIP SHA-256 不一致、`candidate.patch` 適用・MSVC コンパイル失敗 | `ref` と `expected_commit` の一致、EDB ZIP ハッシュ、コンパイルログ `COMPILE_FAIL` / `FAILED_COUNT` を確認 |
| `initialize` / `initdb` | 既存 `pg_statsinfod.exe` の残存または `RUNNER_TEMP` ACL 制約による `initdb` 失敗 | 既存プロセス競合と `runner_scratch` 権限継承を確認 |
| `daemon` | `pg_ctl start` タイムアウト、`pg_statsinfod.exe` 未起動、`SQLSTATE 28000` ロール解決失敗 | コンソール出力の `DAEMON_DIAGNOSTIC`（最大 3 ログ各末尾 `4096 B`）で `pg.log` / `csvlog` と `repository_server` / `target_server` の `user=postgres` 固定を確認 |
| `snapshot-begin` / `snapshot-end` | リポジトリ準備待機（`80s`）タイムアウト、同一インスタンス条件違反（`i != j` / `e <= b` / `elapsed <= 0`） | `statsinfo.snapshot(text)`・`statsrepo.snapshot` の作成状態と `pg_statsinfod` 稼働有無を確認 |
| `reporter-list` / `reporter-summary` | `-l` の 2 行不一致、`-r Summary` の 10 項目欠落・重複・`statsrepo.get_summary` 値不一致、負のトランザクション件数 | `PGOPTIONS`（`DateStyle=ISO,YMD`・`IntervalStyle=postgres`）・`PGTZ=UTC` と `verify_summary` の例外メッセージを確認 |
| `cleanup` | 停止後 `pg_statsinfod.exe` 残存またはスクラッチ削除失敗 | `pg_ctl -m immediate -t 30 -w stop` と `Stop-Process -Force` 実行ログを確認 |

---

## 3. 未検証項目

1. **PG 19 実験的フォワードポートのネイティブ daemon/reporter・Summary 完走**: `#1790` HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`（`pg_getopt_ctx.c` 追加後）の PG 19 実ランナー再検証は未完了（上流 PG 19 公式対応未宣言）
2. **PG 15–17 の中央 Build 契約展開**: `#1858` は PG 18（`18.0` / `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`）単枠のみ検証済みであり、PG 15–17 の中央 Build 化は未着手
3. **Catalog / CLI 監視一式 install 契約（`#1857`）の本番反映およびオーナー承認**: 6 メンバー配置・`hasPatches: true`・ライセンス通知・正式採用 PG 範囲の最終承認
4. **正式ビルド公開・署名**: 正式公開日・アセット URL・SHA-256・署名付き install grant（現行署名禁止下では未実施）
