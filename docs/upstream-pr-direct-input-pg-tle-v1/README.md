# Upstream PR Direct-Input Pack: `aws/pg_tle` (`CONTRIBUTION-03` / `pg_tle`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／直接提出可能候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `aws/pg_tle`（`CONTRIBUTION-03` / SQL拡張名 `pg_tle`、公開対象 `ready` 24件のうち既完了の `#1693` `powa`・`#1695` `pg_incremental`・`#1696` `pgq`・`#1698` `roaringbitmap`・`#1699` `system_stats` および dot 側経路作業 `#1694`・`#1697`・`#1700`・`#1701` 以外の最優先未完候補）
- **既存成果物（選定理由）**:
  - **`#1022`**（HEAD `74725688970859483f180bda4a9e698baf92e9d7`）: 公開一次資料ベースの上流連絡準備パック（`v1.5.3`・ライセンス `Apache-2.0`・公式窓口確認・事前Issue文案）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-03` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **`#1694`**（HEAD `7405773c2dd12a3ff8035fd99a17068afca9967b`）: `ready` 24件の機械的 live routing・重複確認（`aws/pg_tle` は `routeEnabled: true`、`archived: false`、`issueProject: 0`、`pullRequestProject: 0`、`issueAuthor: 0`、`pullRequestAuthor: 0` を実測確認済み）
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/pg_tle/patches/win32-msvc-compat.patch` およびリリース `pg_tle/v1.5.3-windows.1`（PG 15–19 Windows x64）
  - ※選定時の実測除外：`2ndQuadrant/pglogical`（`CONTRIBUTION-01`）は上流に同一趣旨のオープンPR `#528` が既に存在、`petere/pguint`（`CONTRIBUTION-15`）はパッチ対象 `generate.py` が現行 `master` に不在だったため除外し、現行 `main`（`48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09`）へオフセット0でクリーン適用できる `aws/pg_tle` を選定した。
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#1022`・`#1666` は情報提供（informational notice）Issue 文案までで、**上流 `aws/pg_tle` の `.github/PULL_REQUEST_TEMPLATE.md` 形式に沿った Pull Request 直接提出入力一式**（①上流PR英文タイトル、②PR英文本文［テンプレート準拠・Purpose・Changes・Compatibility・How to Test・Test Results欄］、③現行 `main` 向け変更ファイル3件と全11 hunk 置換前後＋オフセット0再生成済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPR（`#1693`〜`#1701` 含む）に `aws/pg_tle` 向けの上流PR直接提出入力パックは存在しない（重複 `0` 件）。
  - dot 担当中の `CONTRIBUTION-14・12・22・25` 経路作業および `private-prep`／`hold` 48件・`watch` 6件・`defer` 1件とは完全に分離・非混入。
  - 上流 `aws/pg_tle` のオープンPRは `#328`・`#326`・`#325`・`#318`・`#317`・`#297` の6件のみで、Windows/MSVC 互換PRとの重複は `0` 件。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/aws/pg_tle` (`base: main`, verified HEAD `48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09`)

```text
Fix Windows x64 MSVC build compatibility (compatibility.h, tleextension.c, uni_api.c)
```

---

## 3. 上流提出用 PR 本文（英文・`aws/pg_tle` `.github/PULL_REQUEST_TEMPLATE.md` 準拠）

```markdown
Issue #, if available:

Description of changes:

## Purpose
Enable clean Windows x64 MSVC builds of `pg_tle` on PostgreSQL 15–19 with three minimal portability fixes:

1. **Avoid GCC statement expression in `include/compatibility.h`**: Replace the GCC-only `({ ... })` statement expression in the PostgreSQL 19 `FuncnameGetCandidates` compatibility macro with a standard C `static inline` helper (`pg_tle_funcname_get_candidates`), since MSVC does not support GNU statement expressions.
2. **Guard `<unistd.h>` and remove redundant forward declarations in `src/tleextension.c`**: Guard `#include <unistd.h>` with `#ifndef _MSC_VER` and remove 8 redundant `Datum pg_tle_*(PG_FUNCTION_ARGS);` forward declarations immediately preceding `PG_FUNCTION_INFO_V1(...)` (which cause MSVC `C2375` linkage redeclaration errors on PostgreSQL 16+ where `PG_FUNCTION_INFO_V1` emits `PGDLLEXPORT`).
3. **Export module lifecycle entry points in `src/uni_api.c`**: Add `extern PGDLLEXPORT` to `_PG_init(void)` and `_PG_fini(void)` so MSVC exports both symbols from `pg_tle.dll`.

## Changes
- `include/compatibility.h` (1 hunk): add `pg_tle_funcname_get_candidates(...)` `static inline` helper and call it from the compatibility macro.
- `src/tleextension.c` (9 hunks): guard `#include <unistd.h>` with `#ifndef _MSC_VER` and remove 8 redundant forward declarations before `PG_FUNCTION_INFO_V1`.
- `src/uni_api.c` (1 hunk): add `extern PGDLLEXPORT` to `_PG_init(void)` and `_PG_fini(void)`.

## Compatibility
- **Non-Windows (Linux / macOS / BSD)**: `PGDLLEXPORT` expands to empty, `<unistd.h>` remains included when `_MSC_VER` is not defined, and `pg_tle_funcname_get_candidates` is an equivalent `static inline` wrapper — zero behavioral or ABI change.
- **PostgreSQL versions**: Compatible with PostgreSQL 15 through 19.
- **SQL / extension schema**: No SQL, control file, or catalog changes.

## How to Test
1. Apply the patch on top of `aws/pg_tle` `main` (`48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09`):
   ```bash
   git apply pg-tle-main-win32-msvc-compat.patch
   ```
2. On Linux/Unix: build and run the regression suite (`make && make installcheck` or `.github/workflows/test.yml`).
3. On Windows x64 (MSVC, PostgreSQL 15–19): compile `pg_tle.dll` and verify clean compilation with no statement-expression or `C2375` errors and exported `_PG_init` / `_PG_fini` / SQL-callable symbols.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `main` (`48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09`) across all 3 target files.
- [x] Equivalent patch is used in the unofficial Windows x64 build (`pgextwin/build` `pg_tle/v1.5.3-windows.1`): https://github.com/pgextwin/build/blob/main/extensions/pg_tle/patches/win32-msvc-compat.patch
- [ ] Upstream Linux CI (`.github/workflows/test.yml`) pass confirmed after PR creation: _[pending — record CI run URL after opening PR]_
- [ ] Local Windows x64 MSVC build & regression re-confirmed on current `main`: _[pending — record PG version & MSVC toolset after local check]_

## References
- Upstream file: https://github.com/aws/pg_tle/blob/48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09/include/compatibility.h
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/pg_tle/patches/win32-msvc-compat.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/pg_tle%2Fv1.5.3-windows.1
- Project catalog: https://pgextwin.github.io/catalog/

By submitting this pull request, I confirm that my contribution is made under the terms of the Apache 2.0 license.
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `aws/pg_tle`（`main` HEAD `48901f6e12e1e19b6b69eb488ef2d34cf3d6dd09`）
- **変更ファイル数**: `3` ファイル、`11` hunks（`+20 / -12` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-pg-tle-v1/pg-tle-main-win32-msvc-compat.patch`

| ファイル | Hunk数 | 行数差分 | 置換内容（Before → After） |
|---|---|---|---|
| `include/compatibility.h` | 1 | `+16 / -2` | GCC statement expression `({ int _fgc_flags = 0; FuncnameGetCandidates(...); })` → `static inline FuncCandidateList pg_tle_funcname_get_candidates(...)` 呼び出し |
| `src/tleextension.c` | 9 | `+2 / -8` | Hunk 1: `#include <unistd.h>` を `#ifndef _MSC_VER` でガード；Hunks 2–9: `PG_FUNCTION_INFO_V1` 直前の重複 `Datum pg_tle_*(PG_FUNCTION_ARGS);` 8行を削除 |
| `src/uni_api.c` | 1 | `+2 / -2` | `void _PG_init(void);` / `void _PG_fini(void);` → `extern PGDLLEXPORT void _PG_init(void);` / `extern PGDLLEXPORT void _PG_fini(void);` |

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/aws/pg_tle/pulls` および `https://github.com/aws/pg_tle/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `aws/pg_tle` を fork し、`main` 最新 HEAD から作業ブランチ（例：`fix/win32-msvc-compat`）を切る。
- [ ] `git apply --check pg-tle-main-win32-msvc-compat.patch` → `git apply pg-tle-main-win32-msvc-compat.patch` を実行し、`git diff` が3ファイル11 hunks と完全一致することを確認する。
- [ ] 可能な環境でビルド／テストを実行し、PR 本文の `Test Results` 未実測チェックボックス欄を実測結果で更新する。
- [ ] fork へ push し、`aws/pg_tle` `main` 宛に本パックの英文タイトル・英文本文（Apache 2.0 確認文含む）で PR を作成する。
- [ ] PR 作成後、上流 GitHub Actions（`.github/workflows/test.yml`）の実行結果を確認し、返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・テンプレート確認**: `aws/pg_tle` は `Apache-2.0` ライセンスで、PRテンプレート末尾の `"By submitting this pull request, I confirm that my contribution is made under the terms of the Apache 2.0 license."` を含めています。提出者が Apache 2.0 での貢献に同意したうえで提出してください。
2. **informational notice（`#1666` `CONTRIBUTION-03`）との役割分担**: `#1666` は非公式 Windows ビルド公開の情報提供 Issue 文面、本パックは MSVC 互換パッチを直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Upstream Linux CI」「Local Windows x64 MSVC build & regression」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
