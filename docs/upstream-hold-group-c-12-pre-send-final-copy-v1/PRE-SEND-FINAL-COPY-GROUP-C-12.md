# 上流連絡 hold グループ C（ライセンス許可型）12 件 送信前最終文面 マスク済み直接入力パック（12/12・ドラフト）

- **対象**: 上流連絡 `hold` グループ C（ライセンス許可型）全 **12 件（`HOLD-GROUP-C-01`〜`HOLD-GROUP-C-12`、0/12 → 12/12 件完了）**
- **ステータス**: ドラフト／マスク済み送信前最終文面（**実送信なし・正式収録なし・未公開・未署名・未マージ**、全 12 件 `doNotSendByDefault: true`・`approved: false`・`sent: false`）
- **非公開保護**: 公開 staging 側では私的名・未マスク識別子・外部実 URL を一切出さず、全 12 件を `PRIVATE_MASTER_MASKED`＋置換条件付き 5 プレースホルダで維持しています。
- **照合元**: `staging PR #1821`（55 件オーナー判断資料）、`staging PR #1839`・`#1840`・`#1842`・`#1844`（送信前最終文面形式基準）

## 1. 対象 12 件サマリー（グループ C 1〜12 / 12 件）

| # | ID | 公開区分 | 対象 | 送信先種別 | 既定判定 | 要置換プレースホルダ |
|---:|---|---|---|---|---|---:|
| 1 | `HOLD-GROUP-C-01` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 2 | `HOLD-GROUP-C-02` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 3 | `HOLD-GROUP-C-03` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 4 | `HOLD-GROUP-C-04` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 5 | `HOLD-GROUP-C-05` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 6 | `HOLD-GROUP-C-06` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 7 | `HOLD-GROUP-C-07` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 8 | `HOLD-GROUP-C-08` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 9 | `HOLD-GROUP-C-09` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 10 | `HOLD-GROUP-C-10` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 11 | `HOLD-GROUP-C-11` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |
| 12 | `HOLD-GROUP-C-12` | `private_master_masked` | `PRIVATE_MASTER_MASKED` | `existing_or_verified_upstream_contact_only` | `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK` | 5 |

## 2. マスク済み送信前最終文面（EN 確定テンプレート＋送信先・リンク・運用ガイド）

### 1. `HOLD-GROUP-C-01` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 2. `HOLD-GROUP-C-02` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 3. `HOLD-GROUP-C-03` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 4. `HOLD-GROUP-C-04` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 5. `HOLD-GROUP-C-05` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 6. `HOLD-GROUP-C-06` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 7. `HOLD-GROUP-C-07` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 8. `HOLD-GROUP-C-08` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 9. `HOLD-GROUP-C-09` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 10. `HOLD-GROUP-C-10` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 11. `HOLD-GROUP-C-11` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

### 12. `HOLD-GROUP-C-12` — `PRIVATE_MASTER_MASKED`（`{{PRIVATE_MASTER_SQL_EXTENSION}}`）
- **公開区分**: `private_master_masked` / **既定判定**: `HOLD_PRIVATE_MASTER_MASKED_PENDING_LICENSE_AND_OWNER_CHECK`（`doNotSendByDefault: true`）
- **送信先**: `existing_or_verified_upstream_contact_only` — `{{PRIVATE_MASTER_DESTINATION_URL}}`
- **オーナー確認・運用ガイド**: hold グループ C（ライセンス許可型・全 12 件）の私的マスタ管理対象です。公開 staging 側での私的名・未マスク識別子・実 URL の記載は禁止とし、オーナーが私的マスタで対象・ライセンス確認論点・連絡先を照合し明示承認した場合のみ、5 件のプレースホルダを置換して使用してください。
- **要置換プレースホルダ**: `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`, `{{PRIVATE_MASTER_SQL_EXTENSION}}`, `{{PRIVATE_MASTER_DESTINATION_URL}}`, `{{PG_MAJOR_RANGE}}`, `{{LICENSE_PERMISSION_QUESTION_SUMMARY}}`
- **関連リンク**: https://pgextwin.github.io/catalog/en/, https://github.com/pgextwin/catalog, https://github.com/pgextwin/build

**件名 / タイトル（EN）**: `[Question] Licensing & third-party Windows x64 binary redistribution inquiry for {{PRIVATE_MASTER_SQL_EXTENSION}} ({{PRIVATE_MASTER_UPSTREAM_PROJECT}})`

**本文（EN・貼付用テンプレート）**:
```markdown
Hello {{PRIVATE_MASTER_SQL_EXTENSION}} maintainers,

I run **pgextwin** (https://pgextwin.github.io/catalog/en/), an independent, unofficial project that catalogs and distributes signed Windows x64 binaries of PostgreSQL ({{PG_MAJOR_RANGE}}) extensions with provenance metadata and third-party license notices.

Before considering unofficial Windows x64 binary packaging for `{{PRIVATE_MASTER_SQL_EXTENSION}}` (`{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`), we are keeping it on hold and would like to ask for clarification on licensing / redistribution terms: {{LICENSE_PERMISSION_QUESTION_SUMMARY}}.

We will not distribute any binaries unless redistribution is clearly permitted under your license or written guidance, and we will gladly follow any attribution, notice, or naming requirements you specify. If you prefer that we do not distribute unofficial Windows builds, we will respect that immediately.

Thank you for your time and for maintaining `{{PRIVATE_MASTER_UPSTREAM_PROJECT}}`.

Best regards,
pgextwin maintainer
```

## 3. 未検証事項一覧

1. HOLD-GROUP-C-01〜12（12 件すべて）: 私的マスタ管理対象のため、公開 staging 側では実名・対象リポジトリ／連絡先 URL・対象 PG 範囲・具体的なライセンス／再配布確認論点（各 5 プレースホルダ）を未検証（推測・露出禁止）。オーナーが私的マスタで照合・置換するまで送信不可。
2. 書面回答の要否および連絡チャネル確認: グループ C（ライセンス許可型）では GitHub Issue / Discussion ではなく公式メール・法務窓口が適切な場合もあるため、私的マスタ照合時に適切な送信先チャネルを確認する必要がある。
3. 既存スレッド・アーカイブ状態のライブ確認: 対象プロジェクトの既存問い合わせ有無（重複連絡防止）およびリポジトリ状態は私的マスタ照合後に確認が必要。
4. 全 12 件共通: doNotSendByDefault=true・approved=false・sent=false であり、オーナーの個別明示承認が確定するまで実送信しないこと（承認・実送信は 24/79 件のまま維持）。

## 4. 送信前チェックリスト（全 12 件共通）

- [ ] オーナーが私的マスタで HOLD-GROUP-C-01〜12 各件の実対象・ライセンス確認論点・連絡先チャネルを確認し、送信対象について個別に明示承認していることを確認する（既定は全 12 件とも送信しない）
- [ ] 送信直前に対象の既存問い合わせ・スレッド有無を確認し、重複連絡や不適切な公開チャネル投稿を避ける
- [ ] 5 件のプレースホルダ（{{PRIVATE_MASTER_UPSTREAM_PROJECT}}, {{PRIVATE_MASTER_SQL_EXTENSION}}, {{PRIVATE_MASTER_DESTINATION_URL}}, {{PG_MAJOR_RANGE}}, {{LICENSE_PERMISSION_QUESTION_SUMMARY}}）に未置換の `{{...}}` がゼロであることを確認する
- [ ] 本文に内部エージェント名・非公開リポジトリ情報・法的断定・期限や長期保守保証・正式収録の断定が含まれないことを確認する
- [ ] 上流からの書面回答（許可／条件付き許可／不許可）を受領するまでパッケージ配布を行わず、回答結果を私的マスタへ記録する
