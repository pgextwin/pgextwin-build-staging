# CLI Install 統合直接適用入力パック（`v1` — `#1703` / `#1705` / `#1707` / `#1708` / `#1710` / `#1711` / `#1712` / `#1713` 統合・重複除去済み）

本パックは、これまでに作成した install 直接適用入力群 8 件（`#1703` / `#1705` / `#1707` / `#1708` / `#1710` / `#1711` / `#1712` / `#1713`）を、公開中の `pgextwin/catalog@main` および `pgextwin/build@main` へ **1 対 1 で直接適用できる単一パック（重複除去済み 63 hunks / 45 ファイル）** に統合したものです。

> **重要（未完了状態の維持）**:
> 本パックは **統合直接適用入力のみ** であり、`CLI 本番 install` の完了を意味しません。
> 現時点の実態は **CLI 本番動作 5/6 件・CLI 本番 install 0/1 件（未完了）** のまま維持されます。真正 grant/provenance 発行＋独立 policy 承認＋install 有効化 EXE 再発行＋実 Windows PG18 `hypopg` E2E の成立後、下記 10 件の未解決トークンを確定値へ置換してから適用してください。

## 1. 重複除去・畳み込みサマリ（91 raw hunks → 63 unified hunks）

| 区分 | 件数 | 内容 |
|---|---|---|
| 統合元 8 PR の総 hunk 数 | 91 | `#1703`(18) + `#1705`(16) + `#1707`(18) + `#1708`(18) + `#1710`(5) + `#1711`(4) + `#1712`(6) + `#1713`(6) |
| 重複・下流上書きの畳み込み除去 | −28 | `#1705`(16) を `#1707` `CORR-01..16` と統合（−16）、`#1707` `CORR-17/18` + `#1710` `CLI-MSG-02..05` を `#1703` へ統合（−6）、`#1713` `FACT-01..06` を `#1712`/`#1711`/`#1708` へ統合（−6） |
| **統合後 hunk 数** | **63** | **EN/JA 対称文書 31 ペア（62 hunks / 44 ファイル）** ＋ **CLI コード 1 hunk（`Program.cs`）** ＝ **45 ファイル**（同一ファイル内スパン重複 0 件） |

## 2. 未解決トークン一覧と置換条件・置換対象 Hunk マップ（10 件・捏造禁止）

### Gate 1: install 有効化 CLI 再ビルド・正式 Release 公開（`G1_CLI_RELEASE`）

| トークン | 置換条件・形式 | 対象 Hunk 数 | 対象 Hunk ID |
|---|---|---|---|
| `{{CLI_INSTALL_RELEASE_TAG}}` | `PGEXTWIN_INSTALL_PLAN` 有効化 CLI を再ビルドし `pgextwin/catalog` で正式公開したオーナー確定 Release タグ（`cli-v1.0.1` と決め打ちしない） | 14 | `UNIFIED-01, 02, 19, 20, 23, 24, 37, 38, 51, 52, 55, 56, 57, 58, 61, 62` のうち 14 件（詳細は JSON `unresolved_tokens` 参照） |
| `{{CLI_INSTALL_VERSION}}` | 実 Windows PG18 `hypopg` E2E PASS 済みの install 有効化 `pgextwin.exe` で `pgextwin --version` が出力する実測文字列 | 27 | EN/JA 文書 26 hunks + `UNIFIED-63`（`dotnet/src/PgExtWin.Cli/Program.cs`） |
| `{{CLI_INSTALL_SHA256}}` | 正式公開された install 有効化 `pgextwin.exe` の小文字 64 桁 SHA-256 | 10 | `UNIFIED-01, 02, 23, 24, 51, 52, 57, 58, 61, 62` |

### Gate 2: 独立 policy 承認・AssemblyMetadata 固定値（`G2_INDEPENDENT_POLICY`）

| トークン | 置換条件・形式 | 対象 Hunk 数 | 対象 Hunk ID |
|---|---|---|---|
| `{{INSTALL_APPROVAL_WORKFLOW}}` | 独立 policy 承認後に再ビルド CLI の `AssemblyMetadata` へ固定する `InstallApprovalWorkflow` ファイル名（`*.yml` / `*.yaml`） | 6 | `UNIFIED-03, 04, 07, 08, 43, 44` |
| `{{INSTALL_BUILD_WORKFLOW}}` | 独立 policy 承認後に再ビルド CLI の `AssemblyMetadata` へ固定する `InstallBuildWorkflow` ファイル名（`*.yml` / `*.yaml`） | 6 | `UNIFIED-03, 04, 07, 08, 43, 44` |
| `{{INSTALL_SEQUENCE_FLOOR}}` | 独立 policy 承認後に再ビルド CLI の `AssemblyMetadata` へ固定する正整数 `InstallSequenceFloor`（`>= 1`） | 6 | `UNIFIED-03, 04, 07, 08, 43, 44` |

### Gate 3: 同一 `catalog@main` HEAD での署名済み feed + 真正 install grant 同時公開（`G3_GRANT_AND_FEED_SAME_HEAD`）

| トークン | 置換条件・形式 | 対象 Hunk 数 | 対象 Hunk ID |
|---|---|---|---|
| `{{CATALOG_GRANT_FEED_HEAD}}` | 署名済み feed と真正 install grant を同一コミットで同時公開した `pgextwin/catalog@main` の小文字 40 桁 commit SHA | 4 | `UNIFIED-35, 36, 61, 62` |
| `{{SIGNED_FEED_SHA256}}` | `{{CATALOG_GRANT_FEED_HEAD}}` で同時公開される署名済み `pgextwin.catalog.feed/v1` の小文字 64 桁 SHA-256 | 2 | `UNIFIED-61, 62` |

### Gate 4: 現 `pgextwin/build`（repo ID `1512723678`）真正 provenance + 実 Windows PG18 `hypopg` E2E PASS（`G4_REAL_WINDOWS_PG18_E2E`）

| トークン | 置換条件・形式 | 対象 Hunk 数 | 対象 Hunk ID |
|---|---|---|---|
| `{{HYPOPG_PG18_VERSION}}` | `pgextwin/build`（repo ID `1512723678`・`refs/tags/<releaseTag>`）で真正 provenance 発行済みかつ実 Windows PG18 E2E PASS 済みの `hypopg` バージョン | 6 | `UNIFIED-03, 04, 25, 26, 61, 62` |
| `{{HYPOPG_PG18_REVISION}}` | 同上 `hypopg` の正整数 `packagingRevision`（`InstallCandidate.Parse` の `int.TryParse > 0` を満たす整数、例: `1` または `2`。タグ文字列 `windows.2` ではない） | 6 | `UNIFIED-03, 04, 25, 26, 61, 62` |

> 各トークンの厳密な対象 Hunk ID および対象ファイル一覧は `cli-install-unified-direct-apply.json` の `unresolved_tokens[]` 内に機械検証済み配列として格納しています。

## 3. 確定値取得後の適用手順（概要）

1. Gate 1〜4 の全 10 トークンの確定値が揃ったら、`cli-install-unified-direct-apply.json` の `hunks[].after_string` 内の全トークンを確定値へ一括置換し、未置換 `{{...}}` が 0 件であることを確認する。
2. `hunks[]` を `target_repo`（`pgextwin/catalog` / `pgextwin/build`）および `target_path` ごとに適用する（各 `before_string` は公開 `main` に対して 1 対 1 完全一致・非重複スパンであることを自動テストで検証済み）。

## 4. 検証テストの実行方法

```bash
python3 -m unittest discover -s docs/cli-install-unified-direct-apply-v1 -p 'test_*.py' -v
```
