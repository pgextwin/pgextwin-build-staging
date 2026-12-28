# 上流連絡 defer 1 件＋watch 6 件 送信前最終文面 直接入力パック（7/7・ドラフト）

- **対象**: 上流連絡 `defer 1 件`（`CONTRIBUTION-04`）＋`watch 6 件`（公開 4 件 `PUBLIC-WATCH-01..04`・非公開 2 件 `PERMISSION-20`, `PERMISSION-24`）、計 **7/7 件**
- **ステータス**: ドラフト／送信前最終文面（**実送信なし・未公開・未正式収録・未署名・未マージ**、全 7 件 `doNotSendByDefault: true`）
- **照合元**: `staging PR #1723`（HEAD `a2dab7af21c972494ac0481ec25f2d6c2497976f`）、`staging PR #1821`、および **2026-12-29 03:58 JST** 時点の公開 5 件ライブ照合結果

## 1. 全 7 件サマリー

| # | 区分 | ID | 対象 | 送信先 | 送信可否（既定） | 要置換プレースホルダ |
|---:|---|---|---|---|---|---:|
| 1 | `defer` | `CONTRIBUTION-04` | `CartoDB/odbc_fdw` | `NONE_ARCHIVED_READ_ONLY` | `DO_NOT_SEND_ARCHIVED_READ_ONLY` | 2 |
| 2 | `watch_public_pool` | `PUBLIC-WATCH-01` | `EnterpriseDB/sslutils` | `GitHub Existing Open Issue` | `WATCH_ONLY_NO_NEW_THREAD` | 0 |
| 3 | `watch_public_pool` | `PUBLIC-WATCH-02` | `adunstan/file_text_array_fdw` | `GitHub Existing Open Issue` | `WATCH_ONLY_NO_NEW_THREAD` | 0 |
| 4 | `watch_public_pool` | `PUBLIC-WATCH-03` | `pgroonga/pgroonga` | `GitHub Existing Open Issue` | `WATCH_ONLY_NO_NEW_THREAD` | 1 |
| 5 | `watch_public_pool` | `PUBLIC-WATCH-04` | `theory/pg-semver` | `GitHub Existing Open Pull Request` | `WATCH_ONLY_NO_NEW_THREAD` | 0 |
| 6 | `watch_non_public` | `PERMISSION-20` | `PRIVATE_MASTER_MASKED` | `existing_thread_only` | `WATCH_ONLY_NO_NEW_CONTACT` | 5 |
| 7 | `watch_non_public` | `PERMISSION-24` | `PRIVATE_MASTER_MASKED` | `existing_thread_only` | `WATCH_ONLY_NO_NEW_CONTACT` | 5 |

## 2. 送信前最終文面（そのまま貼付可能・EN 確定文＋送信先・リンク・運用ガイド）

### 1. `CONTRIBUTION-04` — `CartoDB/odbc_fdw`（`odbc_fdw`）
- **区分**: `defer` / **既定判定**: `DO_NOT_SEND_ARCHIVED_READ_ONLY`（`doNotSendByDefault: true`）
- **送信先**: `NONE_ARCHIVED_READ_ONLY` — `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`
- **ライブ照合（2026-12-29 03:58 JST）**: CartoDB/odbc_fdw archived=true (read-only), pushed_at=2026-01-05T11:04:30Z
- **オーナー確認・運用ガイド**: CartoDB/odbc_fdw は 2026-12-28 時点も archived=true（読み取り専用）のため既定は送信しません。アーカイブ解除または公式後継リポジトリが確定し、オーナーが明示承認した場合のみ、2件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`, `{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}`
- **関連リンク**: https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Info] Unofficial Windows x64 builds & compatibility notes for odbc_fdw (PostgreSQL 15-19)`

**本文（EN・貼付用）**:
```markdown
Hello odbc_fdw maintainers,

Thank you for maintaining `odbc_fdw` (`CartoDB/odbc_fdw`). This is a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project publishes unofficial Windows x64 binaries, build recipes, signed catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including unofficial Windows x64 builds of `odbc_fdw` (`0.5.2.3`, PostgreSQL 15-19) and compatibility verification notes.

- **Catalog & CLI**: https://pgextwin.github.io/catalog/ (https://github.com/pgextwin/catalog)
- **Build recipes & Windows x64 binaries**: https://github.com/pgextwin/build
- **Upstream project**: {{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}

This is strictly an informational notice—no action or Windows support is requested from your side, and issues specific to these unofficial Windows builds are handled on the pgextwin repositories. If you have any feedback, prefer specific wording or attribution, or would like us to note any Windows-specific caveats for `odbc_fdw`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that promptly.

Best regards,
pgextwin maintainer
```

### 2. `PUBLIC-WATCH-01` — `EnterpriseDB/sslutils`（`sslutils`）
- **区分**: `watch_public_pool` / **既定判定**: `WATCH_ONLY_NO_NEW_THREAD`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Issue` — `https://github.com/EnterpriseDB/sslutils/issues/25`
- **ライブ照合（2026-12-29 03:58 JST）**: EnterpriseDB/sslutils#25 OPEN, comments=1, updatedAt=2026-12-22T05:43:32Z
- **オーナー確認・運用ガイド**: 既存 Issue #25 は open（最終更新 2026-12-22・コメント 1件）で、sslutils はライブ非収録（保留中）です。新規 Issue は立てず、既定は監視継続。オーナーが既存 #25 への丁寧な再確認を承認した場合のみ使用してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/EnterpriseDB/sslutils/issues/25, https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header)`

**本文（EN・貼付用）**:
```markdown
Hi @edbjunwang,

Thank you again for looking into this and checking with the team.

Following up gently to see whether there has been any update regarding the license notice in `sslutils.c` versus the root `LICENSE` file (PostgreSQL License), and whether third-party redistribution of compiled Windows binaries is permitted.

There is no rush—we continue to keep `sslutils` on hold (not included in our Windows catalog) until we have clear confirmation from your team. Please let us know if any additional context from our side would be helpful.

Best regards,
pgextwin maintainer
```

### 3. `PUBLIC-WATCH-02` — `adunstan/file_text_array_fdw`（`file_textarray_fdw`）
- **区分**: `watch_public_pool` / **既定判定**: `WATCH_ONLY_NO_NEW_THREAD`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Issue` — `https://github.com/adunstan/file_text_array_fdw/issues/6`
- **ライブ照合（2026-12-29 03:58 JST）**: adunstan/file_text_array_fdw#6 OPEN, comments=0, updatedAt=2026-11-19T07:39:14Z
- **オーナー確認・運用ガイド**: 既存 Issue #6 は open（最終更新 2026-11-19・コメント 0件）で、file_textarray_fdw はルート LICENSE ファイル待ちのため非収録（保留中）です。新規 Issue 禁止・既定監視継続。オーナー承認時のみ既存 #6 へ返信してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/adunstan/file_text_array_fdw/issues/6, https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on Issue #6: Adding a root PostgreSQL License LICENSE file for file_textarray_fdw (PR offer)`

**本文（EN・貼付用）**:
```markdown
Hi Andrew,

Following up gently on Issue #6.

We continue to keep `file_textarray_fdw` (`adunstan/file_text_array_fdw`) on hold for unofficial Windows x64 binary packaging solely because there is no root `LICENSE` file matching the `"license": "postgresql"` declaration in `META.json`.

If it would save you time, I would be happy to open a minimal pull request adding only a standard PostgreSQL License `LICENSE` file at the repository root (with no code changes) for your review. Please let me know if a PR would be helpful, or if you prefer to handle this directly whenever convenient.

Thank you again for maintaining `file_textarray_fdw`.

Best regards,
pgextwin maintainer
```

### 4. `PUBLIC-WATCH-03` — `pgroonga/pgroonga`（`pgroonga`）
- **区分**: `watch_public_pool` / **既定判定**: `WATCH_ONLY_NO_NEW_THREAD`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Issue` — `https://github.com/pgroonga/pgroonga/issues/1078`
- **ライブ照合（2026-12-29 03:58 JST）**: pgroonga/pgroonga#1078 OPEN, comments=2, updatedAt=2026-12-13T11:09:24Z
- **オーナー確認・運用ガイド**: 既存 Issue #1078 は open（最終更新 2026-12-13・コメント 2件）で、pgroonga はライブ非収録（保留中）です。次版リリース公開および3項目（xxHash LICENSE / mruby LEGAL・mrbgems / 同梱 Groonga 版）の実測確認完了後にオーナー承認を得てから、{{PGROONGA_NEXT_VERSION}} を置換して既存 #1078 へ返信してください。
- **要置換プレースホルダ**: `{{PGROONGA_NEXT_VERSION}}`
- **関連リンク**: https://github.com/pgroonga/pgroonga/issues/1078, https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Post-release verification on Issue #1078: PGroonga {{PGROONGA_NEXT_VERSION}} Windows zip third-party licenses & bundled Groonga version`

**本文（EN・貼付用）**:
```markdown
Hi @abetomo,

Thank you for releasing PGroonga {{PGROONGA_NEXT_VERSION}} and addressing the Windows zip third-party license packaging.

We verified the official Windows release archive (`pgroonga-{{PGROONGA_NEXT_VERSION}}-postgresql-*-x64.zip`) and confirmed:
- The xxHash `LICENSE` file is included.
- The mruby `LEGAL` file and bundled mrbgems (`mruby-file-stat`) license notices are present.
- The exact bundled Groonga version is deterministically identifiable for this release.

Thank you again for your responsiveness and for maintaining PGroonga.

Best regards,
pgextwin maintainer
```

### 5. `PUBLIC-WATCH-04` — `theory/pg-semver`（`semver`）
- **区分**: `watch_public_pool` / **既定判定**: `WATCH_ONLY_NO_NEW_THREAD`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Pull Request` — `https://github.com/theory/pg-semver/pull/82`
- **ライブ照合（2026-12-29 03:58 JST）**: theory/pg-semver#82 OPEN, comments=1, updatedAt=2026-12-13T17:24:43Z
- **オーナー確認・運用ガイド**: 既存 PR #82 は open（最終更新 2026-12-13・コメント 1件）で、semver はライブ非収録（保留中）です。新規スレッド禁止・既定監視継続。オーナーが既存 PR #82 への方向性確認を承認した場合のみ使用してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/theory/pg-semver/pull/82, https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Packaging watch check-in on PR #82: semver2 on-disk format direction vs. v0.43.0 baseline`

**本文（EN・貼付用）**:
```markdown
Hi @theory,

We maintain `pgextwin`, an unofficial Windows x64 catalog for PostgreSQL extensions, and we are currently keeping `semver` (`theory/pg-semver`, baseline `v0.43.0`) on hold while tracking upstream Windows compatibility and PR #82.

Before deciding our packaging baseline, we wanted to check in briefly on PR #82 (`semver2` on-disk format): is `v0.43.0` (the existing `v1` storage layout) expected to remain the stable baseline for the foreseeable future, or is a storage-format revision planned for an upcoming release?

There is no rush at all—we simply want to stay aligned with upstream's direction and avoid any on-disk compatibility surprises for Windows users.

Thank you for maintaining `pg-semver`.

Best regards,
pgextwin maintainer
```

### 6. `PERMISSION-20` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **区分**: `watch_non_public` / **既定判定**: `WATCH_ONLY_NO_NEW_CONTACT`（`doNotSendByDefault: true`）
- **送信先**: `existing_thread_only` — `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **ライブ照合（2026-12-29 03:58 JST）**: 私的マスタ管理対象（公開リポジトリ上では非公開・実名推測禁止）
- **オーナー確認・運用ガイド**: 私的マスタ管理対象の非公開 watch 案件です（公開側での実名推測禁止）。新規連絡・新規スレッド起票は禁止とし、オーナーが私的マスタで対象と既存スレッドを照合・明示承認した場合のみ、5件のプレースホルダを置換して既存スレッドへ返信してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{UPSTREAM_TOPIC_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all—please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 7. `PERMISSION-24` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **区分**: `watch_non_public` / **既定判定**: `WATCH_ONLY_NO_NEW_CONTACT`（`doNotSendByDefault: true`）
- **送信先**: `existing_thread_only` — `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **ライブ照合（2026-12-29 03:58 JST）**: 私的マスタ管理対象（公開リポジトリ上では非公開・実名推測禁止）
- **オーナー確認・運用ガイド**: 私的マスタ管理対象の非公開 watch 案件です（公開側での実名推測禁止）。新規連絡・新規スレッド起票は禁止とし、オーナーが私的マスタで対象と既存スレッドを照合・明示承認した場合のみ、5件のプレースホルダを置換して既存スレッドへ返信してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{UPSTREAM_TOPIC_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all—please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

## 3. 未検証事項・送信前前提条件一覧

1. CONTRIBUTION-04（CartoDB/odbc_fdw）: 2026-12-29 03:58 JST 時点でも archived=true（読み取り専用）のため送信不可。アーカイブ解除または公式後継リポジトリ URL（2 プレースホルダ）の確定は未検証。
2. PUBLIC-WATCH-03（pgroonga/pgroonga#1078）: PGroonga 次版（{{PGROONGA_NEXT_VERSION}}）の正式リリース公開および Windows zip 内 3 項目（xxHash LICENSE / mruby LEGAL・mrbgems / 同梱 Groonga 版）の実測確認は未完了（完了前送信不可）。
3. PUBLIC-WATCH-01 / 02 / 04（sslutils#25・file_text_array_fdw#6・pg-semver#82）: 2026-12-29 03:58 JST 時点でいずれも OPEN のまま新規変化なしを確認済みだが、既定は監視継続（新規スレッド起票禁止）。実送信直前の再確認とオーナーの明示承認が必要。
4. PERMISSION-20 / PERMISSION-24（非公開 watch 2 件）: 私的マスタ管理対象のため公開リポジトリ側では対象プロジェクト名・既存スレッド URL・PG 範囲・トピック概要（各 5 プレースホルダ）を未確認（推測禁止）。オーナーが私的マスタで照合・置換してから使用する必要がある。
5. 送信アカウントおよび実送信の最終承認: 全 7 件について既定は doNotSendByDefault=true であり、オーナーによる明示的な送信承認が確定するまで実送信は行わない。

## 4. 送信前チェックリスト（全 7 件共通）

- [ ] 送信対象 1 件ごとにオーナーの明示的な送信承認が取得されていることを確認する（既定は全 7 件とも送信しない）
- [ ] 送信直前に対象スレッドの最新状態（OPEN 維持・新規コメントの有無）を再確認し、新規スレッドを誤起票しないことを確認する
- [ ] プレースホルダ付き案件（CONTRIBUTION-04: 2 件、PUBLIC-WATCH-03: 1 件、PERMISSION-20 / 24: 各 5 件）は未置換の `{{...}}` がゼロであることを確認する
- [ ] PUBLIC-WATCH-03 は次版リリース公開および Windows zip 内 3 項目（xxHash LICENSE / mruby LEGAL・mrbgems / 同梱 Groonga 版）の実測完了後にのみ送信する
- [ ] CONTRIBUTION-04 は archived=true のままでは送信せず、アーカイブ解除または公式後継リポジトリ確定後にのみ使用する
- [ ] 本文に内部エージェント名・非公開リポジトリ情報・期限や長期保守保証の断定が含まれないことを確認する
