# Upstream PR Direct-Input Pack: `EnterpriseDB/system_stats` (`CONTRIBUTION-10` / `system_stats`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／完成候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `EnterpriseDB/system_stats`（`CONTRIBUTION-10` / SQL拡張名 `system_stats`、公開対象 `ready` 24件のうち完了済みの `#1693` `powa`・`#1695` `pg_incremental`・`#1696` `pgq`・`#1698` `roaringbitmap` および dot 担当中の `CONTRIBUTION-14・12・22` `#1697` 以外の最優先未完備候補）
- **既存成果物（選定理由）**:
  - **`#1058`**（HEAD `d16b2792e425a31ec960cea4273268a413320c41`）: 公開一次資料ベースの上流連絡準備パック（`v4.1`・公式窓口確認・事前Issue文案）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-10` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **`#1694`**（HEAD `7405773c2dd12a3ff8035fd99a17068afca9967b`）: `ready` 24件の機械的 live routing・重複確認（`EnterpriseDB/system_stats` は `routeEnabled: true`、`archived: false`、`issueProject: 0`、`pullRequestProject: 0`、`issueAuthor: 0`、`pullRequestAuthor: 0` を実測確認済み）
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/system_stats/patches/fix-network-info-iprow-oob.patch` およびリリース `system_stats/v4.1-windows.2`（PG 15–19 Windows x64）
  - ※なお、`HexaCluster/credcheck`（`CONTRIBUTION-11`）・`alitrack/duckdb_fdw`（`CONTRIBUTION-02`）・`cybertec-postgresql/pg_squeeze`（`CONTRIBUTION-08`）は上流最新ブランチとのコンテキスト差分で既存パッチがそのまま適用不可と実測されたため、現行 `master` にオフセット0でクリーン適用できる `EnterpriseDB/system_stats` を選定した。
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#1058`・`#1666` は情報提供（informational notice）Issue 文案までで、**上流 `EnterpriseDB/system_stats` へ `windows/network_info.c` のヒープ範囲外アクセス（OOB）修正パッチを Pull Request としてそのまま提出するための直接入力一式**（①上流PR形式の英文タイトル、②PR本文英文［Purpose・Changes・Compatibility・How to Test・Test Results欄］、③現行 `master` 向け変更ファイル一覧と全6 hunk 置換前後＋検証済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPR（`#1693`・`#1694`・`#1695`・`#1696`・`#1697`・`#1698` 含む）に `EnterpriseDB/system_stats` 向けの上流PR直接提出入力パックは存在しない（重複 `0` 件）。
  - dot 担当中の `CONTRIBUTION-14・12・22`（`#1697`）および `private-prep`／`hold` 48件・`watch` 6件・`defer` 1件とは完全に分離・非混入。
  - 上流 `EnterpriseDB/system_stats` のオープンPRは `#73`・`#71`・`#70`・`#51` の4件のみで、`windows/network_info.c` OOB 修正PRとの重複は `0` 件。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/EnterpriseDB/system_stats` (`base: master`, verified HEAD `b3ad5891112e9d91aebf6cab23b7a6cd22b800f2`)

```text
windows: fix IPROW pointer-arithmetic OOB access and leaks in network_info.c
```

---

## 3. 上流提出用 PR 本文（英文）

```markdown
## Purpose
Fix a heap out-of-bounds read/write bug and related memory/buffer handling defects in `windows/network_info.c` (`ReadNetworkInformations`):

1. **Out-of-bounds `IPROW` pointer arithmetic**: `ip_rows` has type `IPROW *`, so expressions like `ip_rows + sizeof(IPROW) * iter` scale the offset by `sizeof(IPROW)` a second time, writing and reading far past the allocated buffer and potentially crashing `pg_sys_network_info()` on Windows. Replacing manual byte-offset pointer arithmetic with direct struct array indexing (`ip_rows[row_idx].indx`, `ip_rows[row_idx].addr`, `ip_rows[o_index].indx`, `ip_rows[o_index].addr`) and bounding `row_idx < allocate_buffer_cnt` eliminates the OOB access.
2. **Safe string copy for IPv4 address**: Replace `memcpy(..., ip_val, IP_ADDR_SIZE)` (which over-reads short `inet_ntoa()` strings) with null-checked `snprintf(ip_rows[row_idx].addr, IP_ADDR_SIZE, "%s", ip_val)`.
3. **Reset `bufsize` before `GetIfTable`**: Initialize `bufsize = sizeof(MIB_IFTABLE)` before calling `GetIfTable()` instead of reusing the stale `bufsize` left over from `GetIpAddrTable()`.
4. **Prevent memory leaks and stale NULL flag**: Free `ip_addr_table` on early error returns and explicitly clear `nulls[Anum_net_interface_name] = false` when an interface name is present.

## Changes
- `windows/network_info.c` (`master` `b3ad5891112e9d91aebf6cab23b7a6cd22b800f2`, 6 hunks):
  - Free `ip_addr_table` on early return paths (lines 80 and 89).
  - Replace byte-offset pointer arithmetic on `IPROW *ip_rows` with bounded struct indexing `ip_rows[row_idx]` / `ip_rows[o_index]` and `snprintf`.
  - Initialize `bufsize = sizeof(MIB_IFTABLE)` before `GetIfTable`.
  - Explicitly set `nulls[Anum_net_interface_name] = false` on the non-empty interface name branch.

## Compatibility
- **Non-Windows (Linux / macOS)**: `windows/network_info.c` is compiled only on Windows; zero impact on non-Windows builds.
- **PostgreSQL versions**: Compatible with PostgreSQL 15 through 19 on Windows x64.
- **SQL / extension schema**: No SQL, control file, or output column schema changes.

## How to Test
1. Apply the patch on top of `EnterpriseDB/system_stats` `master` (`b3ad5891112e9d91aebf6cab23b7a6cd22b800f2`):
   ```bash
   git apply system-stats-master-fix-network-info-iprow-oob.patch
   ```
2. On Windows x64 (MSVC, PostgreSQL 15–19): build `system_stats.dll`, install the extension, and run `SELECT * FROM pg_sys_network_info();` on a host with multiple network interfaces.
3. Verify no crash / heap corruption occurs and that interface names and IPv4 addresses are populated accurately.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `master` (`b3ad5891112e9d91aebf6cab23b7a6cd22b800f2`) `windows/network_info.c` (`blob 1a6ad03`).
- [x] Same patch is used in the unofficial Windows x64 build (`pgextwin/build` `system_stats/v4.1-windows.2`): https://github.com/pgextwin/build/blob/main/extensions/system_stats/patches/fix-network-info-iprow-oob.patch
- [ ] Local Windows x64 MSVC build & `SELECT * FROM pg_sys_network_info();` re-confirmed on current `master`: _[pending — record PG version & MSVC toolset after local check]_
- [ ] Upstream regression / review checks passed after PR creation: _[pending — record review/CI status after opening PR]_

## References
- Upstream file: https://github.com/EnterpriseDB/system_stats/blob/b3ad5891112e9d91aebf6cab23b7a6cd22b800f2/windows/network_info.c
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/system_stats/patches/fix-network-info-iprow-oob.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/system_stats%2Fv4.1-windows.2
- Project catalog: https://pgextwin.github.io/catalog/
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `EnterpriseDB/system_stats`（`master` HEAD `b3ad5891112e9d91aebf6cab23b7a6cd22b800f2`）
- **変更ファイル数**: `1` ファイル（`windows/network_info.c`）、`6` hunks（`+13 / -12` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-system-stats-v1/system-stats-master-fix-network-info-iprow-oob.patch`

| Hunk | 行範囲（`master`） | Before（置換前） | After（置換後） |
|---|---|---|---|
| 1 | L77–82 | `ip_rows == NULL` 早期リターン時に `free(ip_addr_table)` なし | `free(ip_addr_table);` を追加 |
| 2 | L85–107 | `ip_rows + sizeof(IPROW) * iter` ポインタ演算＋`memcpy(..., IP_ADDR_SIZE)`、早期リターン時リーク | 早期リターン時 `free(ip_addr_table);`、`row_idx < allocate_buffer_cnt` 境界付き `ip_rows[row_idx].indx` / `snprintf(ip_rows[row_idx].addr, ...)` |
| 3 | L117–122 | `GetIfTable` 呼び出し前に `bufsize` 未再初期化 | `bufsize = sizeof(MIB_IFTABLE);` を追加 |
| 4 | L143–152 | `int val = *(int*)(ip_rows + index);` | `int val = ip_rows[o_index].indx;` |
| 5 | L174–180 | 非空インターフェース名分岐で `nulls[Anum_net_interface_name]` 未クリア | `nulls[Anum_net_interface_name] = false;` を追加 |
| 6 | L181–186 | `CStringGetTextDatum((char *)(ip_rows + ip_index))` | `CStringGetTextDatum(ip_rows[o_index].addr)` |

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/EnterpriseDB/system_stats/pulls` および `https://github.com/EnterpriseDB/system_stats/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `EnterpriseDB/system_stats` を fork し、`master` 最新 HEAD から作業ブランチ（例：`fix/windows-network-info-iprow-oob`）を切る。
- [ ] `git apply --check system-stats-master-fix-network-info-iprow-oob.patch` → `git apply system-stats-master-fix-network-info-iprow-oob.patch` を実行し、`git diff` が全6 hunk と完全一致することを確認する。
- [ ] Windows 実機でビルド・`SELECT * FROM pg_sys_network_info();` を再確認し、PR 本文の `Test Results` 未実測チェックボックス欄を更新する。
- [ ] fork へ push し、`EnterpriseDB/system_stats` `master` 宛に本パックの英文タイトル・英文本文で PR を作成する。
- [ ] PR 作成後、上流メンテナのレビュー・返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・帰属確認**: 本パッチは `windows/network_info.c` 内のバグ修正のみで外部コードの混入はありません。
2. **informational notice（`#1666` `CONTRIBUTION-10`）との役割分担**: `#1666` は非公式 Windows ビルド公開の情報提供 Issue 文面、本パックは Windows OOB バグ修正を直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Local Windows x64 MSVC build & `SELECT * FROM pg_sys_network_info();`」「Upstream regression / review checks」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
