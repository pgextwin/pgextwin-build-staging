# 上流連絡 hold グループ A（技術・製品判断）8 件 送信前最終文面 直接入力パック（8/8・ドラフト）

- **対象**: 上流連絡 `hold` 48 件のうち **グループ A（技術・製品判断）8 件**（公開確認済み 4 件 `HOLD-GROUP-A-01..04`＋私的マスタ管理マスク 4 件 `HOLD-GROUP-A-05..08`）
- **ステータス**: ドラフト／送信前最終文面（**実送信なし・正式収録なし・未公開・未署名・未マージ**、全 8 件 `doNotSendByDefault: true`）
- **照合元**: `staging PR #1821`（55 件オーナー判断資料）、`staging PR #1838`（defer 1＋watch 6 形式基準）、`staging PR #1745`（先行 3 件分析・草案）、`staging PR #1752`（`pldotnet` 3 択資料）

## 1. グループ A 全 8 件サマリー

| # | ID | 公開区分 | 対象 | 送信先種別 | 既定判定 | 要置換プレースホルダ |
|---:|---|---|---|---|---|---:|
| 1 | `HOLD-GROUP-A-01` | `public_verified` | `powa-team/pg_stat_kcache` | `GitHub New Issue` | `HOLD_PENDING_OWNER_APPROVAL` | 0 |
| 2 | `HOLD-GROUP-A-02` | `public_verified` | `fboulnois/pg_uuidv7` | `GitHub Existing Open Pull Request` | `HOLD_PENDING_OWNER_APPROVAL` | 0 |
| 3 | `HOLD-GROUP-A-03` | `public_verified` | `eulerto/pg_similarity` | `GitHub Existing Open Issue` | `HOLD_PENDING_OWNER_APPROVAL` | 0 |
| 4 | `HOLD-GROUP-A-04` | `public_verified` | `Brick-Abode/pldotnet` | `GitHub Existing Discussion (conditional on owner option b/c)` | `HOLD_CONDITIONAL_OPTION_B_OR_C_ONLY` | 1 |
| 5 | `HOLD-GROUP-A-05` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING` | 5 |
| 6 | `HOLD-GROUP-A-06` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING` | 5 |
| 7 | `HOLD-GROUP-A-07` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING` | 5 |
| 8 | `HOLD-GROUP-A-08` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_thread_only` | `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING` | 5 |

## 2. 送信前最終文面（EN 確定案＋送信先・リンク・運用ガイド）

### 1. `HOLD-GROUP-A-01` — `powa-team/pg_stat_kcache`（`pg_stat_kcache`）
- **公開区分**: `public_verified` / **既定判定**: `HOLD_PENDING_OWNER_APPROVAL`（`doNotSendByDefault: true`）
- **送信先**: `GitHub New Issue` — `https://github.com/powa-team/pg_stat_kcache/issues`
- **オーナー確認・運用ガイド**: PR #1745 で既存 Windows スレッド 0 件・PostgreSQL License を確認済み。オーナーが新規 Issue 起票と Windows ビルド検証優先度を承認した場合のみ送信してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/powa-team/pg_stat_kcache/issues, https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Windows x64 build feasibility / upstream stance for pg_stat_kcache`

**本文（EN・貼付用）**:
```markdown
Hello `pg_stat_kcache` maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL 15–19 extensions. We already list `powa-team/powa-archivist` and `powa-team/pg_qualstats` and would like to understand whether `pg_stat_kcache` can reasonably be supported on Windows.

Could you share your current stance on Windows x64 support (or any known platform-specific dependencies / blockers such as OS resource usage APIs)?

This is just an informational check—there is no expectation for you to take on Windows maintenance or testing. If Windows support is intentionally out of scope, we will record that clearly in our catalog notes.

Thank you for maintaining `pg_stat_kcache`!

Best regards,
pgextwin maintainer
```

### 2. `HOLD-GROUP-A-02` — `fboulnois/pg_uuidv7`（`pg_uuidv7`）
- **公開区分**: `public_verified` / **既定判定**: `HOLD_PENDING_OWNER_APPROVAL`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Pull Request` — `https://github.com/fboulnois/pg_uuidv7/pull/23`
- **オーナー確認・運用ガイド**: PR #1745 で既存 open PR #23・MPL-2.0 を確認済み。新規 Issue は立てず、オーナーが PR #23 返信・MPL-2.0 受入方針・PG18 以降組み込み uuidv7 との併存位置づけを承認した場合のみ使用してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/fboulnois/pg_uuidv7/pull/23, https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on PR #23: Windows DLL support & upstream status for pg_uuidv7`

**本文（EN・貼付用）**:
```markdown
Hello, thank you for maintaining `pg_uuidv7` and for working on Windows DLL support here.

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs Windows x64 builds of PostgreSQL 15–19 extensions. We currently list `pg_uuidv7` as not yet included because no verified Windows deliverables for our target majors were confirmed at the time of our last review (`v1.8.0` provides source distributions).

Is there any update on whether Windows DLL support (or MSVC build files) is still planned upstream? Sharing your preference will help us decide whether to track an upcoming release or keep our catalog note as-is.

No action or ongoing Windows maintenance is expected from you—thank you for your time!

Best regards,
pgextwin maintainer
```

### 3. `HOLD-GROUP-A-03` — `eulerto/pg_similarity`（`pg_similarity`）
- **公開区分**: `public_verified` / **既定判定**: `HOLD_PENDING_OWNER_APPROVAL`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Open Issue` — `https://github.com/eulerto/pg_similarity/issues/35`
- **オーナー確認・運用ガイド**: PR #1745 で既存 open Issue #35・BSD-3-Clause を確認済み。新規 Issue は立てず、オーナーが Issue #35 返信および新タグ待ち方針を承認した場合のみ使用してください。
- **要置換プレースホルダ**: なし（そのまま貼付可）
- **関連リンク**: https://github.com/eulerto/pg_similarity/issues/35, https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on Issue #35: Release tag plans & PostgreSQL 19 / Windows status for pg_similarity`

**本文（EN・貼付用）**:
```markdown
Hello, thank you for maintaining `pg_similarity`.

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project cataloging Windows x64 builds for PostgreSQL 15–19. In our last review (2026-12-21), we noted that tag `pg_similarity_1_0` did not compile against PostgreSQL 19 headers, while an untagged revision built but had 1 of 5 upstream regression tests failing, so we kept it listed as not yet included.

Do you have plans to tag a new release incorporating recent commits (or PostgreSQL 19 / Windows fixes)? Knowing whether a new tagged release is planned will help us keep our catalog notes accurate.

There is no expectation for upstream to maintain Windows builds—thank you for your work on this extension!

Best regards,
pgextwin maintainer
```

### 4. `HOLD-GROUP-A-04` — `Brick-Abode/pldotnet`（`pldotnet`）
- **公開区分**: `public_verified` / **既定判定**: `HOLD_CONDITIONAL_OPTION_B_OR_C_ONLY`（`doNotSendByDefault: true`）
- **送信先**: `GitHub Existing Discussion (conditional on owner option b/c)` — `https://github.com/Brick-Abode/pldotnet/discussions/18`
- **オーナー確認・運用ガイド**: PR #1752 推奨案 (a) フォークを PL/C# として収録する場合は上流実送信不要（+0 件）。オーナーが選択肢 (b) 上流 RC 待ち または (c) 両方別件 を選び、既存 Discussion #18 への確認を明示承認した場合のみ、{{PLDOTNET_OWNER_OPTION_AND_SCOPE}} を置換して使用してください。
- **要置換プレースホルダ**: `{{PLDOTNET_OWNER_OPTION_AND_SCOPE}}`
- **関連リンク**: https://github.com/Brick-Abode/pldotnet/discussions/18, https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `Follow-up on Discussion #18: Windows support & release roadmap for pldotnet`

**本文（EN・貼付用）**:
```markdown
Hello `pldotnet` maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs Windows x64 builds of PostgreSQL extensions. We are currently tracking `pldotnet` (latest pre-release `tag-v0.99-rc1`, 2024-03-19) and keeping it on hold while clarifying Windows support and release status ({{PLDOTNET_OWNER_OPTION_AND_SCOPE}}).

Could you share whether a stable release or updated Windows support timeline is planned upstream? Knowing your current direction will help us keep our catalog notes accurate.

No action or Windows maintenance is expected from your side—thank you for maintaining `pldotnet`!

Best regards,
pgextwin maintainer
```

### 5. `HOLD-GROUP-A-05` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: 公開 staging 資料上では個別対象および技術・製品論点が未特定（私的マスタ管理）です。実名・実 URL の推測は禁止とし、オーナーが私的マスタで対象と送信先を照合・明示承認した場合のみ 5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 packaging feasibility for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

Before deciding whether to package or keep `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) on hold in our Windows catalog, could you share your guidance on {{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}?

This is strictly an informational check—no Windows maintenance or action is expected from your side. Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 6. `HOLD-GROUP-A-06` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: 公開 staging 資料上では個別対象および技術・製品論点が未特定（私的マスタ管理）です。実名・実 URL の推測は禁止とし、オーナーが私的マスタで対象と送信先を照合・明示承認した場合のみ 5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 packaging feasibility for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

Before deciding whether to package or keep `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) on hold in our Windows catalog, could you share your guidance on {{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}?

This is strictly an informational check—no Windows maintenance or action is expected from your side. Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 7. `HOLD-GROUP-A-07` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: 公開 staging 資料上では個別対象および技術・製品論点が未特定（私的マスタ管理）です。実名・実 URL の推測は禁止とし、オーナーが私的マスタで対象と送信先を照合・明示承認した場合のみ 5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 packaging feasibility for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

Before deciding whether to package or keep `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) on hold in our Windows catalog, could you share your guidance on {{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}?

This is strictly an informational check—no Windows maintenance or action is expected from your side. Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 8. `HOLD-GROUP-A-08` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_UNVERIFIED_ON_PUBLIC_STAGING`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_thread_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: 公開 staging 資料上では個別対象および技術・製品論点が未特定（私的マスタ管理）です。実名・実 URL の推測は禁止とし、オーナーが私的マスタで対象と送信先を照合・明示承認した場合のみ 5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Unofficial Windows x64 packaging feasibility for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and packages Windows x64 builds of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions.

Before deciding whether to package or keep `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`) on hold in our Windows catalog, could you share your guidance on {{TECHNICAL_OR_PRODUCT_QUESTION_SUMMARY}}?

This is strictly an informational check—no Windows maintenance or action is expected from your side. Thank you for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

## 3. 未検証事項一覧

1. HOLD-GROUP-A-05〜08（4 件）: 公開 staging 資料（PR #1821 等）上で個別対象・上流リポジトリ URL・技術論点が未特定（私的マスタ管理）。公開側で実名・実 URL を推測せず、各 5 プレースホルダのまま保持している。オーナーが私的マスタで照合・置換するまで送信不可。
2. HOLD-GROUP-A-04（Brick-Abode/pldotnet）: オーナーによる 3 択（PR #1752: 案 a フォーク収録／案 b 上流 RC 待ち／案 c 両方別件）が未確定。案 a の場合は上流送信不要（+0 件）、案 b/c 選択時のみ Discussion #18 の最新状態確認と {{PLDOTNET_OWNER_OPTION_AND_SCOPE}} 置換が必要。
3. HOLD-GROUP-A-01〜03（pg_stat_kcache・pg_uuidv7・pg_similarity）: PR #1745 時点で公開情報照合済みだが、実送信直前の対象リポジトリ／スレッド最新状態（PR #23・Issue #35 の OPEN 維持・新規コメント有無）の再確認、および MPL-2.0 受入・新タグ待ち方針等のオーナー承認が未完了。
4. 全 8 件共通: doNotSendByDefault=true であり、オーナーの個別明示承認が確定するまで実送信しないこと。

## 4. 送信前チェックリスト（全 8 件共通）

- [ ] 送信対象 1 件ごとにオーナーの明示的な送信承認が取得されていることを確認する（既定は全 8 件とも送信しない）
- [ ] HOLD-GROUP-A-01〜03 は送信直前に各対象（powa-team/pg_stat_kcache/issues・fboulnois/pg_uuidv7#23・eulerto/pg_similarity#35）の最新状態を再確認し、重複スレッドを起票しないことを確認する
- [ ] HOLD-GROUP-A-04（pldotnet）はオーナーが案 (b) または (c) を明示選択した場合のみ送信対象とし、案 (a) 選択時は実送信しない
- [ ] HOLD-GROUP-A-05〜08 は私的マスタで実対象・送信先 URL・論点を照合し、未置換の `{{...}}` がゼロであることを確認する
- [ ] 全件の本文に内部エージェント名・非公開リポジトリ情報・提出期限・長期保守保証・正式収録の断定が含まれないことを確認する
