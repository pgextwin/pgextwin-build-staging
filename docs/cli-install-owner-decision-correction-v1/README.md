# CLI Install 統合直接適用入力（`#1715`）オーナー決定（`2026-12-28 17:09〜17:10 JST`）反映訂正パック（`v1`）

本パックは、前回の統合直接適用入力（staging ドラフト PR `#1715`、全 63 hunks）を **オーナー決定（`2026-12-28 17:09〜17:10 JST`）** と全件照合し、矛盾する箇所を **EN/JA 対称の訂正 hunk（19 ペア・38 hunks）** と **不要化コード hunk（1 件）** として切り出し、矛盾の無い **24 hunks を訂正不要と確定** した下流訂正パックです（既存 PR `#1715` 自体は変更しません）。

> **重要（未完了状態の維持）**:
> 本パックは **オーナー決定反映のための直接適用訂正入力のみ** であり、`CLI 本番 install` の完了を意味しません。
> 現時点の実態は **CLI 本番動作 5/6 件・CLI 本番 install 0/1 件（未完了）** のまま維持されます（SEO 実登録・上流実送信は install 完成まで停止）。

## 1. 反映したオーナー決定（`2026-12-28 17:09〜17:10 JST`）

- **既存 250 枠の凍結 legacy pin 受容**: 旧ビルド（repo ID `1405931353`、`central-extension-attested.yml` / `refs/heads/main`、private 凍結維持）を凍結 allowlist として pin し、新 `pgextwin/catalog`（repo ID `1512723737`、`refs/heads/main`）の真正 Sigstore 署名 grant と完全一致した場合のみ legacy SLSA provenance を受容。
- **個別 attestation のない 46 枠（11 拡張）の `observed-production` 例外**: 凍結生産証跡 `production-evidence-46.json` の SHA-256 固定（`{{PRODUCTION_EVIDENCE_46_SHA256}}`）＋ `pgextwin/catalog` 署名 grant により install 可能化。
- **既存 296 枠の再ビルド・再 Release・feed 差し替えなし**: 既存の署名済み feed v1（SHA-256 `dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda`）はそのまま維持し、今後の更新ビルドのみ新 `pgextwin/build`（repo ID `1512723678`、`refs/tags/<releaseTag>`）来歴へ移行して例外から外れる。
- **CLI `1.0.0` / `cli-v1.0.0` 維持（`1.0.1`・`1.1` 分離不採用）**: 既存 `cli-v1.0.0` タグ／Release の `pgextwin.exe` 資産を差し替えて `1.0.0` のまま公開し、`SHA256SUMS`・文書・feed・WinGet/Scoop 入力の SHA-256 を差し替え後の値（`{{CLI_INSTALL_SHA256}}`）に揃える。

## 2. `#1715` 全 63 Hunks の照合結果サマリ

| 区分 | 件数 | 内容 |
|---|---|---|
| **訂正必要（EN/JA 対称）** | **38 hunks（19 ペア）** | ・来歴／250 枠 legacy pin／46 枠 `production-evidence-46.json` 例外／feed 差し替えなし反映: 10 ペア（20 hunks：`OWNER-01..04, 07..10, 13..14, 19..22, 29..32, 35..38` 相当）<br>・`cli-v1.0.0` / `1.0.0` 確定・再発行前提文言の是正: 9 ペア（18 hunks） |
| **訂正により不要化（削除対象）** | **1 hunk** | `UNIFIED-63`（`pgextwin/catalog:dotnet/src/PgExtWin.Cli/Program.cs`）: 現行 `Program.cs:47` が既に `"1.0.0"` を出力しており、`1.0.1` 変更が不採用となったためコード差し替え不要 |
| **矛盾なし（訂正不要確定）** | **24 hunks（12 ペア）** | `UNIFIED-05/06, 09/10, 11/12, 13/14, 15/16, 17/18, 27/28, 41/42, 45/46, 47/48, 49/50, 59/60`（`1.0.1`・再ビルド・feed 差し替え・legacy pin 否定への言及 0 件） |

## 3. 未解決トークン更新一覧（10 件 → 8 件）

### オーナー決定により確定・解消されたトークン（3 件）

- `{{CLI_INSTALL_RELEASE_TAG}}` → **`cli-v1.0.0`**（確定）
- `{{CLI_INSTALL_VERSION}}` → **`1.0.0`**（確定）
- `{{SIGNED_FEED_SHA256}}` → **`dfafe08bd54ad2a9d782521d86d7ad0b3bbb094d83b6b2386874c40b05e89fda`**（feed 差し替えなしのため既存確定値を維持）

### 残存・更新された未解決トークン（8 件・捏造禁止）

| ゲート | トークン | 置換条件（オーナー決定準拠） | 対象 Hunk 数 |
|---|---|---|---|
| `G1_CLI_V1_0_0_ASSET_REPLACE` | `{{CLI_INSTALL_SHA256}}` | `cli-v1.0.0` 資産差し替え後の install 有効化 `pgextwin.exe`（`1.0.0`）の小文字 64 桁 SHA-256（`SHA256SUMS`・文書・feed・WinGet/Scoop 入力と一致させる） | 10 |
| `G2_LEGACY_PIN_AND_46_EXCEPTION` | `{{PRODUCTION_EVIDENCE_46_SHA256}}` | 46 枠（11 拡張）`observed-production` 例外用に固定する `production-evidence-46.json` の小文字 64 桁 SHA-256 | 6 |
| `G2_INDEPENDENT_POLICY` | `{{INSTALL_APPROVAL_WORKFLOW}}` | `pgextwin/catalog`（repo ID `1512723737`、`refs/heads/main`）向けに `AssemblyMetadata` 固定する `InstallApprovalWorkflow` ファイル名 | 6 |
| `G2_INDEPENDENT_POLICY` | `{{INSTALL_BUILD_WORKFLOW}}` | 今後の更新ビルド（`pgextwin/build` repo ID `1512723678`、`refs/tags/<releaseTag>`）向けに `AssemblyMetadata` 固定する `InstallBuildWorkflow` ファイル名（旧 `1405931353` の凍結 `central-extension-attested.yml` と区別） | 6 |
| `G2_INDEPENDENT_POLICY` | `{{INSTALL_SEQUENCE_FLOOR}}` | `AssemblyMetadata` 固定する正整数 `InstallSequenceFloor`（`>= 1`） | 6 |
| `G3_CATALOG_SIGNED_GRANT` | `{{CATALOG_GRANT_HEAD}}` | 既存署名済み feed v1 を差し替えずに真正 Sigstore 署名 install grant を公開した `pgextwin/catalog@main`（repo ID `1512723737`）の 40 桁 commit SHA | 4 |
| `G4_REAL_WINDOWS_PG18_E2E` | `{{HYPOPG_PG18_VERSION}}` | 再ビルド・再 Release なしの既存凍結中央ビルド `hypopg` PG18 パッケージの実 Windows E2E PASS 済みバージョン | 6 |
| `G4_REAL_WINDOWS_PG18_E2E` | `{{HYPOPG_PG18_REVISION}}` | 同上 `hypopg` PG18 パッケージの正整数 `packagingRevision`（`int.TryParse > 0`） | 6 |

## 4. 検証テストの実行方法

```bash
python3 -m unittest discover -s docs/cli-install-owner-decision-correction-v1 -p 'test_*.py' -v
```
