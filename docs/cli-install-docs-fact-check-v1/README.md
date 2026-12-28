# CLI Install 直接適用入力群（`#1703` / `#1705` / `#1707` / `#1708` / `#1710` / `#1711` / `#1712`）実実装事実照合パック（`v1`）

本パックは、これまで作成した install 直接適用入力群 7 件（`#1703` / `#1705` / `#1707` / `#1708` / `#1710` / `#1711` / `#1712`）の文面を、`pgextwin/catalog@main` の **実際の CLI 実装 6 ファイル**（`Program.cs` / `InstallCommand.cs` / `InstallCandidate.cs` / `InstallPlanResult.cs` / `InstallTrust.cs` / `WindowsProtectedApplyCandidate.cs`）と 1 行ずつ事実照合し、**食い違いが実在した 3 系統（EN/JA 計 6 hunks）のみ** を下流直接適用修正入力として切り出したものです。

> **重要（未完了状態の維持）**:
> 本パックは **文面事実照合に基づく直接適用修正入力のみ** であり、`CLI 本番 install` の完了を意味しません。
> 現時点の実態は **CLI 本番動作 5/6 件・CLI 本番 install 0/1 件（未完了）** のまま維持されます（真正 grant/provenance＋独立 policy 承認＋install 有効 EXE＋実 Windows PG18 `hypopg` E2E が揃うまで完了計上しません）。

## 1. 照合対象とした実実装ファイル（`pgextwin/catalog@main`）

- `dotnet/src/PgExtWin.Cli/Program.cs`（L29–116, L567–585, L604–630）: 終了コード（`0/1/2/3/4/5/6/130`）、stderr JSON エラー出力、`--help` 構文
- `dotnet/src/PgExtWin.Cli/InstallCommand.cs`（L7–95）: ポリシー固定確認、必須 `--proof-dir`（`install_proofs_required` / exit `5`）、`128 MiB` 上限、Windows NTFS 判定（`unsupported_install_target` / exit `6`）、プレーン／JSON 成功出力
- `dotnet/src/PgExtWin.Cli/InstallCandidate.cs`（L12–229）: `Parse` 許容フラグ・正整数 `--revision`・絶対パス `--pg-config`（`bin\pg_config.exe`）・`pg_config.exe` 未実行の PE/バージョンリソース判定
- `dotnet/src/PgExtWin.Cli/InstallPlanResult.cs`（L8–85）: `--json` 出力フィールド（ドライラン `phase: "plan"` / `dryRun: true` / `applied: false`、適用 `phase: "apply"` / `dryRun: false` / `applied: true` / `appliedFileCount`）
- `dotnet/src/PgExtWin.Cli/InstallTrust.cs`（L12–153）: `--proof-dir` 必須 3 ファイル（`INSTALL-AUTHORIZATION.json`・`INSTALL-AUTHORIZATION.sigstore.json`・`ARTIFACT-PROVENANCE.sigstore.json`）、有効期限 `<= 30 日`、同一 `catalogCommit` / `catalogDigest`、`refs/tags/<releaseTag>` 来歴検証
- `dotnet/src/PgExtWin.Cli/WindowsProtectedApplyCandidate.cs`（L16–457, L483–544, L707–740）: `RequirePostgresStopped`（`InvalidDataException` → exit `5` `verification_failed`）、`.pgextwin-install/{LOCK,OWNERS.json,JOURNAL.json}`、`Win32Exception`（`CreateFileW`/`LOCK`/`GetSecurityInfo` 失敗 → exit `1` `internal_error`）

## 2. 全 7 パックの照合結果サマリ

| PR | 照合結果 | 修正 Hunk |
|---|---|---|
| `#1703` | 食い違い **0 件**（`INST-DOC-03/04` は `#1707` / `#1710` で下流更新済み） | なし |
| `#1705` | 食い違い **0 件**（全 16 hunks が `#1707` で下流置換済み） | なし |
| `#1707` | 食い違い **0 件**（フラグ・証跡ファイル名・Neon 前提が実実装と一致） | なし |
| `#1708` | **食い違い 2 件**（`REMAIN-07/08` `recipes.md` のオフライン構文で必須引数 `NAME --version --revision --pg-config` が欠落） | `FACT-05` / `FACT-06` |
| `#1710` | 食い違い **0 件**（`Program.cs` / `InstallCommand.cs` の文言・終了コードと一致） | なし |
| `#1711` | **食い違い 2 件**（`RECOV-01/02` `troubleshooting.md` で `--json` 出力にプレーン文字列 `Verified plan only` を混同、および Win32 `LOCK`/ACL 失敗の終了コードを `local_io_error` exit `6` のみと記述） | `FACT-03` / `FACT-04` |
| `#1712` | **食い違い 2 件**（`ENTRY-05/06` `release-notes-{en,ja}.md` で実装上存在しない `--pg` / `--arch` / `--pg-home` を使用し、正整数 `--revision` 説明がタグ文字列 `windows.2` と混同） | `FACT-01` / `FACT-02` |

## 3. 修正 Hunks（6 hunks / 3 EN・JA 対称ペア）

- `FACT-01` / `FACT-02`（`#1712` `ENTRY-05/06` 下流修正、`pgextwin/build:docs/releases/release-notes-{en,ja}.md`）:
  - 誤った `--pg 18 --arch x64 ... --pg-home "C:\Program Files\PostgreSQL\18"` を、実装どおり `--version {{HYPOPG_PG18_VERSION}} --revision {{HYPOPG_PG18_REVISION}} --pg-config "C:\Program Files\PostgreSQL\18\bin\pg_config.exe"` へ修正（`--revision` は正整数 `packagingRevision` であることを明記）。
- `FACT-03` / `FACT-04`（`#1711` `RECOV-01/02` 下流修正、`pgextwin/catalog:site/{en,ja}/docs/troubleshooting.md`）:
  - `--json` ドライラン時の確認対象を `"status":"ok"`・`"phase":"plan"`・`"dryRun":true`（`--json` 省略時のみ `Verified plan only:`）へ修正。
  - 再実行禁止条件に `internal_error`（終了コード `1`、Win32 `LOCK`/ハンドル/ACL 読取失敗など）および未管理／改変衝突の `verification_failed`（終了コード `5`）を実装どおり追記。
- `FACT-05` / `FACT-06`（`#1708` `REMAIN-07/08` 下流修正、`pgextwin/catalog:site/{en,ja}/docs/recipes.md`）:
  - オフライン install 構文に必須の `NAME --version VERSION --revision NUMBER --pg-config ABSOLUTE_PATH` を補完。

## 4. 検証テストの実行方法

```bash
python3 -m unittest discover -s docs/cli-install-docs-fact-check-v1 -p 'test_*.py' -v
```
