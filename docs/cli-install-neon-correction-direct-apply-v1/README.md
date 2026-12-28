# CLI `install` 公開・導線文書 Neon 最新判定 訂正直接適用入力パック (`cli-install-neon-correction-direct-apply-v1`)

> **ステータス**: 公開前・訂正直接適用入力（**CLI 本番 `install` は `0/1` のまま未完了**）。agy Neon 最新判定により旧案 C 前提（legacy pin 受容・再ビルド不要・CLI `1.0.1` 断定・proof 自動取得断定）が置き換わったため、既存 `#1703`（18 hunks）および `#1705`（16 hunks）の全 34 hunk を照合し、矛盾・旧前提箇所のみを直す 1 対 1 訂正 hunk（18 件）を新規パックとして作成しました（既存 PR は変更していません）。

## 1. agy Neon 最新確定前提

1. **Legacy pin 不要**: 旧 build repo ID `1405931353` の既存 attestation は使用せず、現 build repo ID **`1512723678`**・`refs/tags/<releaseTag>` の真正 provenance を新規タグ（例: `hypopg/v1.4.6-windows.2`）で発行する。したがって legacy pin に関する未確定オーナー判断は不要となり、文書から除去する。
2. **CLI 再ビルド・再公開必須（版は未確定トークン化）**: 現行公開 `cli-v1.0.0` の `pgextwin.exe` は `install` 未コンパイルのため、`install` 有効化済みバイナリの再ビルド・再公開が必須。公開タグが `cli-v1.0.0` 再カットか `cli-v1.0.1` かは未確定のため断定せずトークン化する。また proof 自動取得も断定せず `--proof-dir DIR` 必須契約を維持する。
3. **`catalog@main` 同一 HEAD 署名**: 承認ワークフロー追加後の `catalog@main` HEAD で、feed 再署名と `INSTALL-AUTHORIZATION` grant 署名を同一 HEAD で行う。
4. **`install 1/1` 確定条件**: 公開済み `pgextwin.exe` 本体 + 真正 proof + 実 Windows PG18 で `hypopg` の `download` → `verify` → `install` → `install --apply` → `CREATE EXTENSION` → `OWNERS.json` 台帳確認まで完走すること（合成 fixture は本番成立に含めない）。
5. **Policy pins 3 値**: `InstallApprovalWorkflow` / `InstallBuildWorkflow` / `InstallSequenceFloor` (`>= 1`) は固定名のみ確定。最終値は dot 実装候補の確定待ちのため文書では断定せずトークン化する。

## 2. `#1703`・`#1705` 全 34 hunk 照合と矛盾・旧前提の全件列挙

- **`#1705`（全 16 hunks + メタ前提 3 件 → 全 16 hunks 要訂正）**:
  - `FLOW-DOC-01` / `02` (`index.md:4`): `cli-v1.0.1` 断定 → `CORR-01` / `02`
  - `FLOW-DOC-03` / `04` (`index.md:8`): `1.0.1` 断定・オンライン proof 自動取得断定・`--proof-dir` オフライン限定・旧案 C 296 枠記述 → `CORR-03` / `04`
  - `FLOW-DOC-05` / `06` (`quickstart.md:8-12`): `1.0.1`・`cli-v1.0.1` URL・`{{CLI_101_SHA256}}` 断定 → `CORR-05` / `06`
  - `FLOW-DOC-07` / `08` (`quickstart.md:48-50`): `CLI 1.0.1`・オンライン proof 自動取得断定・`--proof-dir` 省略コマンド → `CORR-07` / `08`
  - `FLOW-DOC-09` / `10` (`cli-quick-reference.md:10-17`): オンライン `[--proof-dir DIR]` 任意表記 → `CORR-09` / `10`
  - `FLOW-DOC-11` / `12` (`cli-quick-reference.md:27-36`): `1.0.1`・自動取得断定・296 枠記述 → `CORR-11` / `12`
  - `FLOW-DOC-13` / `14` (`upgrade-uninstall.md:6`): `CLI 1.0.1`・自動取得断定・296 枠記述 → `CORR-13` / `14`
  - `FLOW-DOC-15` / `16` (`faq.md:7-15`): `1.0.1`・自動取得断定・296 枠／`installAuthorized=false` 固定記述 → `CORR-15` / `16`
  - `#1705` メタ／README の旧前提 3 件: (1) `OWNER-DECISION-LEGACY-PIN-01`（`1405931353` legacy pin）、(2) `rebuild_or_rerelease_required: false`（再ビルド不要）、(3) `cli_target_version: 1.0.1` & `online_proof_auto_fetch: true` → 本パックで全面撤回。
- **`#1703`（全 18 hunks → 16 hunks 整合済み・2 hunks 要訂正）**:
  - `INST-DOC-01`/`02`、`05`〜`18`（計 16 hunks）: Neon 最新判定と矛盾 0（そのまま維持）。
  - `INST-DOC-03` / `04` (`install.md:35-57`): PG17 `vector` 例示および repo ID `1512723678`・`catalog@main` 同一 HEAD 署名の未記載 → `CORR-17` / `18` で PG18 `hypopg` 実 E2E 基準（`CREATE EXTENSION hypopg;`・`OWNERS.json` 確認）＋現 build `1512723678` 新規タグ来歴＋`catalog@main` 同一 HEAD 署名へ訂正。
- **合計**: 矛盾・要訂正 **18 hunks**（`#1705` 16 件 + `#1703` 2 件）＋ `#1705` メタ前提 **3 件**（訂正 hunk 18 件 = EN 9 + JA 9、12 ファイル・6 EN/JA ペア）。

## 3. 未確定トークン一覧と置換条件（捏造ゼロ）

| トークン | 意味 | 置換条件 |
| :--- | :--- | :--- |
| `{{CLI_INSTALL_RELEASE_TAG}}` | 再ビルド・再公開版 CLI タグ（`cli-v1.0.0` 再カットか `cli-v1.0.1` か未確定） | `install` 有効化済み `pgextwin.exe` の再公開と実 Windows PG18 `hypopg` E2E 合格後に実タグへ置換 |
| `{{CLI_INSTALL_VERSION}}` | 再公開版 `pgextwin --version` 出力値 | 公開済み `pgextwin.exe` の実測 `--version` 出力から転記 |
| `{{CLI_INSTALL_SHA256}}` | 再公開版 `pgextwin.exe` の 64 桁 SHA-256 | 公開アセット実測値およびチェックサムマニフェストと照合して置換 |
| `{{INSTALL_APPROVAL_WORKFLOW}}` | `InstallApprovalWorkflow` 固定値 | dot のポリシー固定値実装確定・`catalog@main` 承認ワークフロー追加後に転記 |
| `{{INSTALL_BUILD_WORKFLOW}}` | `InstallBuildWorkflow` 固定値 | dot の実装確定および現 build `1512723678` 新規タグ来歴発行後に転記 |
| `{{INSTALL_SEQUENCE_FLOOR}}` | `InstallSequenceFloor` 整数下限 (`>= 1`) | dot の実装確定および `catalog@main` 同一 HEAD grant 署名後に転記 |
| `{{HYPOPG_PG18_VERSION}}` | PG18 `hypopg` バージョン文字列 | 同一 HEAD 再署名済み feed および実 Windows PG18 E2E ログから転記 |
| `{{HYPOPG_PG18_REVISION}}` | PG18 `hypopg` 整数リビジョン | 同一 HEAD 再署名済み feed および実 Windows PG18 E2E ログから転記 |

## 4. 重複 0 の根拠・検証方法

- 本パックは新規ディレクトリ `docs/cli-install-neon-correction-direct-apply-v1/` の新規 3 ファイルのみで構成し、`#1686`・`#1691`・`#1703`・`#1704`・`#1705` の既存ファイルおよび既存 `before_string` と重複 `0` です。
- 各訂正 hunk の `before_string` は `#1703` / `#1705` 適用後の対象文書に対して厳密に 1 対 1 一致することを自動テストで検証しています。

```bash
python3 -m unittest discover -s docs/cli-install-neon-correction-direct-apply-v1 -p 'test_*.py' -v
```
