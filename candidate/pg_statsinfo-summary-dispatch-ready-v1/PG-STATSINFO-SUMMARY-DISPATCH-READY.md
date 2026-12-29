# `pg_statsinfo` PG18 単枠 Summary (`-r Summary`) 検証 Dispatch-Ready 直接入力

- **分子の増分**: `pg_statsinfo Summary検証dispatch-ready` **`0/1 → 1/1`**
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

## 3. 未検証項目

1. **PG 19 実験的フォワードポートのネイティブ daemon/reporter・Summary 完走**: `#1790` HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`（`pg_getopt_ctx.c` 追加後）の PG 19 実ランナー再検証は未完了（上流 PG 19 公式対応未宣言）
2. **PG 15–17 の中央 Build 契約展開**: `#1858` は PG 18（`18.0` / `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`）単枠のみ検証済みであり、PG 15–17 の中央 Build 化は未着手
3. **Catalog / CLI 監視一式 install 契約（`#1857`）の本番反映およびオーナー承認**: 6 メンバー配置・`hasPatches: true`・ライセンス通知・正式採用 PG 範囲の最終承認
4. **正式ビルド公開・署名**: 正式公開日・アセット URL・SHA-256・署名付き install grant（現行署名禁止下では未実施）
