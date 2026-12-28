# Upstream PR Direct-Input Pack: `pgq/pgq` (`CONTRIBUTION-17` / `pgq`)

**ステータス: 上流PR直接提出入力 完備（未送信・`DRAFT_NOT_SENT`／上流承認 `0/79`・実送信 `0/79` 維持／直接提出可能候補 `+1`）**
※上流リポジトリへの実送信・PR作成・Issue投稿・正式収録・公開・実署名・マージ・改名・Public化／非公開化・削除・課金・ドラフトPRのready化は一切行っていません。

## 1. 候補選定根拠と既存PR照合（重複なし）

- **選定候補**: `pgq/pgq`（`CONTRIBUTION-17` / SQL拡張名 `pgq`、公開対象 `ready` 24件のうち完了済みの `CONTRIBUTION-21` `#1693`・`CONTRIBUTION-06` `#1695` および dot 担当中の `CONTRIBUTION-14・12・22` 以外の最優先未完備候補）
- **既存成果物（最も揃っている根拠）**:
  - **`#1045`**（HEAD `ab2dd98a594e087c1627c28e49869b2bf5bafbf6`）: 公開一次資料ベースの上流連絡準備パック（`v3.5.3`・ライセンス `ISC`・公式窓口確認・事前Issue文案）
  - **`#1666`**（HEAD `5ed24474a140a94611a2e2fa260dee2499938874`）: `ready` 24件 英文最終清書（`CONTRIBUTION-17` informational notice Issue タイトル・本文）
  - **`#1675`**（HEAD `3d471b3dd1e4a16d04db7058232dd2de6c532a47`）: 79件統合オーナー承認提示パック
  - **`#1694`**（HEAD `7405773c2dd12a3ff8035fd99a17068afca9967b`）: `ready` 24件の機械的 live routing・重複確認（`pgq/pgq` は `routeEnabled: true`、`archived: false`、`issueProject: 0`、`pullRequestProject: 0`、`issueAuthor: 0`、`pullRequestAuthor: 0` を実測確認済み）
  - **公開済みパッチ・リリース**: `pgextwin/build` の `extensions/pgq/patches/win32-msvc-compat.patch` およびリリース `pgq/v3.5.3-windows.1`（PG 15–19 Windows x64）
- **残っていた不足（補完前 `2/7` → 補完後 `7/7`）**:
  - 既存 `#1045`・`#1666` は情報提供（informational notice）Issue 文案までで、**上流リポジトリへ `lowlevel/insert_event.c` の Win32 MSVC `PGDLLEXPORT` 互換パッチを Pull Request としてそのまま提出するための直接入力一式**（①上流PR形式の英文タイトル、②PR本文英文［Purpose・Changes・Compatibility・How to Test・Test Results欄］、③現行 `master` 向け変更ファイル一覧と hunk 置換前後＋検証済み patch、④PR提出手順チェックリスト、⑤PR提出前の人間確認項目）が未作成だったため、不足分のみを補完した。
- **重複確認**:
  - `pgextwin/pgextwin-build-staging` の既存オープンPR（`#1693` `powa-archivist`・`#1694` live check・`#1695` `pg_incremental` 含む）に `pgq/pgq` 向けの上流PR直接提出入力パックは存在しない（重複 `0` 件）。
  - 上流 `pgq/pgq` のオープンPRは実測 `0` 件（重複PRなし）。
  - dot 担当中の `CONTRIBUTION-14・12・22` および `private-prep`／`hold` 48件・`watch` 6件・`defer` 1件とは完全に分離・非混入。

---

## 2. 上流提出用 PR タイトル（英文）

Target repository: `https://github.com/pgq/pgq` (`base: master`, verified HEAD `77055f8267b86f0443e4257425d52bf1c3595a5c`)

```text
Add PGDLLEXPORT to pgq_insert_event_raw forward declaration for MSVC builds
```

---

## 3. 上流提出用 PR 本文（英文）

```markdown
## Purpose
Fix Windows x64 MSVC builds of `pgq_lowlevel` on PostgreSQL 16+ by adding `PGDLLEXPORT` to the forward declaration of `pgq_insert_event_raw` in `lowlevel/insert_event.c`.

On PostgreSQL 16+, `PG_FUNCTION_INFO_V1(pgq_insert_event_raw)` declares the function with `PGDLLEXPORT`. Without matching `PGDLLEXPORT` on the preceding forward declaration, MSVC rejects the redeclaration (`C2375`) and fails to export `pgq_insert_event_raw` from `pgq_lowlevel.dll`.

## Changes
- `lowlevel/insert_event.c` (line 47 on `master` `77055f8267b86f0443e4257425d52bf1c3595a5c`):
  - Change `Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);` to `PGDLLEXPORT Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);`.

## Compatibility
- **Non-Windows (Linux / macOS / BSD)**: `PGDLLEXPORT` expands to empty on non-Windows platforms, so this change is a compile-time no-op with zero behavioral or ABI impact.
- **PostgreSQL versions**: Valid across PostgreSQL 15 through 19 (matching `PG_FUNCTION_INFO_V1` on PostgreSQL 16+ while remaining valid on PostgreSQL 15).
- **SQL / extension schema**: No SQL, control file, or catalog changes.

## How to Test
1. Apply the patch on top of `pgq/pgq` `master` (`77055f8267b86f0443e4257425d52bf1c3595a5c`):
   ```bash
   git apply pgq-master-win32-msvc-compat.patch
   ```
2. On Linux/Unix: build and run the existing regression suite (`make && make installcheck` or the repository CI workflow `.github/workflows/ci.yml`).
3. On Windows x64 (MSVC, PostgreSQL 16+): compile `pgq_lowlevel.dll` against PostgreSQL headers and confirm there is no `C2375` redeclaration error and that `pgq_insert_event_raw` is exported cleanly.

## Test Results
- [x] Verified clean zero-offset patch application (`git apply --check`) against upstream `master` (`77055f8267b86f0443e4257425d52bf1c3595a5c`) `lowlevel/insert_event.c` (`blob 11d3365`).
- [x] Same 1-line patch is used in the unofficial Windows x64 build (`pgextwin/build` `pgq/v3.5.3-windows.1`): https://github.com/pgextwin/build/blob/main/extensions/pgq/patches/win32-msvc-compat.patch
- [ ] Upstream Linux CI (`.github/workflows/ci.yml`) pass confirmed after PR creation: _[pending — record CI run URL after opening PR]_
- [ ] Local Windows x64 MSVC build & `pgq_insert_event_raw` export re-confirmed on current `master`: _[pending — record PG version & MSVC toolset after local check]_

## References
- Upstream file: https://github.com/pgq/pgq/blob/77055f8267b86f0443e4257425d52bf1c3595a5c/lowlevel/insert_event.c
- Reference patch in pgextwin: https://github.com/pgextwin/build/blob/main/extensions/pgq/patches/win32-msvc-compat.patch
- Reference Windows x64 release: https://github.com/pgextwin/build/releases/tag/pgq%2Fv3.5.3-windows.1
- Project catalog: https://pgextwin.github.io/catalog/
```

---

## 4. 変更ファイル一覧と Hunk 1対1 置換対応

- **対象リポジトリ**: `pgq/pgq`（`master` HEAD `77055f8267b86f0443e4257425d52bf1c3595a5c`）
- **変更ファイル数**: `1` ファイル（`lowlevel/insert_event.c`）、`1` hunk（`+1 / -1` 行）
- **パッチファイル**: `docs/upstream-pr-direct-input-pgq-v1/pgq-master-win32-msvc-compat.patch`

### Hunk 1: `lowlevel/insert_event.c`（47行目）

**Before（置換前）**:
```c
Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
```

**After（置換後）**:
```c
PGDLLEXPORT Datum pgq_insert_event_raw(PG_FUNCTION_ARGS);
```

---

## 5. 提出手順チェックリスト（人間実行用・未送信）

- [ ] オーナー承認を取得する（現在：上流承認 `0/79`・実送信 `0/79`）。
- [ ] `https://github.com/pgq/pgq/pulls` および `https://github.com/pgq/pgq/issues` を再確認し、提出直前時点で重複する PR／Issue がないことを確認する。
- [ ] `pgq/pgq` を fork し、`master` 最新 HEAD から作業ブランチ（例：`fix/win32-pgdllexport-insert-event`）を切る。
- [ ] `git apply --check pgq-master-win32-msvc-compat.patch` → `git apply pgq-master-win32-msvc-compat.patch` を実行し、`git diff` が Hunk 1 と完全一致することを確認する。
- [ ] 可能な環境でビルド／テストを実行し、PR 本文の `Test Results` 未実測チェックボックス欄を実測結果で更新する。
- [ ] fork へ push し、`pgq/pgq` `master` 宛に本パックの英文タイトル・英文本文で PR を作成する。
- [ ] PR 作成後、上流 GitHub Actions（`.github/workflows/ci.yml`）の実行結果を確認し、返信監視へ移行する。

---

## 6. 提出前の人間確認項目（日本語）

1. **ライセンス・帰属確認**: 上流リポジトリは `ISC` ライセンスであり、本パッチは `lowlevel/insert_event.c` の1行宣言修正のみで外部コードの混入はありません。
2. **informational notice（`#1666` `CONTRIBUTION-17`）との役割分担**: `#1666` は非公式 Windows ビルド公開の情報提供 Issue 文面、本パックは MSVC 互換1行パッチを直接上流へ還元する PR 文面です。両方出すか PR のみに統合するかはオーナー判断としてください。
3. **未実測欄の扱い**: PR 本文の `Test Results` にある「Upstream Linux CI」「Local Windows x64 MSVC build & `pgq_insert_event_raw` export」は未実測のためチェック未済としています。実測せずに `[x]` へ変更しないでください。
4. **送信ペース・停止条件**: `#1675` の統合承認ルール（1日上限・送信間隔・返信監視・停止条件）に従い、オーナー承認後にのみ手動提出してください。
