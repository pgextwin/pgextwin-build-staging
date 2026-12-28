# Upstream PR Direct-Input Pack: `powa-team/powa-archivist` (`CONTRIBUTION-21` / `powa`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／直接提出可能候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `powa-team/powa-archivist`（`CONTRIBUTION-21` / SQL拡張名 `powa`、公開対象 `ready` 24件の1件）
- **既存成果物（最も揃っている根拠）**:
  - **`#1056`**（HEAD `0c7d5a8f98ff103ddfb92f955c5af7048d573f11`）: 公開一次資料ベースの事前連絡準備パック（`REL_5_3_0`・ライセンス `PostgreSQL`・公式窓口確認・事前Issue文案）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-21` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/powa/patches/win32-pgdllexport.patch` およびリリース `powa/v5.3.0-windows.1`（PG 15–19 Windows x64）
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#1056`・`#1666` は情報提供（informational notice）Issue 文案までで、**上流リポジトリへ MSVC `PGDLLEXPORT` パッチを Pull Request としてそのまま提出するための直接入力一式**（①上流PR形式の英文タイトル、②PR本文英文［目的・変更内容・互換性・テスト方法・テスト結果欄］、③現行 `master` 向け変更ファイル一覧と hunk 置換前後＋検証済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPRに `powa-team/powa-archivist` 向けの上流PR直接提出入力パックは存在しない（0件）。
  - 上流 `powa-team/powa-archivist` のオープンPRは実測 `0` 件（重複PRなし）。
  - 既確認範囲（`#1681`／`#1686`／`#1688`／`#1690`／`#1691`／`#1692`）および `private-prep`／`hold` 48 とは非重複・非混入。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/powa-team/powa-archivist` (`base: master`, verified HEAD `fbed7034e9d52250a274f8435cd42cb7ab1ad81f`)

```text
Add PGDLLEXPORT to SQL-callable forward declarations in powa.c for MSVC builds
```

---

## 3. 上流提出用 PR 本文（英文）

```markdown
## Purpose
Fix Windows x64 MSVC builds of `powa` on PostgreSQL 16+ by aligning the forward declarations of `powa_stat_user_functions` and `powa_stat_all_rel` in `powa.c` with the `PGDLLEXPORT` linkage emitted by `PG_FUNCTION_INFO_V1`.

Without `PGDLLEXPORT` on the forward declarations, MSVC rejects the redeclaration with compiler error `C2375` and fails to export the two SQL-callable entry points from `powa.dll`.

## Changes
- `powa.c` (lines 80–81 on `master` `fbed7034e9d52250a274f8435cd42cb7ab1ad81f`):
  - Update the forward declarations of `powa_stat_user_functions(PG_FUNCTION_ARGS)` and `powa_stat_all_rel(PG_FUNCTION_ARGS)` from `Datum` to `extern PGDLLEXPORT Datum`.
  - Add a brief inline comment explaining the `PG_FUNCTION_INFO_V1` / MSVC `C2375` requirement.
  - Note: `powa_main` directly below in `powa.c` already uses `PGDLLEXPORT`.

## Compatibility
- **Non-Windows (Linux / macOS / BSD)**: `PGDLLEXPORT` expands to empty on non-Windows platforms, so this change is a no-op with zero behavioral or ABI impact.
- **PostgreSQL versions**: Compatible with PostgreSQL 15 through 19 (matching `PG_FUNCTION_INFO_V1` on PostgreSQL 16+ while remaining valid on PostgreSQL 15).
- **SQL / extension schema**: No SQL, control file, or catalog changes.

## How to Test
1. Apply the patch on top of `powa-team/powa-archivist` `master` (`fbed7034e9d52250a274f8435cd42cb7ab1ad81f`):
   ```bash
   git apply powa-master-win32-pgdllexport.patch
   ```
2. On Linux/Unix: build and run the existing regression suite (`make && make installcheck` or the repository GitHub Actions workflow `.github/workflows/tests.yml`).
3. On Windows x64 (MSVC, PostgreSQL 16+): compile `powa.dll` against PostgreSQL headers and verify there is no `C2375` redeclaration error and that `powa_stat_user_functions` and `powa_stat_all_rel` are exported.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `master` (`fbed7034e9d52250a274f8435cd42cb7ab1ad81f`) `powa.c` (`blob d4e8a49`).
- [x] Same patch is used in the unofficial Windows x64 build (`pgextwin/build` `powa/v5.3.0-windows.1`): https://github.com/pgextwin/build/blob/main/extensions/powa/patches/win32-pgdllexport.patch
- [ ] Upstream Linux CI (`.github/workflows/tests.yml`) pass confirmed after PR creation: _[pending — record CI run URL after opening PR]_
- [ ] Local Windows x64 MSVC build & export check re-confirmed on current `master`: _[pending — record PG version & MSVC toolset after local check]_

## References
- Upstream file: https://github.com/powa-team/powa-archivist/blob/fbed7034e9d52250a274f8435cd42cb7ab1ad81f/powa.c
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/powa/patches/win32-pgdllexport.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/powa%2Fv5.3.0-windows.1
- Project catalog: https://pgextwin.github.io/catalog/
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `powa-team/powa-archivist`（`master` HEAD `fbed7034e9d52250a274f8435cd42cb7ab1ad81f`）
- **変更ファイル数**: `1` ファイル（`powa.c`）、`1` hunk（`+7 / -2` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-powa-archivist-v1/powa-master-win32-pgdllexport.patch`

### Hunk 1: `powa.c`（80–81行目）

**Before（置換前）**:
```c
Datum		powa_stat_user_functions(PG_FUNCTION_ARGS);
Datum		powa_stat_all_rel(PG_FUNCTION_ARGS);
```

**After（置換後）**:
```c
/*
 * SQL-callable entry points. PGDLLEXPORT must match the declaration that
 * PG_FUNCTION_INFO_V1 emits on PostgreSQL 16+, otherwise MSVC rejects the
 * redeclaration (C2375) and the symbols are not exported from powa.dll.
 */
extern PGDLLEXPORT Datum powa_stat_user_functions(PG_FUNCTION_ARGS);
extern PGDLLEXPORT Datum powa_stat_all_rel(PG_FUNCTION_ARGS);
```

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/powa-team/powa-archivist/pulls` および `https://github.com/powa-team/powa-archivist/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `powa-team/powa-archivist` を fork し、`master` 最新 HEAD から作業ブランチ（例：`fix/win32-pgdllexport-forward-decls`）を切る。
- [ ] `git apply --check powa-master-win32-pgdllexport.patch` → `git apply powa-master-win32-pgdllexport.patch` を実行し、`git diff` が Hunk 1 と完全一致することを確認する。
- [ ] 可能な環境でビルド／テストを実行し、PR 本文の `Test Results` 未実測チェックボックス欄を実測結果で更新する。
- [ ] fork へ push し、`powa-team/powa-archivist` `master` 宛に本パックの英文タイトル・英文本文で PR を作成する。
- [ ] PR 作成後、上流 GitHub Actions（`.github/workflows/tests.yml`）の実行結果を確認し、返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・帰属確認**: 上流リポジトリは `PostgreSQL` ライセンスであり、本パッチは `powa.c` 内の2行の宣言修正＋コメント追加のみで外部コードの混入はありません。
2. **informational notice（`#1666` `CONTRIBUTION-21`）との役割分担**: `#1666` は非公式 Windows ビルド公開の事前／事後情報提供 Issue 文面、本パックはコード修正パッチを直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Upstream Linux CI」「Local Windows x64 MSVC re-check on current master」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
