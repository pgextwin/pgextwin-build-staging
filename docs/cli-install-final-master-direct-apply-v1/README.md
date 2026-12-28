# CLI 1.0 `install` 直接適用 最終統合入力パック（v1）

- **パック ID**: `cli-install-final-master-direct-apply-v1`
- **状態**: `final-direct-apply-input-only`（**本番未適用・正式収録／公開／実署名／マージ／上流送信／SEO 実登録なし**）
- **対象タスク**: `install直接適用の最終入力 0/1→1/1`
- **CLI 本番動作カウント**: **5/6 件**（`list`, `download`, `verify`, `--version`, `COMMAND --help`） / **CLI 本番 `install` 0/1 件維持**（実 Windows PG18 `hypopg` E2E PASS まで `0/1` のまま維持）

## 概要

本パックは、統合入力 PR `#1715`（63 hunks）とオーナー決定（`2026-12-28 17:09–17:10 JST`）訂正 PR `#1716`（38 hunks 訂正＋`UNIFIED-63` `Program.cs` 退役＋24 hunks 維持）を 1 本に合成し、`cli-v1.0.0` / `1.0.0` 維持により no-op 化した 3 hunks（`UNIFIED-19`・`UNIFIED-20`・`UNIFIED-63`）を退役除外した **最終 60 実質 hunks（EN/JA 30 ペア / 44 ファイル：`pgextwin/catalog` 52 hunks・`pgextwin/build` 8 hunks）** の最終直接適用入力パックです。

### オーナー決定（2026-12-28 17:09–17:10 JST）の反映内容

1. **既存 250 枠 legacy pin**: 旧 build（現 `build-dev`、repo ID `1405931353`、private 凍結維持）の `central-extension-attested.yml` / `refs/heads/main` identity を凍結 allowlist として pin し、新 `pgextwin/catalog`（repo ID `1512723737`, `refs/heads/main`）の真正 Sigstore 署名 grant と完全一致した場合のみ legacy SLSA provenance を受容します。
2. **既存 46 枠（11 拡張）例外**: 個別 attestation の無い 46 枠は、凍結生産証跡 `production-evidence-46.json` の SHA-256（`{{PRODUCTION_EVIDENCE_46_SHA256}}`）を固定した `observed-production` 例外＋一致する `catalog` 署名 grant で `install` 可能にします。
3. **既存 296 枠の再ビルド・再 Release・feed 差し替えなし**: 既存の署名済み feed v1（SHA-256 `dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda`）はそのまま維持します。今後の更新ビルドから新 identity（`pgextwin/build` repo ID `1512723678`, `refs/tags/<releaseTag>`）へ移行し例外から外れます。
4. **CLI 1.0.0 / `cli-v1.0.0` 資産差し替え**: `1.0.1` や CLI `1.1` 分割は採用せず、既存タグ `cli-v1.0.0` の `pgextwin.exe` 資産を `install` 有効化版へ差し替えます（live `main` が既に `cli-v1.0.0` / `"1.0.0"` のため no-op となった `#1715:UNIFIED-19/20/63` の 3 件は退役除外）。

---

## (a) `cli-v1.0.0` EXE 差し替え後 SHA-256 確定時の同時更新対応表

`cli-v1.0.0` の `pgextwin.exe` 資産差し替え後に実測 SHA-256 が確定した時点で、以下の 4 系統（5 箇所）を同時に同一 SHA-256 へ揃えます（旧値 `c83dbc86efda9b4ec965127f636fbdaff1ee578eec33d05376ac1736d17f8233` からの切替）。

| 系統 | 対象リポジトリ / PR | 対象ファイル・箇所 | 置換トークン | 表記規約 | 適用フェーズ |
| --- | --- | --- | --- | --- | --- |
| **SHA256SUMS** | `pgextwin/catalog` Release `cli-v1.0.0` | `SHA256SUMS.txt` の `pgextwin.exe` 行 | `{{CLI_INSTALL_SHA256}}` | 小文字 64-hex | Phase 2 → Phase 3 |
| **公開文書（EN/JA 10 hunks）** | `pgextwin/catalog` & `pgextwin/build` (`main`) | `FINAL-01, 02, 21, 22, 49, 50, 55, 56, 59, 60`（10 ファイル：`catalog` 6 件・`build` 4 件） | `{{CLI_INSTALL_SHA256}}` | 小文字 64-hex | Phase 3 |
| **Feed & Grant メタデータ** | `pgextwin/catalog@main`（repo ID `1512723737`） | 既存署名済み feed v1（`dfafe08b...`）は**差し替えなし維持**。署名 install grant 公開コミットと文書参照 SHA を同期 | `{{CATALOG_GRANT_HEAD}}` / `{{CLI_INSTALL_SHA256}}` | 小文字 40-hex / 小文字 64-hex | Phase 2 → Phase 3 |
| **Scoop 入力** | staging PR `#1685`（`ef0e2096...`） | `docs/seo-cli-distribution-manifests-v1/scoop/bucket/pgextwin.json` L12 `architecture.64bit.hash`（L28–29 autoupdate は `SHA256SUMS.txt` 参照） | `{{CLI_INSTALL_SHA256}}` | 小文字 64-hex | Phase 3 |
| **WinGet 入力** | staging PR `#1685`（`ef0e2096...`） | `docs/seo-cli-distribution-manifests-v1/winget/manifests/p/pgextwin/pgextwin/1.0.0/pgextwin.pgextwin.installer.yaml` L12 `InstallerSha256` ＋ `verification.json` | `{{CLI_INSTALL_SHA256_UPPER}}`（`= upper({{CLI_INSTALL_SHA256}})`） | **大文字 64-hex** | Phase 3 |

---

## (b) 実値投入・適用順序（4 フェーズ）

1. **Phase 1: `cli-v1.0.0` 資産差し替え（1.0.0 維持・`install` 有効化 EXE）**
   - `PGEXTWIN_INSTALL_PLAN` 有効・`1.0.0` 維持・250 枠 legacy pin（`1405931353` / `central-extension-attested.yml` / `refs/heads/main`）・46 枠 `production-evidence-46.json` 例外（`{{PRODUCTION_EVIDENCE_46_SHA256}}`）・独立 policy `AssemblyMetadata`（`{{INSTALL_APPROVAL_WORKFLOW}}`, `{{INSTALL_BUILD_WORKFLOW}}`, `{{INSTALL_SEQUENCE_FLOOR}}`）を組み込んだ `pgextwin.exe` をビルドし、`cli-v1.0.0` 資産を差し替える。
2. **Phase 2: 差し替え後 EXE の SHA-256 確定・`SHA256SUMS.txt` 更新・`catalog` 真正 grant 公開**
   - 差し替え後 `pgextwin.exe` の SHA-256（`{{CLI_INSTALL_SHA256}}` / WinGet 大文字 `{{CLI_INSTALL_SHA256_UPPER}}`）を確定し、`SHA256SUMS.txt` を更新する。
   - `pgextwin/catalog@main`（repo ID `1512723737`）で既存 feed v1（`dfafe08b...`）を差し替えずに真正 Sigstore 署名 install grant を公開し、`{{CATALOG_GRANT_HEAD}}` を確定する。
3. **Phase 3: 公開文書（60 hunks）・feed メタデータ・WinGet/Scoop 入力の SHA 同時揃え適用**
   - 本パックの 60 hunks（EN/JA 30 ペア / 44 ファイル）へ確定値を一括投入して `pgextwin/catalog@main` と `pgextwin/build@main` へ適用する。
   - PR `#1685` の Scoop（小文字）・WinGet（大文字）・`verification.json` の SHA-256 を同一値へ揃える。
4. **Phase 4: 実 Windows PG18 `hypopg` `install` E2E 検証（ここで初めて CLI 本番 `install` 0/1→1/1）**
   - 実 Windows NTFS 上の PostgreSQL 18 に対し、差し替え済み `cli-v1.0.0` `pgextwin.exe` で `hypopg`（`{{HYPOPG_PG18_VERSION}}` / 正整数 `{{HYPOPG_PG18_REVISION}}`）のドライラン → PG 停止 → `--apply` → PG 起動 → `CREATE EXTENSION hypopg;` → `.pgextwin-install\OWNERS.json` 確認を完了する。
   - 実 Windows E2E PASS をもって初めて **CLI 本番 `install` 0/1→1/1** を計上し、停止中の SEO 実登録・上流実送信の再開可否を判定する。

---

## (c) 既存 10 PR との重複 0 監査

- **新規 staging ディレクトリ**: `docs/cli-install-final-master-direct-apply-v1/`（既存 10 PR のいずれともディレクトリ重複 **0 件**）
- **照合済み既存 10 PR**: `#1703`, `#1705`, `#1707`, `#1708`, `#1710`, `#1711`, `#1712`, `#1713`, `#1715`, `#1716`
- **内部重複 hunk**: **0 件**（60 hunks すべて一意の `(target_repo, target_path, before_string)`・かつ全件 `before_string != after_string`）
- **live `main` 上の区間重複**: **0 件**（全 60 hunks が live `pgextwin/catalog@main`・`pgextwin/build@main` 上で厳密 1 回一致・文字区間重なり 0）
- **退役除外（3 件）**: `#1715:UNIFIED-19`・`UNIFIED-20`（`site/{en,ja}/docs/index.md`：`cli-v1.0.0` 維持で no-op 化）および `#1715:UNIFIED-63`（`Program.cs`：`1.0.0` 維持で変更不要）。

---

## 未解決トークン一覧（全 8 件）と置換条件

| トークン | ゲート群 | 適用 hunk 数 | 置換条件 |
| --- | --- | ---: | --- |
| `{{CLI_INSTALL_SHA256}}` | `G1_CLI_V1_0_0_ASSET_REPLACE` | 10（＋`SHA256SUMS.txt`・Scoop・WinGet大文字） | `cli-v1.0.0` 資産差し替え後の `install` 有効化 `pgextwin.exe` 実測小文字 64-hex SHA-256（WinGet L12 は大文字変換 `{{CLI_INSTALL_SHA256_UPPER}}`） |
| `{{PRODUCTION_EVIDENCE_46_SHA256}}` | `G2_LEGACY_PIN_AND_46_EXCEPTION` | 6 | 46 枠（11 拡張）`observed-production` 例外用に凍結した `production-evidence-46.json` の小文字 64-hex SHA-256 |
| `{{INSTALL_APPROVAL_WORKFLOW}}` | `G2_INDEPENDENT_POLICY` | 6 | `pgextwin/catalog`（repo ID `1512723737`, `refs/heads/main`）向けに pin する `AssemblyMetadata` `InstallApprovalWorkflow` ファイル名 |
| `{{INSTALL_BUILD_WORKFLOW}}` | `G2_INDEPENDENT_POLICY` | 6 | 今後の更新ビルド用 `pgextwin/build`（repo ID `1512723678`, `refs/tags/<releaseTag>`）向けに pin する `AssemblyMetadata` `InstallBuildWorkflow` ファイル名 |
| `{{INSTALL_SEQUENCE_FLOOR}}` | `G2_INDEPENDENT_POLICY` | 6 | `AssemblyMetadata` `InstallSequenceFloor` の正整数（`>= 1`） |
| `{{CATALOG_GRANT_HEAD}}` | `G3_CATALOG_SIGNED_GRANT` | 4 | 既存 feed v1 非差し替えのまま真正 Sigstore 署名 install grant を公開した `pgextwin/catalog@main` の 40-hex コミット SHA |
| `{{HYPOPG_PG18_VERSION}}` | `G4_REAL_WINDOWS_PG18_E2E` | 6 | 実 Windows PG18 E2E PASS 済みの既存凍結 `hypopg` PG18 パッケージ版（再ビルド・再 Release なし） |
| `{{HYPOPG_PG18_REVISION}}` | `G4_REAL_WINDOWS_PG18_E2E` | 6 | 実 Windows PG18 E2E PASS 済みの既存凍結 `hypopg` PG18 正整数 `packagingRevision`（`> 0`） |

## 検証コマンド

```bash
python3 -m unittest discover -s docs/cli-install-final-master-direct-apply-v1 -p 'test_*.py' -v
```
