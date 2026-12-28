# グループ A 先行 3 件（`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity`）現状照合・推奨案・英文草案

- **オーナー決定（2026-12-28 21:19 JST）**:
  - `hold 48 件` を 4 グループへ分類：**A 技術・製品判断 `8 件` ／ B 構成部品条件 `26 件` ／ C ライセンス許可 `12 件` ／ D スコープ外 `2 件`**（計 `48 件`）。
  - グループ A は推奨案で **`pg_stat_kcache`・`pg_uuidv7`・`pg_similarity` の先行 3 件**から着手。
  - 判断待ちの残りグループ A 案件は順次オーナー確認、`watch` の `file_textarray_fdw` 催促は年明けまで待機、`defer` の `odbc_fdw` はフォーク候補と自前フォーク可否を検討。
- **非公開管理**: 本書では先行 3 件以外の `hold 48` 個別名・個別内容を新たに出しません（上記グループ件数のみ記載）。
- **厳守事項**: 英文は**起草のみ**で、実送信・実投稿・公開・マージ・署名は一切行っていません。

---

## 1. 動く分子の整理（着手した場合の進捗変化）

| 指標 | 現在の状態 | 本入力（ドラフト PR）完了後 | オーナー承認＋実送信後に動く指標 |
| --- | --- | --- | --- |
| グループ A 先行 3 件の現状照合・推奨案・英文草案入力 | `0/3 件` | **`3/3 件`** | — |
| `hold 48` グループ A（`8 件`）の内訳 | 先行着手 `3 件`・順次確認待ち `3 件`・その他 `2 件`（個別非開示） | 変更なし（実送信・承認前のため） | 承認後に先行 3 件が上流連絡の承認済み・送信対象へ移行（`hold 48` → 最大 `45` へ減算見込み） |
| 上流連絡の実送信（全体 `79 件`） | 承認待ち | **変更なし（実送信 `0 件`）** | 承認・送信完了した件数分だけ実送信分子が `+1`〜`+3` |

---

## 2. 先行 3 件の現状照合と推奨案サマリー

| # | 拡張 / リポジトリ | 最新リリース / 更新 | ライセンス（実測） | 既存スレッド（`windows` / `pgextwin`） | `not-included.json` | 推奨案 | 次に必要な判断 / 入力 |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | **`pg_stat_kcache`**<br>`powa-team/pg_stat_kcache` | `REL2_3_2`（`2026-06-20`） | PostgreSQL License（`LICENSE` 本文確認、API は `NOASSERTION`） | `windows`: `0 件` / `pgextwin`: `0 件`（`hasIssues: true`, `hasDiscussions: false`, open Issues `3 件`） | 未掲載 | **新規 Issue 草案**で Windows サポート・移植方針・依存（OS 統計取得）を確認 | ① 新規 Issue 起票の可否承認、② Windows ビルド検証の優先順位確認 |
| 2 | **`pg_uuidv7`**<br>`fboulnois/pg_uuidv7` | `v1.8.0`（`2026-11-24`） | `MPL-2.0` | **open PR `#23`（`Added Windows DLL support`）**、closed `#46` / `#45`、`pgextwin`: `0 件`（`hasDiscussions: false`） | 掲載あり（2026-12-21：ソース配布のみで Windows 配布物未検証、PG 18 組み込み `uuidv7()` は全体の代替とは限らない） | 新規 Issue は立てず、**既存 open PR `#23` への確認コメント草案**で Windows DLL 対応方針と今後の方針を確認 | ① PR `#23` 返信の可否承認、② `MPL-2.0` 配布条件の受入方針、③ PG 18 以降での収録位置づけ判断 |
| 3 | **`pg_similarity`**<br>`eulerto/pg_similarity` | `pg_similarity_1_0`（`2018-03-27`）※`pushed_at: 2026-11-23` | `BSD-3-Clause` | **open Issue `#35`（`Trying to get pg_similarity extension on windows`）**、closed `#10`（`Native MSVC build support`）、`pgextwin`: `0 件`（`hasDiscussions: false`） | 掲載あり（2026-12-21：タグ `1.0` は PG 19 ヘッダーでコンパイル不可、未タグ HEAD でも回帰 5 件中 1 件失敗） | 新規 Issue は立てず、**既存 open Issue `#35` への状況共有コメント草案**で新タグ計画と PG 19 / 回帰修正状況を確認 | ① Issue `#35` 返信の可否承認、② 未タグ HEAD は採用せず新タグ待ちにする方針の確認 |

---

## 3. 各件の英文草案（起草のみ・未送信）

### 3.1 `powa-team/pg_stat_kcache` — 新規 Issue 草案

- **投稿先候補**: https://github.com/powa-team/pg_stat_kcache/issues
- **状態**: 起草のみ（未承認・未送信）

#### 件名草案

```text
[Question] Windows x64 build feasibility / upstream stance for pg_stat_kcache
```

#### 本文草案

```markdown
Hello `pg_stat_kcache` maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL 15–19 extensions. We already list `powa-team/powa-archivist` and `powa-team/pg_qualstats` and would like to understand whether `pg_stat_kcache` can reasonably be supported on Windows.

Could you share your current stance on Windows x64 support (or any known platform-specific dependencies / blockers such as OS resource usage APIs)?

This is just an informational check—there is no expectation for you to take on Windows maintenance or testing. If Windows support is intentionally out of scope, we will record that clearly in our catalog notes.

Thank you for maintaining `pg_stat_kcache`!
```

---

### 3.2 `fboulnois/pg_uuidv7` — 既存 open PR `#23` 返信コメント草案

- **投稿先候補**: https://github.com/fboulnois/pg_uuidv7/pull/23
- **状態**: 起草のみ（未承認・未送信）

#### 本文草案

```markdown
Hello, thank you for maintaining `pg_uuidv7` and for working on Windows DLL support here.

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs Windows x64 builds of PostgreSQL 15–19 extensions. We currently list `pg_uuidv7` as not yet included because no verified Windows deliverables for our target majors were confirmed at the time of our last review (`v1.8.0` provides source distributions).

Is there any update on whether Windows DLL support (or MSVC build files) is still planned upstream? Sharing your preference will help us decide whether to track an upcoming release or keep our catalog note as-is.

No action or ongoing Windows maintenance is expected from you—thank you for your time!
```

---

### 3.3 `eulerto/pg_similarity` — 既存 open Issue `#35` 返信コメント草案

- **投稿先候補**: https://github.com/eulerto/pg_similarity/issues/35
- **状態**: 起草のみ（未承認・未送信）

#### 本文草案

```markdown
Hello, thank you for maintaining `pg_similarity`.

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project cataloging Windows x64 builds for PostgreSQL 15–19. In our last review (2026-12-21), we noted that tag `pg_similarity_1_0` did not compile against PostgreSQL 19 headers, while an untagged revision built but had 1 of 5 upstream regression tests failing, so we kept it listed as not yet included.

Do you have plans to tag a new release incorporating recent commits (or PostgreSQL 19 / Windows fixes)? Knowing whether a new tagged release is planned will help us keep our catalog notes accurate.

There is no expectation for upstream to maintain Windows builds—thank you for your work on this extension!
```

---

## 4. `hold 48` グループ件数確認（個別非開示）

- グループ A（技術・製品判断）: `8 件`（本書の先行 3 件を含む）
- グループ B（構成部品条件）: `26 件`（件数のみ・個別非開示）
- グループ C（ライセンス許可）: `12 件`（件数のみ・個別非開示）
- グループ D（スコープ外）: `2 件`（件数のみ・個別非開示）
- 合計: `8 + 26 + 12 + 2 = 48 件`
