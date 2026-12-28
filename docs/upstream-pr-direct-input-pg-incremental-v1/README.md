# Upstream PR Direct-Input Pack: `CrunchyData/pg_incremental` (`CONTRIBUTION-06` / `pg_incremental`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／直接提出可能候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `CrunchyData/pg_incremental`（`CONTRIBUTION-06` / SQL拡張名 `pg_incremental`、公開対象 `ready` 24件のうち `#1693` 完了済みの `powa-team/powa-archivist` 以外の最優先候補）
- **既存成果物（最も揃っている根拠）**:
  - **`#1018`**（HEAD `0073df046a616083aa383cc885fa04831354793f`）: 公開一次資料ベースの上流連絡準備パック（`v1.6.1`・ライセンス `PostgreSQL`・公式窓口確認・事前Issue骨子）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-06` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **`#1694`**（HEAD `7405773c2dd12a3ff8035fd99a17068afca9967b`）: `ready` 24件の機械的 live routing・重複確認（`CrunchyData/pg_incremental` は `routeEnabled: true`、`archived: false`、`issueProject: 0`、`pullRequestProject: 0`、`issueAuthor: 0`、`pullRequestAuthor: 0` を実測確認済み）
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/pg_incremental/patches/win32-msvc-compat.patch` およびリリース `pg_incremental/v1.6.1-windows.1`（PG 15–19 Windows x64）
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#1018`・`#1666` は情報提供（informational notice）Issue 文案までで、**上流リポジトリへ `src/init.c` の Win32 MSVC `PGDLLEXPORT` 互換パッチを Pull Request としてそのまま提出するための直接入力一式**（①上流PR形式の英文タイトル、②PR本文英文［Purpose・Changes・Compatibility・How to Test・Test Results欄］、③現行 `main` 向け変更ファイル一覧と hunk 置換前後＋検証済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPR（`#1693` `powa-archivist`・`#1694` live check 含む）に `CrunchyData/pg_incremental` 向けの上流PR直接提出入力パックは存在しない（重複 `0` 件）。
  - 上流 `CrunchyData/pg_incremental` のオープンPRは実測 `0` 件（重複PRなし）。
  - `private-prep`／`hold` 48件・`watch` 6件・`defer` 1件とは完全に分離・非混入。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/CrunchyData/pg_incremental` (`base: main`, verified HEAD `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`)

```text
Add PGDLLEXPORT to _PG_init forward declaration in src/init.c for MSVC builds
```

---

## 3. 上流提出用 PR 本文（英文）

```markdown
## Purpose
Enable clean Windows x64 MSVC builds of `pg_incremental` by adding `extern PGDLLEXPORT` to the `_PG_init(void)` forward declaration in `src/init.c`.

On Windows with MSVC, PostgreSQL expects module entry points such as `_PG_init` to be exported from `pg_incremental.dll` via `PGDLLEXPORT`. Without `PGDLLEXPORT` on the forward declaration, MSVC either fails to export `_PG_init` or rejects mismatched linkage declarations depending on the PostgreSQL header version.

## Changes
- `src/init.c` (line 12 on `main` `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`):
  - Change `void		_PG_init(void);` to `extern PGDLLEXPORT void _PG_init(void);`.

## Compatibility
- **Non-Windows (Linux / macOS / BSD)**: `PGDLLEXPORT` expands to empty on non-Windows platforms, so this change is a compile-time no-op with zero runtime or ABI impact.
- **PostgreSQL versions**: Valid across PostgreSQL 15 through 19.
- **SQL / extension schema**: No SQL, control file, or catalog changes.

## How to Test
1. Apply the patch on top of `CrunchyData/pg_incremental` `main` (`dfb798d20fe7472a2e3b85fb596d2487ec739ba0`):
   ```bash
   git apply pg-incremental-main-win32-msvc-compat.patch
   ```
2. On Linux/Unix: build and run the regression suite (`make && make installcheck` or the repository CI workflow `.github/workflows/ci.yml`).
3. On Windows x64 (MSVC, PostgreSQL 15–19): compile `pg_incremental.dll` and confirm `_PG_init` is exported cleanly without linkage errors.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `main` (`dfb798d20fe7472a2e3b85fb596d2487ec739ba0`) `src/init.c` (`blob 9c0d870`).
- [x] Same 1-line patch is used in the unofficial Windows x64 build (`pgextwin/build` `pg_incremental/v1.6.1-windows.1`): https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/patches/win32-msvc-compat.patch
- [ ] Upstream Linux CI (`.github/workflows/ci.yml`) pass confirmed after PR creation: _[pending — record CI run URL after opening PR]_
- [ ] Local Windows x64 MSVC build & `_PG_init` export re-confirmed on current `main`: _[pending — record PG version & MSVC toolset after local check]_

## References
- Upstream file: https://github.com/CrunchyData/pg_incremental/blob/dfb798d20fe7472a2e3b85fb596d2487ec739ba0/src/init.c
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/pg_incremental/patches/win32-msvc-compat.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/pg_incremental%2Fv1.6.1-windows.1
- Project catalog: https://pgextwin.github.io/catalog/
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `CrunchyData/pg_incremental`（`main` HEAD `dfb798d20fe7472a2e3b85fb596d2487ec739ba0`）
- **変更ファイル数**: `1` ファイル（`src/init.c`）、`1` hunk（`+1 / -1` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-pg-incremental-v1/pg-incremental-main-win32-msvc-compat.patch`

### Hunk 1: `src/init.c`（12行目）

**Before（置換前）**:
```c
void		_PG_init(void);
```

**After（置換後）**:
```c
extern PGDLLEXPORT void _PG_init(void);
```

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/CrunchyData/pg_incremental/pulls` および `https://github.com/CrunchyData/pg_incremental/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `CrunchyData/pg_incremental` を fork し、`main` 最新 HEAD から作業ブランチ（例：`fix/win32-pgdllexport-pg-init`）を切る。
- [ ] `git apply --check pg-incremental-main-win32-msvc-compat.patch` → `git apply pg-incremental-main-win32-msvc-compat.patch` を実行し、`git diff` が Hunk 1 と完全一致することを確認する。
- [ ] 可能な環境でビルド／テストを実行し、PR 本文の `Test Results` 未実測チェックボックス欄を実測結果で更新する。
- [ ] fork へ push し、`CrunchyData/pg_incremental` `main` 宛に本パックの英文タイトル・英文本文で PR を作成する。
- [ ] PR 作成後、上流 GitHub Actions（`.github/workflows/ci.yml`）の実行結果を確認し、返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・帰属確認**: 上流リポジトリは `PostgreSQL` ライセンスであり、本パッチは `src/init.c` の1行宣言修正のみで外部コードの混入はありません。
2. **informational notice（`#1666` `CONTRIBUTION-06`）との役割分担**: `#1666` は非公式 Windows ビルド公開の情報提供 Issue 文面、本パックは MSVC 互換1行パッチを直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Upstream Linux CI」「Local Windows x64 MSVC build & `_PG_init` export」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
