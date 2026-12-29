# pg_statsinfo 監視一式 正式収録準備・dispatch可能な入力票（direct input v1）

- **対象**: `pg_statsinfo` 監視一式（`ossc-db/pg_statsinfo` 由来: エージェント DLL・バックグラウンドデーモン EXE・CLI レポータ EXE を含む 6 構成ペイロード。別リポジトリの `pg_stats_reporter` 等は既存 staging 契約対象外）
- **進捗増分**: `pg_statsinfo` 正式収録準備の直接入力 **`0/1 → 1/1`**（+1）。正式移植・正式収録・公開は **`0/1` のまま不変**。
- **既存 staging ドラフト PR との非重複・役割分担**:
  - `staging PR #1790`（`candidate/pg-statsinfo-summary-cross-pg-v1`, HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`）: ネイティブ 2 スナップショット Summary 実証・PG 15–19 単枠移植パッチ群
  - `staging PR #1832`（`rehearsal/pg-statsinfo-release-copy-direct-input-v1`, HEAD `23f91ba337b46fc37d4d932ec83d646231d161d1`）: Website / Catalog 紹介文および GitHub Discussions 告知短文（EN/JA）の正本
  - `staging PR #1857`（`candidate/pg-statsinfo-monitoring-catalog-install-v1`, HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`）: Catalog / CLI 側 6 ペイロード導入契約（署名配置・`BuildPlan`・`OWNERS`・PE 種別/x64・デーモン停止確認・`share/contrib` 保護ロールバック）
  - `staging PR #1858`（`rehearsal/pg-statsinfo-central-build-input-v1`, HEAD `5bdcb426ade9f920ac276d709fb6594115174be8`）: PG 18 中央 Build 監視一式契約（`candidate.patch`・Run `52392486265` `success`）
  - **本パック（v1）**: 上記 4 PR の成果物を再掲せず、Build（`#1858`）・Cross-PG（`#1790`）・Catalog/CLI（`#1857`）・公開文面（`#1832`）・`not-included.json` 削除同期を 1 つの**後段即 dispatch 可能な入力票**および**適用・未確定解消手順**に統合する。
- **安全ガード**: `draftOnly: true` / `dispatched: false` / `merged: false` / `published: false` / `formallyIncluded: false` / `signed: false` / `upstreamSent: false` / `billed: false` / `repoMutated: false`
- **照合日**: `2026-12-29`（JST）

---

## 1. 監視一式コンポーネント別 dispatch 可能入力の要点

| コンポーネント / 契約層 | 固定 tag / commit・根拠 PR | 対象 PG 枠 | 依存関係・構成 | ライセンス / notice | 確認済み検証状況 |
| --- | --- | --- | --- | --- | --- |
| **PG 18 中央 Build 監視一式**（エージェント DLL＋デーモン EXE＋レポータ EXE＋SQL/control 等 6 ペイロード） | `ossc-db/pg_statsinfo` tag `18.0` / commit `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`（`#1858`, HEAD `5bdcb426ade9f920ac276d709fb6594115174be8`, Build preimage `93f49fe5102a19fe524049d520467feab73571eb`, `candidate.patch` SHA-256 `f5c889c290e5636103b729e300fcf30e18a33f9960c34e417b29b8f40f1bee7b`） | **PG 18**（PG 18.7 / choco `18.7.1`） | Windows x64 MSVC ネイティブビルド（EDB PG 18.7・PG ソースアーカイブ・Windows 移植パッチ 12 ファイル構成）。実行時ループバック `repository_server` / `target_server` 接続 | 上流 `ossc-db/pg_statsinfo` ライセンスハッシュ固定済み・ZIP 内検証済みメタデータ（最終配布 `LICENSE` / `THIRD-PARTY-NOTICES.md` は正式ビルド確定時に照合） | `.github/workflows/statsinfo-win32-probe.yml`（workflow ID `471537055`）Run `52392486265` **`success`** |
| **PG 15 / 16 / 17 単枠移植候補** | `#1790`（HEAD `e4e470183931ef6c45afc4e918e35e930112eff5`、`candidate/pg_statsinfo-win32/summary-matrix-pins.json`）: PG 15 `REL15_3-2` (`bd528feb`…), PG 16 `REL16_1` (`6e5dfae9`…), PG 17 `REL17_0-2` (`ac5a2ff7`…) | PG 15 / 16 / 17（単枠手動指定） | EDB 公式チェックサム sidecar 5/5・PG ソースアーカイブ SHA 5/5・各 PG 用 `win32-port-pg15/16/17.patch` | `#1790` でライセンスハッシュ固定済み（最終同梱通知は正式ビルド時に照合） | `#1790` 側 `statsinfo-win32-probe.yml` で複数単枠 `success`（Runs `52339153832`, `52342041477`, `52343605329`, `52347724611`, `52352963762`）。PG 15–17 中央 Build 契約化は未実施 |
| **PG 19 実験的前方移植候補** | `#1790`（`18.0` `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7` からの実験的前方移植、`win32-port-pg19.patch`；上流公式 PG 19 対応は未宣言） | PG 19（実験枠のみ） | PG 18 と同一ベースソース＋PG 19 実験パッチ | 上記と同じ | 実験的プローブ扱い（正式収録可否はオーナー判断待ち） |
| **Catalog / CLI 導入契約（6 ペイロード）** | `#1857`（HEAD `ad9393f7fca788703c1bf386ebfa32071e708ab9`、`pgextwin/catalog` base `75b7d405f459c2a9afac62feb8b08974f950b27c`） | `pg_statsinfo` 専用 6 ペイロード（一般化なし） | `pgextwin` CLI（.NET SDK `11.0.100`）、`Catalog #29` 来歴パッチと非競合合成確認済み | 既存 grant スキーマ・本番 registry 非変更 | ローカル検証 PASS（grant `6/6`, `#29` 合成 `7/7`, validate `6/6`, postimages `11/11`）。Windows `cli-contract-fixtures.yml` 実測は未実施 |

---

## 2. 適用可能な確定文言（EN / JA）

- **Catalog `not-included.json` 同期説明（EN）**:
  > Upon formal inclusion of `pg_statsinfo` in `registry/current.json`, remove the `pg_statsinfo` entry (`in-progress`, last reviewed `2026-12-21`) from `site/data/not-included.json` in the same catalog update so the included catalog and non-included list remain consistent.
- **Catalog `not-included.json` 同期説明（JA）**:
  > `pg_statsinfo` を `registry/current.json` に正式収録する際は、同一のカタログ更新で `site/data/not-included.json` から `pg_statsinfo` の項目（`in-progress`、最終確認日 `2026-12-21`）を削除し、収録済み一覧と非収録一覧の整合性を維持します。
- **監視一式 Windows 移植・dispatch 引き継ぎ短文（EN）**:
  > `pg_statsinfo` (`ossc-db/pg_statsinfo`, PG 18 tag `18.0` / `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`) has a verified Windows x64 central-build monitoring-set probe (`#1858`, Run `52392486265`) and a companion 6-payload Catalog/CLI install contract (`#1857`). Formal inclusion remains gated on `cli-contract-fixtures.yml` Windows verification, final PG major range (PG 18 first vs. PG 15–17/19), OS-statistics limitation wording, and owner sign-off.
- **監視一式 Windows 移植・dispatch 引き継ぎ短文（JA）**:
  > `pg_statsinfo`（`ossc-db/pg_statsinfo`、PG 18 タグ `18.0` / `add354cc3ad2ef9ad0cb2bca9ac0beba026c81d7`）は PG 18 中央 Build 監視一式プローブ（`#1858`、Run `52392486265`）通過済みで、対応する 6 ペイロード Catalog/CLI 導入契約（`#1857`）も整備済みです。正式収録は Windows 上の `cli-contract-fixtures.yml` 実測、確定 PG メジャー範囲（PG 18 先行か PG 15–17/19 拡張か）、Windows 固有制限表記、およびオーナー承認の完了後に実施します。

---

## 3. 後段適用手順（オーナー承認後・順次実行）

1. **Catalog/CLI 側 Windows 契約検証（`#1857`）**: `pgextwin/catalog` 候補ブランチへ `#1857` パッチを適用し、`cli-contract-fixtures.yml`（`windows-2022`、`permissions: contents: read`）を手動実行して .NET SDK `11.0.100` ビルド・6 ペイロード契約テストの PASS を確認する。
2. **正式採用 PG メジャー範囲の確定**: PG 18（`18.0`）単独先行とするか、PG 15–17（`#1790`）の中央 Build 契約化を待つか、実験的 PG 19 を除外するかをオーナーが決定する。
3. **正式ビルド・署名（`pgextwin/build`）**: オーナー承認済み PG 枠で正式ビルド・署名・リリースを実施し、アセット URL・SHA-256・署名付き install grant・最終 `LICENSE` / `THIRD-PARTY-NOTICES.md` を確定する。
4. **カタログ・Website 同時反映（`pgextwin/catalog`）**:
   - `registry/current.json` へ正式エントリを追加し、同一 PR で `site/data/not-included.json` から `pg_statsinfo` を削除する。
   - `site/data/package-meta.json`（`hasPatches: true`・`officialUrl: https://github.com/ossc-db/pg_statsinfo`・確定日付）および `site/data/package-limitations.json`（Windows 常駐デーモン運用・OS 統計取得範囲の確定文面）を反映する。
   - `#1832` の公開文面（EN/JA）の要確認箇所を確定値へ差し替え、`python3 tools/site/build_site.py --check` および `tools/site` 単体テスト PASS を確認する。

---

## 4. 未確定事項（未確定・確定条件・確認先・オーナー判断要否）

1. **`pgextwin/catalog` 側 `cli-contract-fixtures.yml` の Windows 実測完了（`#1857`）**
   - 確定条件: `#1857` パッチ適用後の候補ブランチ上で `cli-contract-fixtures.yml`（`windows-2022`、.NET SDK `11.0.100`）が PASS し、6 ペイロード導入・ロールバック契約の Windows 動作証跡が取得されること
   - 確認先: `pgextwin/catalog` 候補 PR・`cli-contract-fixtures.yml` 実行レシート
   - オーナー判断要否: 不要（技術検証完了が前提、dispatch 承認のみ）
2. **正式収録の対象 PG メジャーバージョン範囲（PG 18 単独先行 vs PG 15–17 拡張 vs PG 19 実験枠採否）**
   - 確定条件: 中央 Build 契約済みの PG 18（`18.0`）のみで先行収録するか、PG 15–17（`#1790` の `REL15_3-2` / `REL16_1` / `REL17_0-2`）の中央 Build 契約化を含めるか、上流未宣言の PG 19 実験枠を除外するかの最終決定
   - 確認先: `staging PR #1790` / `#1858` 証跡・オーナー承認記録
   - オーナー判断要否: **要判断**
3. **別リポジトリ監視周辺ツール（`pg_stats_reporter` 等）の扱い**
   - 確定条件: 今回の監視一式を `ossc-db/pg_statsinfo` 単体（エージェント DLL＋デーモン EXE＋レポータ EXE＋SQL/control の 6 ペイロード）に限定し、`pg_stats_reporter` 等は別枠／対象外とする前提の最終確認
   - 確認先: `staging PR #1857` / `#1858` 契約定義・オーナー判断
   - オーナー判断要否: **要判断**
4. **Windows 移植版における機能制限表記（`site/data/package-limitations.json`）および運用手順の確定**
   - 確定条件: Windows ネイティブ環境での常駐デーモン管理・OS 統計取得範囲・既定 conninfo（ループバック／ロール指定）の差異を `package-limitations.json`（EN/JA）および公開文面（`#1832`）へどう記載するかの確定
   - 確認先: `#1790` / `#1858` 実測ログ・`#1832` 公開文面・オーナー承認
   - オーナー判断要否: **要判断**
5. **正式採用バージョン・`packagingRevision`・最終ライセンス通知（`LICENSE` / `THIRD-PARTY-NOTICES.md`）**
   - 確定条件: 採用版・`packagingRevision`（Windows 移植パッチ込み）および最終配布 ZIP 同梱のライセンス／通知ファイル一式の照合承認
   - 確認先: 正式ビルド成果物・オーナー承認記録
   - オーナー判断要否: **要判断**
6. **正式パッケージ公開日・アセット URL・SHA-256・署名付き install grant および `not-included.json` 削除適用**
   - 確定条件: `pgextwin/build` での正式ビルド・署名・リリース公開完了および `pgextwin/catalog` での `registry/current.json` 追加＋`site/data/not-included.json` 同時削除の確認
   - 確認先: `pgextwin/build` 正式リリース・`pgextwin/catalog` 正式収録 PR
   - オーナー判断要否: **要判断**（正式公開承認）

## 6. 即 dispatch 仕様（実測定義ベース・dispatch 未実施 / `2026-12-29 13:08 JST` 追記）

- **関連参照追加**: `#1879`（`candidate/pg-statsinfo-summary-dispatch-ready-v1`, HEAD `db353003fd45e8a15b736cf6a04c9e7aa1cc768a`）
- **親分子不変**: `pg_statsinfo` 移植 `0/1`・正式収録 `0/1`（本差分更新で `workflow_dispatch`・正式収録・公開・署名・マージは未実施）。

### 6-1. Track A: PG18 中央 Build 監視一式 probe（PASS 済み・再 dispatch 原則不要）
- **対象リポジトリ / Workflow**: `pgextwin/pgextwin-build-staging`（ID `1504524330`） / `.github/workflows/statsinfo-win32-probe.yml`（Workflow ID `471537055`）
- **`ref`**: `rehearsal/pg-statsinfo-central-build-input-v1`（PR `#1858`）
- **必須 inputs**: `pg_major="18"`（choice `['18']`）、`expected_commit="5bdcb426ade9f920ac276d709fb6594115174be8"`（40桁小文字 SHA）
- **任意 inputs**: なし（`none`）
- **期待成果物・成功判定**: `statsinfo-central-receipt.json`（Run `52392486265` / Artifact `18090283787` で既に PASS：`packageMemberCount=6`, `placementChecks=18`, `nativeSummary.status="PASS"`, `snapshotIds=[1,2]`, `summaryFieldsMatched=10`, `reporterListRowsMatched=2`, `reporterExit=0`, `cleanup=true`）。`#1858` HEAD 変更がない限り再 dispatch 不要。
- **失敗時ログ・再実行可否**: `GITHUB_RUN_ATTEMPT == 1` 制約のため GitHub Actions の Re-run 不可。`statsinfo-central-receipt.json` の `phase`/`status` と失敗ステップログを確認のうえ新規 `workflow_dispatch` を実施。

### 6-2. Track B: `#1857` Catalog/CLI Windows ネイティブ実測（残る技術実測 `0/1`）
- **対象リポジトリ / Workflow**: `pgextwin/catalog`（ID `1512723737`） / `.github/workflows/cli-contract-fixtures.yml`（Workflow ID: **未確認**）
- **`ref`**: **未確認**（`#1857` の `catalog-candidate.patch` を `pgextwin/catalog` base `75b7d405`［PR `#29` 適用後］へ適用した候補ブランチ作成後に確定）
- **必須 inputs**: `expected_commit` = **未確認**（上記候補ブランチの最終 40 桁 SHA 確定後に設定）
- **任意 inputs**: なし（`none`）
- **ワークフロー制約（`#1857` パッチ適用後）**: `github.event_name == 'workflow_dispatch' && github.repository == 'pgextwin/catalog' && github.repository_id == '1512723737' && github.run_attempt == 1 && github.sha == inputs.expected_commit`（`windows-2022` / `.NET SDK 11.0.100` / `timeout-minutes: 35` / `permissions: contents: read`）
- **期待成果物・成功判定**: `pgextwin-cli-fixture-receipt.json`（`schema="pgextwin.cli-contract-fixture-receipt/v1"`, `fixtureOnly=true`, `realPgApply=false`, `realSignature=false`, `formalBindingCount=0`）および `test_inventory_consistency.py`・`test_materialize_current_registry.py`・`test_build_install_grant.py`・`run-cli-contract-fixtures.ps1`・`run-signed-feed-connection.ps1`（通常＋`-FullRosterNativeBridge`）全 PASS。
- **失敗時ログ・再実行可否**: `github.run_attempt == 1` 制約のため Re-run 不可。`pgextwin-cli-fixture-receipt.json` と失敗ステップログを確認し、修正コミット後に新しい 40 桁 SHA で新規 `workflow_dispatch` を実施。

## 7. カタログ・リリース説明 清書文面（日本語／英語・誇張なし）

- **カタログ紹介文（JA）**:
  > PostgreSQL 18（Windows x64）向けの統計情報・稼働メトリクス収集監視セットです。エージェント DLL、常駐デーモン EXE、レポータ EXE、および SQL/control ファイル一式を含みます。Windows 固有の運用手順や OS 統計取得範囲の差異はパッケージ制限事項ページをご確認ください。
- **カタログ紹介文（EN）**:
  > A PostgreSQL 18 (Windows x64) monitoring set for collecting database statistics and operational metrics, packaging the agent DLL, daemon EXE, reporter EXE, and SQL/control files. See the package limitations page for Windows-specific daemon management and OS-metric scope.
- **リリース説明文（JA）**:
  > pg_statsinfo（上流 18.0 ベース、Windows x64 / PostgreSQL 18 向け監視セット）を追加しました。エージェント DLL・デーモン EXE・レポータ EXE・SQL/control の 6 ペイロードを同梱し、Windows 上での 2 スナップショット差分（-r Summary）および導入・ロールバック契約を検証しています。対象は PostgreSQL 18（x64）であり、他メジャーバージョンの正式収録は別途判断となります。
- **リリース説明文（EN）**:
  > Added pg_statsinfo (based on upstream 18.0) as a Windows x64 monitoring set for PostgreSQL 18, including the 6-payload set (agent DLL, daemon EXE, reporter EXE, and SQL/control files) with verified Windows two-snapshot summary (-r Summary) and install/rollback contract checks. This release targets PostgreSQL 18 (x64) only.
