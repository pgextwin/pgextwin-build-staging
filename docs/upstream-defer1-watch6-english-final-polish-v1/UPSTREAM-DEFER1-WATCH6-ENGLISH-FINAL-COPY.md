# 上流連絡 defer 1件＋watch 6件 英文最終清書（条件成立時専用・デフォルト未送信）

**ステータス: 英文最終清書・点検完了（`0/7 → 7/7`［defer 1件・watch 6件］・上流承認 `0/79`・実送信 `0/79` 維持）**
※いずれの文面も**現時点では送信しません**。各件に記載の「使用条件」が成立し、別途オーナーの明示承認を得た場合にのみ使用してください（`#1666` ready 24件とは完全非重複）。

---

## [Defer 1/1] `CONTRIBUTION-04` — `CartoDB/odbc_fdw` (`odbc_fdw`)

- **正本ステータス**: `defer` / `DO_NOT_SEND_ARCHIVED_READ_ONLY`（`#1418`・`#845`）
- **使用条件**: `CartoDB/odbc_fdw` がアーカイブ解除されるか、公式後継リポジトリが明示された場合のみ（アーカイブ中は送信禁止）
- **宛先**: `{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}`（現在は `NONE_ARCHIVED_READ_ONLY`）
- **`cb69dec7` 照合**: SQL 拡張名 `odbc_fdw` / 収録範囲 `PostgreSQL 15-19`

### Subject / Title (Conditional Standby)

```text
[Info] Unofficial Windows x64 builds & compatibility notes for odbc_fdw (PostgreSQL 15-19)
```

### Body (Conditional Standby)

```markdown
Hello odbc_fdw maintainers,

Thank you for maintaining `odbc_fdw` (`CartoDB/odbc_fdw`). I am sharing a brief informational note to let you know that the [pgextwin](https://pgextwin.github.io/catalog/) project (https://github.com/pgextwin/catalog) publishes unofficial Windows x64 binaries, catalog metadata, and a Windows CLI (`pgextwin.exe`) for PostgreSQL extensions, including Windows x64 builds (PostgreSQL 15-19) and compatibility verification notes for `odbc_fdw`.

- **Project catalog**: https://pgextwin.github.io/catalog/
- **Public repository**: https://github.com/pgextwin/catalog
- **Upstream project**: {{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}

This is strictly an informational notice — no action is required on your side. If you have any feedback, prefer specific wording or attribution, or would like to note any Windows-specific caveats we should document for `odbc_fdw`, please let us know. If you would prefer not to have unofficial Windows builds listed, we will respect that immediately.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: `CartoDB/odbc_fdw` が read-only アーカイブの間は一切送信しません。将来アーカイブ解除または公式後継リポジトリが確定した際のみ、`{{UNARCHIVED_OR_SUCCESSOR_DESTINATION_URL}}` と `{{UNARCHIVED_OR_SUCCESSOR_UPSTREAM_REPO_URL}}` を実測 URL に差し替えてオーナー承認のうえ使用してください。

---

## [Watch 1/6 — Public Pool 1/4] `EnterpriseDB/sslutils` (`sslutils`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_THREAD`（`#1418` 公開プール `PERMISSION-05/34/43/45`、1対1紐付けはオーナー私的マスタ管理）
- **宛先（既存スレッド専用・新規起票禁止）**: `https://github.com/EnterpriseDB/sslutils/issues/25`
- **`cb69dec7` 照合**: `not-included.json` 収録（`sslutils.c` ヘッダとルート `LICENSE` の差異確認中につき Windows バイナリ保留中）
- **使用条件**: 既存 Issue `#25` で回答が未着のまま一定期間が経過し、オーナーが既存スレッドでの丁寧な再確認を明示承認した場合のみ

### Comment Title / Context Reference (Existing Issue `#25` Reply)

```text
Follow-up on Issue #25: Licensing clarification (PostgreSQL License vs. sslutils.c header)
```

### Comment Body (Existing Issue `#25` Reply)

```markdown
Hi @edbjunwang,

Thank you again for looking into this and checking with the team.

Following up gently to see whether there has been any update regarding the license notice in `sslutils.c` versus the root `LICENSE` file (PostgreSQL License), and whether third-party redistribution of compiled Windows binaries is permitted.

There is no rush — we continue to keep `sslutils` on hold (not included in our Windows catalog) until we have clear confirmation from your team. Please let us know if any additional context from our side would be helpful.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: 既存 Issue `#25` への返信専用です（新規 Issue 起票は禁止）。`sslutils` が未収録・保留中である事実と一致しています。

---

## [Watch 2/6 — Public Pool 2/4] `adunstan/file_text_array_fdw` (`file_textarray_fdw`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_THREAD`（`#1418` 公開プール `PERMISSION-05/34/43/45`、1対1紐付けはオーナー私的マスタ管理）
- **宛先（既存スレッド専用・新規起票禁止）**: `https://github.com/adunstan/file_text_array_fdw/issues/6`
- **`cb69dec7` 照合**: SQL 拡張名 `file_textarray_fdw`（`registry/current.pending.json` 未収録・ルート `LICENSE` 待ちで保留中）
- **使用条件**: 既存 Issue `#6` で回答が未着のまま一定期間が経過し、オーナーが既存スレッドでの丁寧な再確認を明示承認した場合のみ

### Comment Title / Context Reference (Existing Issue `#6` Reply)

```text
Follow-up on Issue #6: Adding a root PostgreSQL License LICENSE file for file_textarray_fdw (PR offer)
```

### Comment Body (Existing Issue `#6` Reply)

```markdown
Hi Andrew,

Following up gently on Issue #6.

We continue to keep `file_textarray_fdw` (`adunstan/file_text_array_fdw`) on hold for unofficial Windows x64 binary packaging solely because there is no root `LICENSE` file matching the `"license": "postgresql"` declaration in `META.json`.

If it would save you time, I would be happy to open a minimal pull request adding only a standard PostgreSQL License `LICENSE` file at the repository root (with no code changes) for your review. Please let me know if a PR would be helpful, or if you prefer to handle this directly whenever convenient.

Thank you again for maintaining `file_textarray_fdw`.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: 既存 Issue `#6` への返信専用です（新規 Issue 起票は禁止）。リポジトリ名 `adunstan/file_text_array_fdw` と SQL 拡張名 `file_textarray_fdw` の両方を正確に反映しています。

---

## [Watch 3/6 — Public Pool 3/4] `pgroonga/pgroonga` (`pgroonga`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_THREAD`（`#1418` 公開プール `PERMISSION-05/34/43/45`、1対1紐付けはオーナー私的マスタ管理）
- **宛先（既存スレッド専用・新規起票禁止）**: `https://github.com/pgroonga/pgroonga/issues/1078`
- **`cb69dec7` 照合**: `not-included.json` 収録（対象 Windows ZIP の同梱依存物ライセンス・ソース版確認待ちで保留中）
- **使用条件**: PGroonga の次版 `{{PGROONGA_NEXT_VERSION}}` が正式リリースされ、公式 Windows ZIP で下記3項目をすべて実測確認したうえで、オーナーが既存 Issue `#1078` へのお礼・確認報告を明示承認した場合のみ

### Comment Title / Context Reference (Existing Issue `#1078` Post-Release Verification Reply)

```text
Post-release verification on Issue #1078: PGroonga {{PGROONGA_NEXT_VERSION}} Windows zip third-party licenses & bundled Groonga version
```

### Comment Body (Existing Issue `#1078` Post-Release Verification Reply)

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

- **日本語確認ガイド**: `{{PGROONGA_NEXT_VERSION}}` が正式公開され、3項目の実物確認がすべて合格した後にのみ差し替えて使用してください（未確認のまま送信禁止）。

---

## [Watch 4/6 — Public Pool 4/4] `theory/pg-semver` (`semver`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_THREAD`（`#1418` 公開プール `PERMISSION-05/34/43/45`、1対1紐付けはオーナー私的マスタ管理）
- **宛先（既存スレッド専用・新規起票禁止）**: `https://github.com/theory/pg-semver/pull/82`
- **`cb69dec7` 照合**: `not-included.json` 収録（SQL 拡張名 `semver`、Windows/MSVC 宣言・整数境界の上流修正および PR `#82` 方向性確認待ちで保留中）
- **使用条件**: 既存 PR `#82` で進展が停滞し、オーナーが既存 PR スレッド上での方針確認を明示承認した場合のみ

### Comment Title / Context Reference (Existing PR `#82` Reply)

```text
Packaging watch check-in on PR #82: semver2 on-disk format direction vs. v0.43.0 baseline
```

### Comment Body (Existing PR `#82` Reply)

```markdown
Hi @theory,

We maintain `pgextwin`, an unofficial Windows x64 catalog for PostgreSQL extensions, and we are currently keeping `semver` (`theory/pg-semver`, baseline `v0.43.0`) on hold while tracking upstream Windows compatibility and PR #82.

Before deciding our packaging baseline, we wanted to check in briefly on PR #82 (`semver2` on-disk format): is `v0.43.0` (the existing `v1` storage layout) expected to remain the stable baseline for the foreseeable future, or is a storage-format revision planned for an upcoming release?

There is no rush at all — we simply want to stay aligned with upstream's direction and avoid any on-disk compatibility surprises for Windows users.

Thank you for maintaining `pg-semver`.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: 既存 PR `#82` への返信専用です（新規 Issue/PR 起票は禁止）。`semver` が現在保留中（未収録）である `cb69dec7` の事実と整合させています。

---

## [Watch 5/6 — Non-Public 1/2] `PERMISSION-20` (`PRIVATE_MASTER_MASKED`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_CONTACT`（`#1418` `nonPublicOrUnidentifiedWatchItems`・`publicReferenceAvailableInPrivateMaster=false`）
- **宛先（既存スレッド専用・新規起票禁止）**: `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **使用条件**: オーナー私的マスタで対象リポジトリ・SQL 拡張名・既存スレッド URL を確認し、既存スレッドでの返信が必要と判断してオーナーが別途明示承認した場合のみ（新規スレッド起票禁止）

### Comment Title / Context Reference (Private-Master-Bound Existing Thread Reply)

```text
Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})
```

### Comment Body (Private-Master-Bound Existing Thread Reply)

```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all — please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: `#1418` の方針どおり私的マスタの実名は一切推測・露出していません。実際に返信する必要が生じた場合のみ、私的マスタの正本値で `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`・`{{PRIVATE_MASTER_SQL_EXTENSION}}`・`{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`・`{{PG_MAJOR_RANGE}}`・`{{UPSTREAM_TOPIC_SUMMARY}}` を差し替えて使用してください。

---

## [Watch 6/6 — Non-Public 2/2] `PERMISSION-24` (`PRIVATE_MASTER_MASKED`)

- **正本ステータス**: `watch` / `WATCH_ONLY_NO_NEW_CONTACT`（`#1418` `nonPublicOrUnidentifiedWatchItems`・`publicReferenceAvailableInPrivateMaster=false`）
- **宛先（既存スレッド専用・新規起票禁止）**: `{{PRIVATE_MASTER_EXISTING_THREAD_URL}}`
- **使用条件**: オーナー私的マスタで対象リポジトリ・SQL 拡張名・既存スレッド URL を確認し、既存スレッドでの返信が必要と判断してオーナーが別途明示承認した場合のみ（新規スレッド起票禁止）

### Comment Title / Context Reference (Private-Master-Bound Existing Thread Reply)

```text
Follow-up on existing thread: unofficial Windows x64 packaging status for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})
```

### Comment Body (Private-Master-Bound Existing Thread Reply)

```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

Following up gently on our existing thread regarding `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}` ({{UPSTREAM_TOPIC_SUMMARY}}).

We continue to keep unofficial Windows x64 packaging (`{{PG_MAJOR_RANGE}}`) for `{{PRIVATE_MASTER_SQL_EXTENSION}}` on hold pending your guidance. There is no rush at all — please let us know whenever convenient if you have any update, preference, or additional detail you would like from our side.

Thank you again for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

- **日本語確認ガイド**: `PERMISSION-20` と同様、私的マスタの実名は一切推測・露出していません。新規スレッド起票は禁止とし、条件成立＋オーナー明示承認時のみ既存スレッドへの返信として使用してください。
