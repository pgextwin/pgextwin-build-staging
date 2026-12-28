# Upstream PR Direct-Input Pack: `ChenHuajun/pg_roaringbitmap` (`CONTRIBUTION-05` / `roaringbitmap`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／完成候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `ChenHuajun/pg_roaringbitmap`（`CONTRIBUTION-05` / SQL拡張名 `roaringbitmap`、公開対象 `ready` 24件のうち完了済みの `#1693` `powa`・`#1695` `pg_incremental`・`#1696` `pgq` および dot 担当中の `CONTRIBUTION-14・12・22` 以外の最優先未完備候補）
- **既存成果物（選定理由）**:
  - **`#528`**（HEAD `705c5b83f029c88a031478831f4ea479602d4630`）: パッチ本体提案（`[patch proposal only] roaringbitmap Windows LLP64 PG_INT32_MIN/MAX & strtoll fix`）
  - **`#1048`**（HEAD `547a2f905121de567b40bb9317417c6bd4b816f2`）: 公開一次資料ベースの上流連絡準備パック（`v1.3.0`・ライセンス `Apache-2.0`・公式窓口確認・事前Issue文案）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-05` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **`#1694`**（HEAD `7405773c2dd12a3ff8035fd99a17068afca9967b`）: `ready` 24件の機械的 live routing・重複確認（`ChenHuajun/pg_roaringbitmap` は `routeEnabled: true`、`archived: false`、`issueProject: 0`、`pullRequestProject: 0`、`issueAuthor: 0`、`pullRequestAuthor: 0` を実測確認済み）
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/roaringbitmap/patches/win32-msvc-compat.patch` およびリリース `roaringbitmap/v1.3.0-windows.1`（PG 15–19 Windows x64）
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#528` はパッチ本体提案のみ、`#1048`・`#1666` は情報提供 Issue 文案のみで、**上流 `ChenHuajun/pg_roaringbitmap` へ `roaringbitmap.c` の Windows LLP64 / MSVC 互換パッチを Pull Request としてそのまま提出するための直接入力一式**（①上流PR形式の英文タイトル、②PR本文英文［Purpose・Changes・Compatibility・How to Test・Test Results欄］、③現行 `master` 向け変更ファイル一覧と全7 hunk 置換前後＋検証済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPR（`#1693`・`#1694`・`#1695`・`#1696`・`#1697` 含む）に `ChenHuajun/pg_roaringbitmap` 向けの上流PR直接提出入力パックは存在しない（重複 `0` 件）。
  - dot 担当中の `CONTRIBUTION-14・12・22`（`#1697`）および `private-prep`／`hold` 48件・`watch` 6件・`defer` 1件とは完全に分離・非混入。
  - 上流 `ChenHuajun/pg_roaringbitmap` のオープンPRは `#84`（CRoaring bulk calls）と `#42`（fuzzer）の2件のみで、Windows/MSVC 互換PRとの重複は `0` 件。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/ChenHuajun/pg_roaringbitmap` (`base: master`, verified HEAD `9183dc7eb8a15c06541f10ec8a9039c94b282167`)

```text
Fix Windows x64 MSVC and LLP64 compatibility in roaringbitmap.c
```

---

## 3. 上流提出用 PR 本文（英文）

```markdown
## Purpose
Fix four Windows x64 (MSVC / LLP64) build and runtime compatibility issues in `roaringbitmap.c`:

1. **LLP64 32-bit range check in `roaringbitmap_in`**: On Windows x64, `long` is 32-bit, so `strtol()` clamps out-of-range values into `LONG_MIN`/`LONG_MAX` and `l < INT4_MIN || l > INT4_MAX` can fail to catch out-of-range 32-bit inputs reliably. Switching to `int64` with `strtoll()` and `PG_INT32_MIN`/`PG_INT32_MAX` makes 32-bit integer range checking portable across LP64 and LLP64.
2. **Macro-safe 32-bit bounds**: Define `INT4_MIN` / `INT4_MAX` via PostgreSQL's `PG_INT32_MIN` / `PG_INT32_MAX` instead of raw `-2147483648` (which MSVC treats as unsigned negation with warning/overflow semantics).
3. **`palloc` function-pointer compatibility**: Wrap `palloc` in a `static inline void *pg_malloc(size_t size)` helper for `rb_memory_hook.malloc` so `dllimport` linkage on `palloc` does not prevent static initializer assignment under MSVC.
4. **Module entry point export**: Add `extern PGDLLEXPORT` to `_PG_init(void)` so MSVC exports `_PG_init` from `roaringbitmap.dll`.

## Changes
- `roaringbitmap.c` (`master` `9183dc7eb8a15c06541f10ec8a9039c94b282167`, 7 hunks):
  - Replace `-2147483648` / `2147483647` with `PG_INT32_MIN` / `PG_INT32_MAX`.
  - Add `static inline void *pg_malloc(size_t size)` and assign `.malloc = pg_malloc` in `rb_memory_hook`.
  - Change `void _PG_init(void);` to `extern PGDLLEXPORT void _PG_init(void);`.
  - In `roaringbitmap_in`, change `long l;` + `strtol(...)` to `int64 l;` + `strtoll(...)`, check `PG_INT32_MIN`/`PG_INT32_MAX`, and pass `(int32) l` to `roaring_bitmap_add`.

## Compatibility
- **Non-Windows (Linux / macOS / BSD)**: `PGDLLEXPORT` expands to empty on non-Windows platforms; `PG_INT32_MIN`/`PG_INT32_MAX` and `int64`/`strtoll()` preserve identical 32-bit range validation behavior on LP64.
- **PostgreSQL versions**: Compatible with PostgreSQL 15 through 19.
- **SQL / extension schema**: No SQL, control file, or on-disk bitmap format changes.

## How to Test
1. Apply the patch on top of `ChenHuajun/pg_roaringbitmap` `master` (`9183dc7eb8a15c06541f10ec8a9039c94b282167`):
   ```bash
   git apply roaringbitmap-master-win32-msvc-compat.patch
   ```
2. On Linux/Unix: build and run the regression suite (`make && make installcheck` or `.github/workflows/build-test.yml`).
3. On Windows x64 (MSVC, PostgreSQL 15–19): compile `roaringbitmap.dll` and run `roaringbitmap_in` boundary tests including `-2147483648`, `2147483647`, `-2147483649`, and `2147483648`.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `master` (`9183dc7eb8a15c06541f10ec8a9039c94b282167`) `roaringbitmap.c` (`blob d31e977`).
- [x] Same patch is used in the unofficial Windows x64 build (`pgextwin/build` `roaringbitmap/v1.3.0-windows.1`): https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/patches/win32-msvc-compat.patch
- [ ] Upstream Linux CI (`.github/workflows/build-test.yml`) pass confirmed after PR creation: _[pending — record CI run URL after opening PR]_
- [ ] Local Windows x64 MSVC build & LLP64 boundary regression re-confirmed on current `master`: _[pending — record PG version & MSVC toolset after local check]_

## References
- Upstream file: https://github.com/ChenHuajun/pg_roaringbitmap/blob/9183dc7eb8a15c06541f10ec8a9039c94b282167/roaringbitmap.c
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/roaringbitmap/patches/win32-msvc-compat.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/roaringbitmap%2Fv1.3.0-windows.1
- Project catalog: https://pgextwin.github.io/catalog/
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `ChenHuajun/pg_roaringbitmap`（`master` HEAD `9183dc7eb8a15c06541f10ec8a9039c94b282167`）
- **変更ファイル数**: `1` ファイル（`roaringbitmap.c`）、`7` hunks（`+13 / -9` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-roaringbitmap-v1/roaringbitmap-master-win32-msvc-compat.patch`

| Hunk | 行範囲（`master`） | Before（置換前） | After（置換後） |
|---|---|---|---|
| 1 | L17–18 | `#define INT4_MIN -2147483648` / `#define INT4_MAX 2147483647` | `#define INT4_MIN PG_INT32_MIN` / `#define INT4_MAX PG_INT32_MAX` |
| 2 | L72–79 | `pg_malloc` 未定義、`.malloc = palloc,` | `static inline void *pg_malloc(size_t size) { return palloc(size); }` 追加、`.malloc = pg_malloc,` |
| 3 | L85 | `void        _PG_init(void);` | `extern PGDLLEXPORT void _PG_init(void);` |
| 4 | L240 | `long        l;` | `int64       l;` |
| 5 | L292–294 | `/* Parse int element */` / `l = strtol(ptr, &badp, 10);` | `/* Parse int element using strtoll() so 32-bit range checks work on Windows LLP64 */` / `l = strtoll(ptr, &badp, 10);` |
| 6 | L306 | `\|\| l < INT4_MIN \|\| l > INT4_MAX` | `\|\| l < PG_INT32_MIN \|\| l > PG_INT32_MAX` |
| 7 | L316 | `roaring_bitmap_add(r1, l);` | `roaring_bitmap_add(r1, (int32) l);` |

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/ChenHuajun/pg_roaringbitmap/pulls` および `https://github.com/ChenHuajun/pg_roaringbitmap/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `ChenHuajun/pg_roaringbitmap` を fork し、`master` 最新 HEAD から作業ブランチ（例：`fix/win32-msvc-llp64-compat`）を切る。
- [ ] `git apply --check roaringbitmap-master-win32-msvc-compat.patch` → `git apply roaringbitmap-master-win32-msvc-compat.patch` を実行し、`git diff` が全7 hunk と完全一致することを確認する。
- [ ] 可能な環境でビルド／テストを実行し、PR 本文の `Test Results` 未実測チェックボックス欄を実測結果で更新する。
- [ ] fork へ push し、`ChenHuajun/pg_roaringbitmap` `master` 宛に本パックの英文タイトル・英文本文で PR を作成する。
- [ ] PR 作成後、上流 GitHub Actions（`.github/workflows/build-test.yml`）の実行結果を確認し、返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・帰属確認**: 上流リポジトリは `Apache-2.0` ライセンスであり、本パッチは `roaringbitmap.c` 内の互換性修正のみで外部コードの混入はありません。
2. **informational notice（`#1666` `CONTRIBUTION-05`）との役割分担**: `#1666` は非公式 Windows ビルド公開の情報提供 Issue 文面、本パックは Windows LLP64 / MSVC 互換パッチを直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Upstream Linux CI」「Local Windows x64 MSVC build & LLP64 boundary regression」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
