# `defer 1 件`：`odbc_fdw` 自前フォーク（`ShutenOishi/odbc_fdw`）Windows x64 対応 直接入力

- **進捗位置づけ**: `defer直接入力 1/1 件`（オーナーの Windows CI 判定に即接続できる状態）
- **厳守フラグ**: `sent: false` / `approved: false`（実送信・実投稿・正式収録・公開・署名・マージ・リポ作成/改名/削除は一切未実施）
- **非公開管理**: `hold 48 件` は件数・グループ件数のみ（A `8` / B `26` / C `12` / D `2` = `48`）。個別名・内容は一切非掲載。

---

## 1. 既存準備とライブ現状の照合結果（2026-12-28 実測）

| 項目 | 実測結果 |
| --- | --- |
| 上流連絡準備（PR `#1723` / `CONTRIBUTION-04`） | `CartoDB/odbc_fdw` は読み取り専用のため送信不可（`defer`）。意図的プレースホルダ `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}` を保持。 |
| アーカイブ元リポジトリ | `CartoDB/odbc_fdw`（`archived: true`, `default_branch: master`, `pushed_at: 2026-01-05T11:04:30Z`, `open_issues: 32`, `forks: 24`） |
| **自前フォーク** | **`ShutenOishi/odbc_fdw`**（`fork: true`, `private: false`, `archived: false`, `default_branch: master`, `parent: CartoDB/odbc_fdw`） |
| 上流との差分 | **`ahead_by: 0`, `behind_by: 0`, `status: identical`**（`.github/workflows/` 未作成） |
| ライセンス | **PostgreSQL License**（`LICENSE` 本文確認済み：Copyright 2011 PGDG / 2016 CARTO。GitHub API SPDX 判定は `NOASSERTION`） |
| ソース構成 | 単一 C ソース `odbc_fdw.c` ＋ `odbc_fdw.control` ＋ SQL 7 ファイル（`0.2.0→0.5.2`） |
| 既存ビルドファイル | `Makefile`（`SHLIB_LINK = -lodbc`）、`odbc_fdw.vcxproj`（`PlatformToolset: v140`、`AdditionalDependencies` に `postgres.lib` のみで `odbc32.lib` 未明記） |
| 依存条件（Windows） | **Windows ODBC Driver Manager（`odbc32.dll` / `odbc32.lib`）**。実行時は接続先 DB に応じた Windows x64 ODBC ドライバが別途必要（SQL Server / MySQL / Oracle / SQLite 等）。 |
| `pgextwin/catalog` 現行収録 | **PG `15, 16, 17, 18, 19` 収録済み**（Release `odbc_fdw/v0.5.2.3-windows.1`、`reviewStatus: approved`） |

---

## 2. Windows x64 ビルド手順候補（2 案）

### 候補 1（推奨）: MSVC `cl.exe` 直接ビルド（`.vcxproj` の `v140` 依存回避）
`odbc_fdw.c` 単一ファイル構成のため、古い `odbc_fdw.vcxproj`（`v140`）に依存せず `windows-latest` の標準 MSVC ツールチェーンで直接ビルドする方式。

```powershell
# x64 Native Tools コマンドプロンプト相当の環境（PG_ROOT は PG 15–19 各展開先）
cl /nologo /O2 /MD /LD /W3 `
  /I"$PG_ROOT\include\server" `
  /I"$PG_ROOT\include\server\port\win32" `
  /I"$PG_ROOT\include\server\port\win32_msvc" `
  /I"$PG_ROOT\include" `
  odbc_fdw.c `
  /Fe:odbc_fdw.dll `
  /link /LIBPATH:"$PG_ROOT\lib" postgres.lib odbc32.lib
```

### 候補 2: `odbc_fdw.vcxproj` の `v143` 近代化
`PlatformToolset` を `v140` → `v143` へ更新し、`AdditionalDependencies` へ `odbc32.lib` を追加したうえで `msbuild` ビルドする方式（上流差分がやや増えるため、継続保守する場合のみ検討）。

---

## 3. CI ワークフロー案

別ファイル `ci-workflow-proposal-windows-x64.yml` に、PostgreSQL `15 / 16 / 17 / 18 / 19` マトリクスでの `odbc_fdw.dll` ビルド・エクスポート確認・最小 SQL ロード検証（`CREATE EXTENSION odbc_fdw;`）のドラフトワークフローを収録しています。

> 注意: 本ドラフトは `pgextwin-build-staging` 上の提案入力であり、`ShutenOishi/odbc_fdw` へはまだ配置していません。

---

## 4. 検証項目チェックリスト（Windows CI 判定用）

- [ ] **コンパイル検証**: PG `15` / `16` / `17` / `18` / `19`（Windows x64）すべてで警告・エラーを分類し `odbc_fdw.dll` を生成できること
- [ ] **リンク依存検証**: `dumpbin /dependents odbc_fdw.dll` で `ODBC32.dll` / `postgres.exe` 等の想定依存のみであることを確認（予期せぬランタイム DLL 混入なし）
- [ ] **パッケージング検証**: `odbc_fdw.dll`・`odbc_fdw.control`・全 `odbc_fdw--*.sql`（`0.5.2` ＋ 移行 SQL 6 本）・`LICENSE` を含むこと
- [ ] **ロードスモーク検証**: 一時 PG インスタンスで `CREATE EXTENSION odbc_fdw;` および `DROP EXTENSION odbc_fdw;` が成功すること
- [ ] **接続スモーク検証（任意）**: CI ランナーにインストール可能な無料 ODBC ドライバ（例: SQLite ODBC 等）で `CREATE SERVER` → `FOREIGN TABLE` → `SELECT` が通ること
- [ ] **ライセンス表記検証**: PostgreSQL License テキスト（2011 PGDG / 2016 CARTO）が配布物に保持されていること

---

## 5. 未確定事項とオーナー判断点

1. **フォークの位置づけ（`defer 1` の扱い）**: `CartoDB/odbc_fdw` がアーカイブ済みのため、自前フォーク `ShutenOishi/odbc_fdw` を「保守・後継リポジトリ」として扱うか、あるいは「上流連絡不要（アーカイブ済みクローズ）」として `defer` を完了扱いするか。
2. **CI 設置先の選択**: `ShutenOishi/odbc_fdw` リポジトリ本体へ `.github/workflows/windows-x64.yml` を追加するか、既存の `pgextwin/build` 側のビルド基盤でリリース維持するか。
3. **ODBC 実接続テストの範囲**: `CREATE EXTENSION` スモークのみに留めるか、実 ODBC ドライバを使ったクエリテストまで CI に含めるか。
4. **既存 `odbc_fdw.vcxproj`（`v140`）の扱い**: 手を触れずに直接 `cl.exe` ビルドで再現性を取るか、フォーク側で `v143` へ更新するか。

---

## 6. 参考：後継フォーク案内文の英文草案（`sent: false` / `approved: false`）

自前フォークを公式に案内する場合のみ使用する草案です（現時点では未承認・未送信）。

```markdown
Note: Upstream `CartoDB/odbc_fdw` is archived (read-only). This fork (`ShutenOishi/odbc_fdw`) tracks `CartoDB/odbc_fdw` solely to verify and document Windows x64 builds (PostgreSQL 15–19) for the unofficial **pgextwin** catalog. It links against the standard Windows ODBC Driver Manager (`odbc32.lib`); users still need an appropriate Windows x64 ODBC driver for their target database. Upstream PostgreSQL License terms are preserved verbatim.
```
