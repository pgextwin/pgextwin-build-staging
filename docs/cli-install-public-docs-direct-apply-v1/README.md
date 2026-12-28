# CLI `install` 公開文面（EN/JA）最終直接適用入力パック (`cli-install-public-docs-direct-apply-v1`)

> **ステータス**: 公開前・直接適用入力（**CLI 本番 `install` は `0/1` のまま未完了**）。本パックは、`pgextwin` CLI `install` について **真正 grant/provenance + 独立 policy 承認 + 実 Windows NTFS E2E** がすべて成立した直後に、公開中の `pgextwin/catalog` および `pgextwin/build` 文書へそのまま 1 対 1 適用できる最終 EN/JA 文面差分をまとめたものです。

## 1. 対象文書と修正規模

- **対象リポジトリ**: `pgextwin/catalog`（8 ファイル）、`pgextwin/build`（2 ファイル）
- **対象ファイル数**: 10 ファイル（EN/JA 5 ペア）
- **直接適用 hunk 数**: 18 件（EN 9 件 + JA 9 件、全ペア 1 対 1 対称）

| Pair | 対象リポジトリ | ファイル (EN / JA) | Hunk ID | 主な修正内容 |
| :--- | :--- | :--- | :--- | :--- |
| `PAIR-01` | `pgextwin/catalog` | `site/{en,ja}/docs/install.md` (L9) | `INST-DOC-01` / `INST-DOC-02` | `install` 対応版リリース確定値用の明示プレースホルダ化・`pgextwin install --help` 確認追記 |
| `PAIR-02` | `pgextwin/catalog` | `site/{en,ja}/docs/install.md` (L35-57) | `INST-DOC-03` / `INST-DOC-04` | 実 `pgextwin install` 契約（既定ドライラン、`--apply`/`--replace`、`--offline`、`--proof-dir` 3 ファイル、エラーコード、NTFS ジャーナルロールバック／復旧）追記 + セクション 6 未リンクパス修正 |
| `PAIR-03` | `pgextwin/catalog` | `site/{en,ja}/docs/cli-reference.md` (L8) | `INST-DOC-05` / `INST-DOC-06` | 非侵襲保証ボックスを「読み取り系＋既定ドライラン」と「明示指定 `--apply`」の安全境界へ更新 |
| `PAIR-04` | `pgextwin/catalog` | `site/{en,ja}/docs/cli-reference.md` (L49-60) | `INST-DOC-07` / `INST-DOC-08` | セクション 5 `pgextwin install` 完全仕様（オンライン／オフライン構文・エラーコード・ロールバック）追加 + 関連文書リンク追加 |
| `PAIR-05` | `pgextwin/catalog` | `site/{en,ja}/docs/download.md` (L6) | `INST-DOC-09` / `INST-DOC-10` | 非侵襲保証ボックスの主語を `pgextwin download` に明確化し、保護付き `install --apply` ガイドへ誘導 |
| `PAIR-06` | `pgextwin/catalog` | `site/{en,ja}/docs/download.md` (L38-43) | `INST-DOC-11` / `INST-DOC-12` | `[--output DIR \| --cache DIR]` 構文と `--offline --cache DIR` 用途を追記 |
| `PAIR-07` | `pgextwin/catalog` | `site/{en,ja}/docs/getting-started.md` (L8) | `INST-DOC-13` / `INST-DOC-14` | 動作範囲と安全境界ボックスを `install` 契約に合わせて更新 |
| `PAIR-08` | `pgextwin/catalog` | `site/{en,ja}/docs/getting-started.md` (L30) | `INST-DOC-15` / `INST-DOC-16` | 手順 4 を `pgextwin install`（中央ビルド ZIP）と手動配置の両対応へ更新 |
| `PAIR-09` | `pgextwin/build` | `README.md` / `README_ja.md` (L11) | `INST-DOC-17` / `INST-DOC-18` | クイック CLI 案内の非侵襲説明を `install` 契約と整合 |

## 2. 既存 PR との重複 0 の根拠

- **#1686** (`site/README` 欠陥直接適用パック): `pgextwin/catalog` の `README.md` / `README_ja.md`、および `pgextwin/build` の `README.md` / `README_ja.md` の **L3・L20・L30-33** のみを対象。本パックの `build/README*` 変更は **L11** のみであり重複 0。
- **#1688 / #1690**: 非収録 29 件・収録 63 拡張の公開サイト監査であり、CLI `install` 公開文書とは対象非重複。
- **#1689**: `install` producer / policy 供給候補パッチ（ワークフロー・補助スクリプト）であり、公開文書ファイルへの変更なし。
- **#1691**: `cli_download_origin_mismatch_fix_pack`（4 hunk）は `catalog/site/{en,ja}/docs/index.md:17` と `build/README{,_ja}.md:16` のみ。本パックとの重複 0。

## 3. 実 CLI 契約との照合結果（ソースコード一次根拠）

`pgextwin/catalog` `main` の実ソースコード（`Program.cs`、`InstallCommand.cs`、`InstallTrust.cs`、`InstallCandidate.cs`、`WindowsProtectedApplyCandidate.cs`）から以下を確定しています。

- **コマンド構文**:
  - オンライン: `pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --proof-dir DIR [--apply [--replace]] [--json]`
  - オフライン: `pgextwin install NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH --offline (--cache DIR | --bundle DIR) --proof-dir DIR [--apply [--replace]] [--json]`
  - `download` キャッシュ: `pgextwin download NAME ... [--output DIR | --cache DIR] [--json]`（排他、`--cache` は完全修飾パス必須）
- **対象条件**: `origin == "central"`, `repository == "pgextwin/build"`, `assetKind == "zip"`, `pgMajor != null`, サイズ `<= 128 MiB`（超過時は `install_asset_too_large` / exit `5`）。
- **信頼・ポリシー契約**:
  - `--proof-dir DIR`（ローカル絶対パス）必須。未指定は `install_proofs_required`（exit `5`）。
  - 必須 3 ファイル: `INSTALL-AUTHORIZATION.json`（`pgextwin.install-authorization/v1`、有効期限 `<= 30 日`）、`INSTALL-AUTHORIZATION.sigstore.json`（`pgextwin/catalog` `refs/heads/main` + `InstallApprovalWorkflow`）、`ARTIFACT-PROVENANCE.sigstore.json`（`pgextwin/build` `refs/tags/<releaseTag>` + `InstallBuildWorkflow`）。
  - バイナリ内独立ポリシー未登録時は `install_trust_not_configured`（exit `5`）。
  - 非 Windows での `--apply` は `unsupported_install_target`（exit `6`）。
- **所有権保護・ロールバック**:
  - `postgres` 稼働中は `PostgreSQL must be stopped by the operator.` で停止。
  - 未管理／外部改変ファイルは `Unowned or modified destination.` で拒否。既存 CLI 管理ファイル更新には `--replace` 必須（`Changing owned bytes requires --replace.`）。過去シーケンス再送は `Previous authorization watermark cannot be replayed.` で拒否。
  - `<PGROOT>\.pgextwin-install\JOURNAL.json` に記録しハンドル束縛 NTFS リネーム後 `OWNERS.json` を最後にコミット。失敗時は自動ロールバックし、異常中断で `JOURNAL.json` / `pending` が残存すると `Interrupted transaction requires reviewed recovery.` で停止。

## 4. 未確定値と差し替え条件（捏造ゼロ）

以下の 7 トークンは、真正 grant/provenance + 独立 policy 承認 + 実 Windows NTFS E2E 成立および署名済み CLI リリース公開後にのみ実値へ置換してください。

| トークン | 内容 | 差し替え条件 |
| :--- | :--- | :--- |
| `{{CLI_INSTALL_RELEASE_TAG}}` | `PGEXTWIN_INSTALL_PLAN` 有効・独立ポリシー組込済み公開リリースタグ | E2E 合格・署名済み CLI リリース公開後に実タグへ置換 |
| `{{CLI_INSTALL_SHA256}}` | 上記 `pgextwin.exe` の 64 桁 SHA-256 | 公開アセット実測値およびチェックサムマニフェストと照合して置換 |
| `{{INSTALL_APPROVAL_WORKFLOW}}` | `InstallApprovalWorkflow` 登録ワークフローパス | 独立ポリシー承認コミットからそのまま転記 |
| `{{INSTALL_BUILD_WORKFLOW}}` | `InstallBuildWorkflow` 登録ワークフローパス | 独立ポリシー承認コミットおよび来歴証跡からそのまま転記 |
| `{{INSTALL_SEQUENCE_FLOOR}}` | `InstallSequenceFloor` 登録整数下限 (`>= 1`) | 独立ポリシー承認コミットからそのまま転記 |
| `{{EXAMPLE_VECTOR_VERSION}}` | 例示用中央ビルド `vector` バージョン文字列 | 署名済みフィードおよび Windows E2E 検証済みリリースから転記 |
| `{{EXAMPLE_VECTOR_REVISION}}` | 例示用中央ビルド `vector` 整数リビジョン | 署名済みフィードおよび Windows E2E 検証済みリリースから転記 |

## 5. 検証方法

```bash
python3 -m unittest discover -s docs/cli-install-public-docs-direct-apply-v1 -p 'test_*.py' -v
```
