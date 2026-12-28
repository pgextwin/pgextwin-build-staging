# CLI `install` ユーザー向け文言（`--help`・エラー・成功／切り戻し）EN/JA 整合 直接適用入力パック (`cli-install-user-messages-direct-apply-v1`)

> **ステータス**: 公開前・直接適用入力（**CLI 本番 `install` は `0/1` のまま未完了**）。現行 clean 候補（`pgextwin/catalog@main` の `Program.cs` / `InstallCommand.cs` / `InstallTrust.cs` / `InstallCandidate.cs` / `WindowsProtectedApplyCandidate.cs` および `#1706`）のユーザー向け出力文言を実地確認し、`#1703`/`#1705`/`#1707`/`#1708` の文書側記述との矛盾箇所・未確定値断定箇所を特定した 1 対 1 直接適用入力（5 hunks）です。

## 1. 実地確認で「矛盾 0 件」と確認できた CLI 実装文言

- **`--help` 出力（`Program.cs:623-625`）**: オンライン／オフライン構文および `Default is dry-run plan only. --apply writes verified files via protected NTFS journal when PostgreSQL is stopped.` — **矛盾 0 件**（`#1703`/`#1707`/`#1708` と完全一致）。
- **成功時標準出力テンプレート（`InstallCommand.cs:56, 63`）**:
  - ドライラン: `Verified plan only: {Name} {Version} (revision {Revision}), PG{Major}/{Arch}, {Total} file(s). No PostgreSQL file changed.` — **矛盾 0 件**。
  - `--apply`: `Applied: {Name} {Version} (revision {Revision}), PG{Major}/{Arch}, {Applied} file(s) updated ({Total} total).` — **矛盾 0 件**。
- **`V1Error` そのまま出力（`Program.cs:87-90`, `InstallTrust.cs:35-36`, `InstallCommand.cs:13-14, 42, 50`, `InstallCandidate.cs:78, 169-174`）**:
  `install_trust_not_configured` (exit `5`) / `install_proofs_required` (exit `5`) / `install_route_not_approved` (exit `5`) / `install_asset_too_large` (exit `5`) / `unsupported_install_target` (exit `6`) / `no_match` (exit `3`) / `ambiguous_target` (exit `2`) / `invalid_argument` (exit `2`) — **実装側の矛盾 0 件**。

## 2. 特定した矛盾・未確定値断定と訂正 hunk 一覧（計 5 hunks）

| Hunk ID | 対象ファイル | 特定した矛盾・未確定値断定 | 訂正内容 |
| :--- | :--- | :--- | :--- |
| `CLI-MSG-01` | `pgextwin/catalog`: `dotnet/src/PgExtWin.Cli/Program.cs` (L45-49) | `pgextwin --version` が `"1.0.0"` をハードコード（`cli-v1.0.0` 再カットか `cli-v1.0.1` か未確定） | `"{{CLI_INSTALL_VERSION}}"` へトークン化 |
| `CLI-MSG-02` / `03` | `pgextwin/catalog`: `site/{en,ja}/docs/install.md` (`#1703` `INST-DOC-03/04` 後段) | `Program.cs:99-103` は全 `InvalidDataException` を exit `5` / `verification_failed`（`The Catalog, receipt or asset failed verification.`）へ集約して出力するが、`#1703` は内部例外文字列がそのまま表示されるかのように記載。また `install_route_not_approved` (exit `5`) および成功時標準出力文言が未記載 | 実 CLI の `Fail()` マッピング（`V1Error` 直接出力 vs `InvalidDataException` → `verification_failed` / `local_io_error`）、`install_route_not_approved`、ドライラン／適用成功文言、ロールバック後挙動を EN/JA 対称に整合 |
| `CLI-MSG-04` / `05` | `pgextwin/catalog`: `site/{en,ja}/docs/cli-reference.md` (`#1703` `INST-DOC-07/08` 後段) | `install_route_not_approved` (exit `5`)、`verification_failed` (exit `5`)、成功時標準出力文言が未記載 | EN/JA 対称に追記 |

## 3. 未確定トークンと置換条件（捏造ゼロ）

| トークン | 内容 | 置換条件 |
| :--- | :--- | :--- |
| `{{CLI_INSTALL_VERSION}}` | 再ビルド・再公開版 `pgextwin --version` 出力文字列（`1.0.0` 再カットか `1.0.1` か未確定） | 版数決定および `install` 有効化済み `pgextwin.exe` の実 Windows PG18 `hypopg` E2E 合格後に確定値へ置換 |

## 4. 重複 0 の根拠・検証方法

- 本パックは新規ディレクトリ `docs/cli-install-user-messages-direct-apply-v1/` の新規 3 ファイルのみで構成し、`#1686`・`#1691`・`#1703`・`#1705`・`#1706`・`#1707`・`#1708` の既存ファイルおよび既存 `before_string` と重複 `0` です（`CLI-MSG-02..05` は `#1703` 適用後の段落に対する下流整合であり、`#1707` `CORR-17/18` の対象行とも重複しません）。

```bash
python3 -m unittest discover -s docs/cli-install-user-messages-direct-apply-v1 -p 'test_*.py' -v
```
