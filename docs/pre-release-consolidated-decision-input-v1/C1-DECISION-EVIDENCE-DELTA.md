# グループC1 正式収録判断用 Evidence Delta 直接入力

- 対象: **グループ C1 3件（`pg_jieba`・`pg_tokenizer`・`zhparser`）**
- 対象基準: `#1889`（HEAD `47f1f1ce76094223921249d1d9b96a09872d09e4`）／`#1895`（HEAD `370d7986fbbdab83d2cf9e26deeda5edd76f0e99`）
- 今回の進捗: **C1 evidence delta `0/1 → 1/1`**（+1件、新規分母・新規ゲート・新規未完了項目の追加なし）
- 親分子・既存正式分子（不変）: **グループC1候補 `0/3`**（判断 **`0/3`**）、グループB候補 `14/26`・グループB4 `0/5`・`pg_statsinfo` `0/1`・上流連絡 承認 `24/79`／実送信 `24/79`

## 1. C1 3件の実証拠確定マトリクス

| 拡張 | probe 成功（Windows 実測 Run 緑） | 機能保証実測（Run 緑＋receipt 検収） | 中央接続 ready（staging ドラフト PR＋静的テスト PASS）※図では完了済み非表示 | 正式収録判断 | 残論点・判断材料 |
|---|---|---|---|---|---|
| **`pg_jieba`** (`2.0.1`, BSD-3-Clause) | **PASS（PG15–19 全5枠）**<br>PG15 `52336549909` / PG16 `52337383733` / PG17 `52338113759` / PG18 `52316716307` / PG19 `52338420411`（`#1780`・`#1792`） | **PASS（検収済み）**<br>`#1880` Run `52416175467`（artifact `18099364830`）＋`#1892` Run `52424621310` / `52427035054`（artifact `18105845585`, `centralInstall=8`, `centralZipMembers=14`, 静的参照5件） | **READY（実測裏付けあり）**<br>`#1877`（HEAD `841a928b...`）＋`#1892`（HEAD `1c916e7a...`） | **判断待ち（`0/3` 内数）** | 同梱辞書5ファイルの学習コーパス由来・NOTICE 最終承認、PG15–19 採用範囲 |
| **`pg_tokenizer`** (`0.1.1`, Apache-2.0) | **PASS（PG15–18 全4枠）／PG19 現状不可**<br>PG15–18 マトリクス `#1781` Run `52327763873`（HEAD `2cba8f3f...`）・PG18 単枠 `52318186039`。`gemma2b` / `wiki_tocken` 除外済み。**PG19 は上流 `pgrx =0.16.1` 固定で現状ビルド不可** | **PASS（検収済み）**<br>`#1882` Run `52416187266`（artifact `18100058862`, 9 assertions / 3 scenarios）＋`#1890` Run `52424611795`（artifact `18105216490`, 静的参照2件, `excludedModels=[gemma2b, wiki_tocken]`, `fullTransitiveNoticeClosure=false`） | **READY（候補契約＋静的ライセンス参照検証済み）**<br>`#1878`（HEAD `eea8dcdf...`）＋`#1882`（HEAD `6ddcbc8d...`）＋`#1890`（HEAD `50fbc88a...`）※`centralCandidatePackageMeasured=null` | **判断待ち（`0/3` 内数）** | **PG19 非対応注記（上流 `pgrx =0.16.1` 固定）**、`gemma2b`/`wiki_tocken` 除外維持、推移的依存 NOTICE 閉包（`fullTransitiveNoticeClosure=false`） |
| **`zhparser`** (`2.3`, PostgreSQL + SCWS `1.2.3` static) | **PASS（PG15–19 全5枠）**<br>PG15 `52335680827` / PG16 `52336542555` / PG17 `52337376566` / PG18 `52310653249` / PG19 `52338106660`（`#1782`・`#1791`） | **PASS（検収済み）**<br>`#1881` Run `52420854177`（artifact `18103420013`）＋`#1891` Run `52424616553` / `52427030368`（artifact `18105103846`, `centralInstall=13`, `centralZipMembers=17`, 静的参照3件） | **READY（実測裏付けあり）**<br>`#1877`（HEAD `841a928b...`）＋`#1891`（HEAD `84122ddb...`） | **判断待ち（`0/3` 内数）** | SCWS 辞書 `dict.utf8.xdb` 個別ライセンス/データ NOTICE 最終承認、PG15–19 採用範囲 |

- 集計（C1 3件）: **probe 成功 `3/3`**・**機能保証実測 `3/3`**・**中央接続 ready `3/3`**（完了済みのため残工程図では非表示・証拠記録のみ）・**正式収録判断 `0/3`**

## 2. 既存 `#1889`・`OWNER-DECISION-SUMMARY.md` との照合訂正点

1. **後続の静的 K4 / 中央パッケージ実測 Run と全 PG 枠 Run 番号の追補**: 既存 `#1889` 本文・`OWNER-DECISION-SUMMARY.md` では `#1880` / `#1882` / `#1881` の初回機能保証 Run までしか記載されていませんでしたが、今回 `#1892`（Run `52424621310` / `52427035054`）・`#1890`（Run `52424611795`）・`#1891`（Run `52424616553` / `52427030368`）の検証済み receipt（`#1895` 収録）と、`pg_jieba` / `zhparser` の PG15–19 全5枠・`pg_tokenizer` の PG15–18 実 Run 番号をすべて裏付けて記録しました。
2. **`pg_tokenizer` の未確認/未提供項目の厳密化**: `OWNER-DECISION-SUMMARY.md` の D2 では C1 3件を「技術未完は 0 件」と簡潔にまとめていましたが、`#1895` 実証拠のとおり `pg_tokenizer` は `centralCandidatePackageMeasured=null`・`fullTransitiveNoticeClosure=false` であり、さらに上流 `pgrx =0.16.1` 固定により **PG19 現状不可** であることを正式収録判断材料として明記しました。

## 3. 安全ガード

- 候補確認・判断入力のみ（`candidateOnly: true`, `formalDecisionsMade: false`, `noNewDenominatorsOrGates: true`, `noDuplicateDotLaneWork: true`, `noDispatchExecuted: true`）。
- 正式収録・公開・署名・マージ・上流送信・`workflow_dispatch` 実行は一切行っていません。
