# 上流連絡 defer 1件＋watch 6件 オーナー承認提示・英文最終清書一覧（v2）

- **状態**: 承認提示準備完了（**defer 1/1・watch 6/6、合計 7/7 件** / **上流承認 0/79・実送信 0/79 維持**）
- **保留 48 件の扱い**: 全体 79 件の内訳として件数のみ計上（内容非公開）。
- **原則**: 本一覧の 7 件はいずれも **デフォルト未送信（`doNotSendByDefault: true`）** です。各カードの条件成立とオーナーの明示承認がない限り送信・投稿しないでください。

---

## 01. [defer 1/1] `CONTRIBUTION-04` — `CartoDB/odbc_fdw`（`odbc_fdw` `0.5.2.3`, PostgreSQL 15-19）

- **区分**: 貢献・報告型（`DO_NOT_SEND_ARCHIVED_READ_ONLY`）
- **ライブ実測**: `CartoDB/odbc_fdw` は `archived: true` 継続 / ライブ署名済みフィードに `odbc_fdw` `0.5.2.3`（PG 15-19）収録済み
- **オーナー承認判断メモ**: 既定は送信しません。アーカイブ解除または公式後継リポジトリが確定し、オーナーが明示承認した場合のみ `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`・`{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}` を置換して使用します。
- **宛先**: `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`
- **件名**: `[Info] Unofficial Windows x64 builds & compatibility notes for odbc_fdw (PostgreSQL 15-19)`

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

---

## 02. [watch 1/6・公開プール] `PUBLIC-WATCH-01` — `EnterpriseDB/sslutils#25`（`sslutils`）

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_THREAD` / 正本プール `PERMISSION-05/34/43/45`）
- **ライブ実測**: Issue `#25` `open`（最終更新 `2026-12-22T05:43:32Z`・コメント 1件）/ ライブフィード未収録・`site/data/not-included.json` 保留中
- **オーナー承認判断メモ**: 新規 Issue 禁止・既定監視継続。オーナーが既存 `#25` への丁寧な再確認を承認した場合のみ使用します。
- **宛先**: `https://github.com/EnterpriseDB/sslutils/issues/25`
- **件名**: `Follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header)`

```markdown
Hi @edbjunwang,

Thank you again for looking into this and checking with the team.

Following up gently to see whether there has been any update regarding the license notice in `sslutils.c` versus the root `LICENSE` file (PostgreSQL License), and whether third-party redistribution of compiled Windows binaries is permitted.

There is no rush—we continue to keep `sslutils` on hold (not included in our Windows catalog) until we have clear confirmation from your team. Please let us know if any additional context from our side would be helpful.

Best regards,
pgextwin maintainer
```

---

## 03. [watch 2/6・公開プール] `PUBLIC-WATCH-02` — `adunstan/file_text_array_fdw#6`（`file_textarray_fdw`）

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_THREAD` / 正本プール `PERMISSION-05/34/43/45`）
- **ライブ実測**: Issue `#6` `open`（最終更新 `2026-11-19T07:39:14Z`・コメント 0件）/ ライブフィード未収録・`site/data/not-included.json` 保留中
- **オーナー承認判断メモ**: 新規 Issue 禁止・既定監視継続。ルート `LICENSE` ファイル追加の最小 PR 提案をオーナーが承認した場合のみ既存 `#6` へ返信します。
- **宛先**: `https://github.com/adunstan/file_text_array_fdw/issues/6`
- **件名**: `Follow-up on Issue #6: Adding a root PostgreSQL License LICENSE file for file_textarray_fdw (PR offer)`

```markdown
Hi Andrew,

Following up gently on Issue #6.

We continue to keep `file_textarray_fdw` (`adunstan/file_text_array_fdw`) on hold for unofficial Windows x64 binary packaging solely because there is no root `LICENSE` file matching the `"license": "postgresql"` declaration in `META.json`.

If it would save you time, I would be happy to open a minimal pull request adding only a standard PostgreSQL License `LICENSE` file at the repository root (with no code changes) for your review. Please let me know if a PR would be helpful, or if you prefer to handle this directly whenever convenient.

Thank you again for maintaining `file_textarray_fdw`.

Best regards,
pgextwin maintainer
```

---

## 04. [watch 3/6・公開プール] `PUBLIC-WATCH-03` — `pgroonga/pgroonga#1078`（`pgroonga`）

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_THREAD` / 正本プール `PERMISSION-05/34/43/45`）
- **ライブ実測**: Issue `#1078` `open`（最終更新 `2026-12-13T11:09:24Z`・コメント 2件）/ ライブフィード未収録・`site/data/not-included.json` 保留中
- **オーナー承認判断メモ**: 新規 Issue 禁止・既定監視継続。次版リリース公開＋3項目検証完了後にオーナー承認を得てから `{{PGROONGA_NEXT_VERSION}}` を置換して既存 `#1078` へ返信します。
- **宛先**: `https://github.com/pgroonga/pgroonga/issues/1078`
- **件名**: `Post-release verification on Issue #1078: PGroonga {{PGROONGA_NEXT_VERSION}} Windows zip third-party licenses & bundled Groonga version`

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

---

## 05. [watch 4/6・公開プール] `PUBLIC-WATCH-04` — `theory/pg-semver#82`（`semver`）

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_THREAD` / 正本プール `PERMISSION-05/34/43/45`）
- **ライブ実測**: PR `#82` `open`（最終更新 `2026-12-13T17:24:43Z`・コメント 1件）/ ライブフィード未収録・`site/data/not-included.json` 保留中
- **オーナー承認判断メモ**: 新規スレッド禁止・既定監視継続。オーナーが既存 PR `#82` への方向性確認を承認した場合のみ使用します。
- **宛先**: `https://github.com/theory/pg-semver/pull/82`
- **件名**: `Packaging watch check-in on PR #82: semver2 on-disk format direction vs. v0.43.0 baseline`

```markdown
Hi @theory,

We maintain `pgextwin`, an unofficial Windows x64 catalog for PostgreSQL extensions, and we are currently keeping `semver` (`theory/pg-semver`, baseline `v0.43.0`) on hold while tracking upstream Windows compatibility and PR #82.

Before deciding our packaging baseline, we wanted to check in briefly on PR #82 (`semver2` on-disk format): is `v0.43.0` (the existing `v1` storage layout) expected to remain the stable baseline for the foreseeable future, or is a storage-format revision planned for an upcoming release?

There is no rush at all—we simply want to stay aligned with upstream's direction and avoid any on-disk compatibility surprises for Windows users.

Thank you for maintaining `pg-semver`.

Best regards,
pgextwin maintainer
```

---

## 06. [watch 5/6・非公開] `PERMISSION-20` — `PRIVATE_MASTER_MASKED`

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_CONTACT`・私的マスタ管理対象）
- **オーナー承認判断メモ**: 公開側での実名推測禁止・新規連絡禁止。オーナーが私的マスタで対象と既存スレッドを照合・明示承認した場合のみ、5件のプレースホルダを置換して既存スレッドへ返信します。
- **宛先**: `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **件名**: `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all—please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

---

## 07. [watch 6/6・非公開] `PERMISSION-24` — `PRIVATE_MASTER_MASKED`

- **区分**: 許可取得型（`WATCH_ONLY_NO_NEW_CONTACT`・私的マスタ管理対象）
- **オーナー承認判断メモ**: 公開側での実名推測禁止・新規連絡禁止。オーナーが私的マスタで対象と既存スレッドを照合・明示承認した場合のみ、5件のプレースホルダを置換して既存スレッドへ返信します。
- **宛先**: `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **件名**: `Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all—please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```
